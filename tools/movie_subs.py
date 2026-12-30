"""Burn the subtitles of work/translation/en/movies.txt into the movies.
  py -3.11 tools/movie_subs.py [name ...]     -> work/source/movie/en/<name>.bin (raw sectors, same length) and a report
  py -3.11 tools/movie_subs.py shot <name> <seconds> [out.png]    one encoded frame, as the game shows it (4:3)
Only the 8x8 blocks under the letters are drawn again; every other block keeps its original codes unless the frame would not fit,
in which case the whole frame gets a slightly coarser quantiser. Sector count, sound, frame timing and headers stay as they are."""
import ctypes, hashlib, json, math, os, re, struct, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from l12 import *
import lz
D = os.path.join(ROOT, 'work', 'source', 'movie'); EN = os.path.join(ROOT, 'work', 'translation', 'en', 'movies.txt'); OUT = os.path.join(D, 'en')
L = ctypes.CDLL(os.path.join(ROOT, 'tools', 'strv2.dll')); P = ctypes.c_void_p; RAW = 2352; W, H, NB = 256, 240, 1440
ZZ = np.array(sorted(range(64), key=lambda i: (i // 8 + i % 8, (i // 8 if (i // 8 + i % 8) % 2 else i % 8))))      # zigzag position -> raster
QM = np.array([2,16,19,22,26,27,29,34,16,16,22,24,27,29,34,37,19,22,26,27,29,34,34,38,22,22,26,27,29,34,37,40,22,26,27,29,32,35,40,48,26,27,29,32,35,40,48,58,26,27,29,34,38,46,56,69,27,29,35,38,46,56,69,83])
STEP = QM[ZZ] / 8.0
C = np.array([[math.sqrt((1 if u == 0 else 2) / 8) * math.cos((2 * x + 1) * u * math.pi / 16) for x in range(8)] for u in range(8)])
def scale(q): s = STEP * q; s = s.copy(); s[0] = 2; return s
def idct(c, q):
    f = np.zeros(c.shape); f[:, ZZ] = c * scale(q); return np.einsum('ux,nuv,vy->nxy', C, f.reshape(-1, 8, 8), C)
def fdct(p): return np.einsum('ux,nxy,vy->nuv', C, p, C).reshape(-1, 64)[:, ZZ]
# ---- frames -------------------------------------------------------------------------------------------------------------------------
def index(b):
    """-> [(frame number, [sector offsets], first sector)], first audio sector"""
    fr = {}; au = None
    for i in range(len(b) // RAW):
        o = i * RAW
        if b[o + 18] & 4: au = i if au is None else au; continue
        if b[o + 24:o + 26] == b'\x60\x01': cn, cc, no = struct.unpack_from('<HHI', b, o + 28); fr.setdefault(no, [None] * cc)[cn] = o
    return sorted(fr.items()), au or 0
def load(b, secs):
    d = b''.join(b[o + 56:o + 24 + 2048] for o in secs); nw, mg, q, v = struct.unpack_from('<4H', d); assert mg == 0x3800 and v == 2
    c = np.zeros((NB, 64), '<i2'); n = ctypes.c_int(); e = ctypes.c_int(); r = L.v2_dec(d[8:], len(d) - 8, NB, c.ctypes.data_as(P), ctypes.byref(n), ctypes.byref(e)); assert r > 0
    return c, q, n.value, len(d)
def pack(c, cap):
    c = np.ascontiguousarray(c, '<i2'); out = ctypes.create_string_buffer(cap); n = ctypes.c_int(); r = L.v2_enc(c.ctypes.data_as(P), NB, out, cap - 8, ctypes.byref(n))
    return None if r < 0 else (out.raw[:(r + 10 + 15) // 16 * 2], n.value)
def store(b, secs, bits, q, codes):
    nw = (codes + 63) // 64 * 32; h = struct.pack('<4H', nw, 0x3800, q, 2); d = h + bits; size = (len(d) + 3) // 4 * 4; d = d.ljust(2016 * len(secs), b'\0')
    for i, o in enumerate(secs):
        b[o + 24 + 12:o + 24 + 16] = struct.pack('<I', size); b[o + 24 + 20:o + 24 + 28] = h; b[o + 56:o + 56 + 2016] = d[i * 2016:i * 2016 + 2016]
def planes(c, q):
    """codes -> Y (240,256), Cr, Cb (120,128), centred on 0"""
    p = idct(c, q).reshape(16, 15, 6, 8, 8); y = np.zeros((H, W)); cr = np.zeros((H // 2, W // 2)); cb = cr.copy()
    for x in range(16):
        for z in range(15):
            m = p[x, z]; cr[z*8:z*8+8, x*8:x*8+8] = m[0]; cb[z*8:z*8+8, x*8:x*8+8] = m[1]
            y[z*16:z*16+16, x*16:x*16+16] = np.block([[m[2], m[3]], [m[4], m[5]]])
    return y, cr, cb
def blocks(y, cr, cb):
    o = np.zeros((16, 15, 6, 8, 8))
    for x in range(16):
        for z in range(15):
            Y = y[z*16:z*16+16, x*16:x*16+16]; o[x, z] = (cr[z*8:z*8+8, x*8:x*8+8], cb[z*8:z*8+8, x*8:x*8+8], Y[:8, :8], Y[:8, 8:], Y[8:, :8], Y[8:, 8:])
    return o.reshape(NB, 8, 8)
def rgb(y, cr, cb):
    up = lambda a: a.repeat(2, 0).repeat(2, 1); r, b = up(cr), up(cb); y = y + 128
    return np.stack([y + 1.402 * r, y - .3437 * b - .7143 * r, y + 1.772 * b], 2).clip(0, 255).round().astype('uint8')
# ---- text ---------------------------------------------------------------------------------------------------------------------------
SIZE, PITCH, BASE, SAFE, S = 14.5, 16, 222, 232, 6       # letter size, line pitch, bottom of the last line, widest line, oversampling
FONT = ImageFont.truetype('arialbd.ttf', round(SIZE * S)); ASP = 0.8       # the screen is 4:3, so a pixel is 1.25 times as wide as high
def width(t): return FONT.getlength(t) / S * ASP
def split(t):
    if '|' in t: return t.split('|')
    if width(t) <= SAFE: return [t]
    w = t.split(); c = [(' '.join(w[:i]), ' '.join(w[i:])) for i in range(1, len(w))]; return list(min(c, key=lambda p: max(width(p[0]), width(p[1])) + (3 if width(p[0]) > width(p[1]) else 0)))
_m = {}
def mask(t):
    """-> (letter coverage, letter + outline coverage), (240, 256), 0..1"""
    if t in _m: return _m[t]
    ls = split(t); a = Image.new('L', (round(W * S / ASP), H * S)); o = a.copy(); da, do = ImageDraw.Draw(a), ImageDraw.Draw(o)
    for i, l in enumerate(ls):
        x = (a.width - FONT.getlength(l)) / 2; y = (BASE - PITCH * (len(ls) - 1 - i)) * S
        da.text((x, y), l, 255, FONT, 'ls'); do.text((x, y), l, 255, FONT, 'ls', stroke_width=round(1.35 * S), stroke_fill=255)
    f = lambda im: np.asarray(im.resize((W, H), Image.BOX)) / 255.0; _m[t] = f(a), f(o); return _m[t]
def compose(pl, t):
    a, o = mask(t); y, cr, cb = pl; y = y * (1 - o) + -118 * o; y = y * (1 - a) + 112 * a; h = np.maximum(a, o).reshape(H // 2, 2, W // 2, 2).mean((1, 3)); return y, cr * (1 - h), cb * (1 - h)
def touched(t):
    a, o = mask(t); m = np.maximum(a, o) > .004; h = m.reshape(H // 2, 2, W // 2, 2).any((1, 3)); return blocks(m, h, h).any((1, 2))
# ---- encode -------------------------------------------------------------------------------------------------------------------------
LETTER = .45      # how much an error under the letters counts compared with the rest of the picture
def fit(c, q, t, cap, maxc):
    """codes for the frame with text t in cap bytes and maxc codes -> (score, bits, quantiser, codes, error per saved bit)"""
    tb = touched(t); F = fdct(blocks(*compose(planes(c, q), t))[tb]); w = np.where(tb, LETTER, 1).astype('<f4')
    for q2 in range(q, q + 6):
        s = scale(q2); g = c * (scale(q) / s); g[tb] = F / s; n0 = np.where(tb[:, None], np.trunc(g + np.sign(g) * .4), np.rint(g)); n0[:, 0] = np.rint(g[:, 0]); n0 = n0.clip(-511, 511).astype('<i2')
        g = np.ascontiguousarray(g, '<f4'); m = np.zeros_like(n0); r = pack(n0, cap)
        if r and r[1] <= maxc: return 0, r[0], q2, r[1], 0
        lo, hi, best = 0.0, .16, None
        for _ in range(9):
            lim = hi if best is None else (lo + hi) / 2; x = n0
            for _ in range(2): L.v2_thin(x.ctypes.data_as(P), g.ctypes.data_as(P), w.ctypes.data_as(P), NB, ctypes.c_float(lim), m.ctypes.data_as(P)); x = m.copy()
            r = pack(m, cap)
            if r and r[1] <= maxc: best = lim, r[0], q2, r[1], lim; hi = lim
            elif best is None: break
            else: lo = lim
        if best: return best
def subs():
    """name -> [(start, end, text)] in seconds of sound"""
    o = {}; k = None
    for l in open(EN, encoding='utf-8'):
        l = l.rstrip()
        if l.startswith('['): k = l.strip('[]'); o[k] = []
        elif l and l[0] != '#': a, b, t = l.split(' ', 2); o[k].append((float(a), float(b), t))
    return o
def stamp(s): return '\n'.join(f'{a} {b} {t}' for a, b, t in s)      # kept beside the encoded movie, so that the build notices changed subtitles
def when(i, secs, au): return (secs[-1] // RAW + 1 - au) / 150.0          # sound time at which the frame's last sector has been read
def job(a):
    name, part = a; b = open(f'{D}/{name}.bin', 'rb').read(); fr, au = index(b); s = subs()[name]; mx = max(load(b, x)[2] for _, x in fr); o = []
    for i, x in part:
        c, q, n, cap = load(b, x); w = when(i, x, au); t = next(t for u, v, t in s if u <= w < v); r = fit(c, q, t, cap, mx); assert r, (name, i, 'does not fit'); o.append((i, x, r[1], r[2], r[3], q, r[4]))
    return name, o
def make(names):
    os.makedirs(OUT, exist_ok=True); S_ = subs(); jobs = []; bins = {}; t0 = time.time()
    for n in names:
        b = open(f'{D}/{n}.bin', 'rb').read(); fr, au = index(b); bins[n] = bytearray(b)
        w = [(i, x) for i, x in fr if any(u <= when(i, x, au) < v for u, v, _ in S_[n])]; jobs += [(n, w[k:k + 40]) for k in range(0, len(w), 40)]
    st = {n: [] for n in names}
    with ProcessPoolExecutor(8) as ex:
        for n, o in ex.map(job, jobs):
            for i, x, bits, q, codes, q0, ts in o: store(bins[n], x, bits, q, codes); st[n].append((q0, q, ts))
    for n in names:
        b, src = bins[n], open(f'{D}/{n}.bin', 'rb').read(); ch = [o for o in range(0, len(b), RAW) if b[o:o + RAW] != src[o:o + RAW]]
        for k in range(0, len(ch), 256):
            p = ch[k:k + 256]; f = lz.fix_sectors(bytearray(b''.join(b[o:o + RAW] for o in p)))
            for j, o in enumerate(p): b[o:o + RAW] = f[j * RAW:j * RAW + RAW]
        open(f'{OUT}/{n}.bin', 'wb').write(b); open(f'{OUT}/{n}.txt', 'w', encoding='utf-8').write(stamp(S_[n])); print(n, len(st[n]), 'frames with text; coarser picture', sum(q > q0 for q0, q, _ in st[n]), 'worst step', max([q for _, q, _ in st[n]] or [0]), 'of', max([q for q, _, _ in st[n]] or [0]), 'thinning med/max %.3f %.3f' % (np.median([t for _, _, t in st[n]] or [0]), max([t for _, _, t in st[n]] or [0])), len(ch), 'sectors', round(time.time() - t0), 's', flush=True)
def shot(name, sec, en=True):
    b = open(f'{OUT if en else D}/{name}.bin', 'rb').read(); fr, au = index(b); i, x = min(fr, key=lambda f: abs(when(*f, au) - sec)); c, q, n, _ = load(b, x); return Image.fromarray(rgb(*planes(c, q)))
if __name__ == '__main__':
    if sys.argv[1:2] == ['shot']: shot(sys.argv[2], float(sys.argv[3])).resize((640, 480), Image.BICUBIC).save(sys.argv[4] if len(sys.argv) > 4 else os.path.join(D, 'shot.png'))
    else: make(sys.argv[1:] or [n for n, s in subs().items() if s])
