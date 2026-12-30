"""Text that the game keeps as pictures in IMG.DAT (same entries in LANG1 and LANG2).
 37-39  16x16 outlined menu lettering: 192 glyphs of four 8x8 tiles; words are byte lists of glyph numbers in the EXE
 0/342  8x8 font of the status panel ("command range", "modifier", "terrain")
 27-36  title menu, 337-340 battle banner
English words are drawn across the cells the Japanese word used, and the byte lists point at the new cells.
Usage: py -3.11 tools/gfx.py   writes preview sheets to work/source/scan."""
import os, re, struct, sys
import numpy as np
from l12 import *
import lz, font_glyphs
from lettering import G
LETTER = (37, 38, 39)
KEEP = [18, 19, 20, 39, 40, 41, 43, 44, 45, 51, 52, 53, 64, *range(95, 105), *range(106, 115), 165]
J = lambda s: [47 if c == 'ー' else 112 if c == '_' else 48 if s[i-2:i+1] == 'ゲーム' else G.index(c) for i, c in enumerate(s)]
# (Japanese list as it stands in the EXE, [(cells, English or None = leave the glyphs, fixed ids)])
SITES = [
    ('兵士配属__アイテム装備指揮官配置_出撃____', [(6, 'Hire Troops'), (6, 'Equip Items'), (6, 'Deploy'), (6, 'Sortie')]),
    ('移動攻撃魔法召喚治療指令', [(2, 'Move'), (2, 'Attack'), (2, 'Magic'), (2, 'Summon'), (2, 'Heal'), (2, 'Orders')]),
    ('戦闘突撃防御手動', [(2, 'Fight'), (2, 'Charge'), (2, 'Defend'), (2, 'Manual')]),
    ('データがありません', [(9, 'No data')]),
    ('ゲーム設定_高速_通常_', [(6, 'Game Speed'), (2, 'Fast'), (1, None), (2, 'Norm'), (1, None)]),
    ('表示設定__高速_通常_', [(6, 'Text Speed'), (2, 'Fast'), (1, None), (2, 'Norm'), (1, None)]),
    ('戦闘シーン_ON_OFF', [(6, 'Battle Scenes'), (6, None)]),
    ('高速戦闘__ON_OFF', [(6, 'Fast Battles'), (6, None)]),
    ('セーブ___ロード___勝利条件__ゲーム設定_フェイズ終了', [(6, 'Save'), (6, 'Load'), (6, 'Conditions'), (6, 'Settings'), (6, 'End Phase')]),
    ('の続き', [(3, "cont'd")]),
    ('シナリオ', [(4, 'Scenario')]),
    ('装備購入売却', [(2, 'Equip'), (2, 'Buy'), (2, 'Sell')]),
]
# words the code draws with glyph numbers in immediates: the art goes onto those very glyphs
FIXED = [([10, 11, 12], 'Cmdrs.'), ([0, 1, 2, 3, 4, 5], 'Equip Items'), ([60, 155, 156, 157], 'Results'), ([160, 50], 'OK')]

# ready-made tile layouts of the save/load screens (MAP.DAT): entry -> [(column, row, cells, English)]
MAPS = {1: [(0, 0, 4, 'Scenario')], 2: [(0, 0, 9, 'Data is corrupt')], 3: [(0, 0, 9, 'No data')], 5: [(0, 9, 7, 'Next Scenario')],
        6: [(1, 0, 3, 'start')], 12: [(0, 0, 8, 'Cannot save')], 13: [(0, 0, 6, 'in progress')]}

def entries(d): n = struct.unpack_from('<I', d)[0] // 4; return struct.unpack_from('<%dI' % n, d)
def unpack(t):
    n = struct.unpack_from('<H', t)[0]; h0 = 4 + n * 32; w, h = struct.unpack_from('<2H', t, h0); b = np.frombuffer(t, np.uint8, w * h * 32, h0 + 4)
    return np.stack([b & 15, b >> 4], 1).reshape(h * 8, w * 8).copy()
def pack(t, a):
    n = struct.unpack_from('<H', t)[0]; o = 8 + n * 32; b = a.reshape(-1, 2); b = (b[:, 0] | b[:, 1] << 4).astype(np.uint8).tobytes(); return t[:o] + b + t[o + len(b):]

def glyph(c, face):
    if c == ' ': return 0, []
    w, top, rows = font_glyphs.GLYPHS[face][c]; return w, [0] * top + rows

def mask(text, bold=False, face=12, space=3):
    """1-bit picture of a line; 12 (or 8) rows high."""
    x = 0; im = np.zeros((face, 400), np.uint8)
    for c in text:
        w, rows = (7, [0] * 4 + [0x7E] + [0x49] * 5) if bold and c == 'm' and face == 12 else glyph(c, face)
        for y, r in enumerate(rows):
            for i in range(w):
                if r >> (w - 1 - i) & 1: im[y, x + i] = 1; im[y, x + i + bold] = 1
        x += (space if c == ' ' else w) + 1 + bold
    return im[:, :max(x - 1, 1)]

def outlined(text, cells, lead=1, thin=False):
    """16-row picture, 16*cells wide: 1 = letter, 3 = outline."""
    W = cells * 16
    for bold, sp in ((True, 4), (True, 3), (False, 3), (False, 2)):
        if bold and thin: continue
        m = mask(text, bold, space=sp)
        if m.shape[1] + 2 <= W: break
    assert m.shape[1] <= W, (text, m.shape[1], W)
    x0 = min(lead, W - m.shape[1]); p = np.zeros((16, W), np.uint8); p[2:14, x0:x0 + m.shape[1]] = m
    q = np.pad(p, 1); o = sum(np.roll(np.roll(q, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1))[1:-1, 1:-1]
    return np.where(p, 1, np.where(o > 0, 3, 0)).astype(np.uint8)

class Lettering:
    """Allocates glyph cells for the words. ids[i] lists stay below 192, the size of the three sheets."""
    def __init__(s):
        s.cell = {}; s.sites = []; used = set(KEEP) | {i for f, _ in FIXED for i in f}; s.free = [i for i in range(192) if i not in used]; s.by = {np.zeros((16, 16), np.uint8).tobytes(): 112}
        for ids, t in FIXED:
            p = outlined(t, len(ids))
            for k, i in enumerate(ids): s.cell[i] = p[:, k*16:k*16+16]; s.by.setdefault(p[:, k*16:k*16+16].tobytes(), i)
        for jp, parts in SITES:
            old = J(jp); new = []; thin = 'Move' in str(parts) or 'Manual' in str(parts)      # one weight per menu
            for n, t in parts:
                if t is None: new += old[len(new):len(new) + n]; continue
                p = outlined(t, n, thin=thin); new += [s.get(p[:, k*16:k*16+16]) for k in range(n)]
            assert len(new) == len(old), jp; s.sites.append((bytes(old), bytes(new)))
        s.maps = {k: [(x, y, [s.get(p[:, i*16:i*16+16]) for i in range(n) for p in [outlined(t, n)]]) for x, y, n, t in v] for k, v in MAPS.items()}
    def get(s, c):
        k = c.tobytes()
        if k not in s.by: s.by[k] = s.free.pop(0); s.cell[s.by[k]] = c
        return s.by[k]
    def sheet(s, imgs):
        """imgs: the three 128x128 sheets; clears unused Japanese glyphs and writes the new cells."""
        T = np.concatenate([a.reshape(16, 8, 16, 8).swapaxes(1, 2).reshape(-1, 8, 8) for a in imgs])
        for i in range(192):
            if i in KEEP: continue
            c = s.cell.get(i, np.zeros((16, 16), np.uint8)); T[i*4:i*4+4] = c.reshape(2, 8, 2, 8).swapaxes(1, 2).reshape(4, 8, 8)
        return [T[k*256:k*256+256].reshape(16, 16, 8, 8).swapaxes(1, 2).reshape(128, 128) for k in range(3)]

_l = None
def lettering():
    global _l; _l = _l or Lettering(); return _l

def small(a, bg, ink):
    """8x8 status font: tiles 0x30-0x34 "Range", 0x35-0x37 "Mod"."""
    for i, c in enumerate('RangeMod'):
        w, rows = glyph(c, 8); t = np.full((8, 8), bg, np.uint8); x = 1 if w < 6 else 0
        for y, r in enumerate(rows[:8]):
            for b in range(w):
                if r >> (w - 1 - b) & 1: t[y, x + b] = ink
        a[24:32, i*8:i*8+8] = t

def latin(a, bg, ink):
    """8x8 status font: the kana tiles become the Latin letters of the short unit and class names."""
    import exe_text, font8
    for c, k in exe_text.TILE.items():
        t = np.array([[ink if r >> x & 1 else bg for x in range(8)] for r in font8.GLYPHS[c]], np.uint8)
        a[k // 16 * 8:k // 16 * 8 + 8, k % 16 * 8:k % 16 * 8 + 8] = t

def stamp(a, text, x, y, ink, bg, w, h, face=8, bold=False):
    a[y:y+h, x:x+w] = bg; m = mask(text, bold, face, 2); m = m[:h]; assert m.shape[1] <= w, text
    r = a[y:y+m.shape[0], x:x+m.shape[1]]; r[m > 0] = ink

def title(a):
    """Start / Load in the title menu box (letters: light, 0xe = drop shadow)."""
    for y, t in ((38, 'Start'), (50, 'Load')):
        a[y-1:y+10, 14:49] = 11; m = mask(t, True, 12)[1:10]
        for (dy, dx, v) in ((1, 1, 14), (0, 0, None)):
            for r, c in zip(*np.nonzero(m)): a[y + r + dy - 1, 16 + c + dx] = v if v else (1 if r < 3 else 2 if r < 6 else 3)

def banner(k, a):
    if k in (339, 340):
        p = outlined('Magic', 2, 3); q = p[:, :16] if k == 339 else p[:, 16:]; a[:] = np.where(q == 1, 1, np.where(q == 3, 3, 7))
    else:
        m = mask('TER', False, 8); W = np.full((8, 32), 7, np.uint8); W[:m.shape[0], 8:8 + m.shape[1]] = np.where(m, 14, 7); a[32:40] = W[:, :16] if k == 337 else W[:, 16:]

def files(g):
    d = disc(f'LANG{g}/IMG.DAT'); off = entries(d); real = {}
    for k in range(len(off) - 1): real.setdefault(off[k], []).append(k)
    ends = sorted(set(off)); new = bytearray(); pos = {}; L = lettering(); sheets = None
    base = len(off) * 4; new += d[base:ends[0]] if ends[0] > base else b''
    raw = lambda k: lz.decompress(d[off[k]:])[0]
    sheets = L.sheet([unpack(raw(k)) for k in LETTER])
    for o in ends:
        pos[o] = base + len(new); ks = real.get(o)
        if ks is None: continue
        k = ks[-1]; blob = d[o:ends[ends.index(o) + 1]]; t = None
        if any(x in LETTER for x in ks): t = pack(raw(k), sheets[LETTER.index([x for x in ks if x in LETTER][0])])
        elif k in (0, 342, 36) or 337 <= k <= 340:
            r = raw(k); a = unpack(r)
            if k == 0: small(a, 0, 1); latin(a, 0, 1)
            if k == 342:
                small(a, 7, 1); latin(a, 7, 1); a[80:88, 88:104] = 7; m = mask('TER', False, 8); a[80:80 + m.shape[0], 88:88 + m.shape[1]][m > 0] = 14
            if k == 36: title(a)
            if k >= 337 and k <= 340: banner(k, a)
            t = pack(r, a)
        if t: blob = lz.compress(t); blob += b'\0' * (-len(blob) % 4); assert lz.decompress(blob)[0] == t, k
        new += blob
    out = struct.pack('<%dI' % len(off), *(pos[o] for o in off)) + bytes(new)
    return {f'LANG{g}/IMG.DAT': out + b'\0' * (-len(out) % 4), f'LANG{g}/MAP.DAT': layouts(g)}

def layouts(g):
    d = disc(f'LANG{g}/MAP.DAT'); off = entries(d); out = bytearray(d[:len(off) * 4]); pos = {}
    for k, o in enumerate(off):
        if o >= len(d): pos[o] = len(out)
        if o in pos: continue
        t = bytearray(lz.decompress(d, o)[0]); w = t[0]
        for x, y, ids in lettering().maps.get(k, []):
            for i, c in enumerate(ids):
                for q in range(4): struct.pack_into('<H', t, 2 + 2 * ((y + q // 2) * w + x + 2 * i + q % 2), 0x100 + c * 4 + q)
        b = lz.compress(bytes(t)); b += b'\0' * (-len(b) % 4); pos[o] = len(out); out += b
    struct.pack_into('<%dI' % len(off), out, 0, *(pos[o] for o in off)); assert len(out) <= 2048; return bytes(out)

def patch_exe(exe, g):
    for old, new in lettering().sites:
        n = [m.start() for m in re.finditer(re.escape(old), bytes(exe))]; assert n, (g, old)
        assert len(n) <= 2, (g, old, n)
        for p in n: exe[p:p + len(old)] = new
    a = struct.pack('<5H', 0x30, 0x35, 0x36, 0x37, 0x34); b = struct.pack('<5H', 0x35, 0x36, 0x37, 0, 0)
    head = struct.pack('<3H', 0x30, 0x35, 0x36); n = [m.start() for m in re.finditer(re.escape(head), bytes(exe))]; assert len(n) == 2, n
    for p in n: assert exe[p:p + 10] == a, exe[p:p+12].hex(); exe[p:p + 10] = b

def patch_layout(exe, g):
    """Two places had 40 px for the troop type, too narrow for "Infantry": the hire quantity box (from cell (12, 6) to (11, 4)) and the
    command window, where an equipped item's icon covered the last letter (from cell 7 to 6, in line with name and class)."""
    old = struct.pack('<2I', 0x2405000c, 0x24060006); n = [m.start() for m in re.finditer(re.escape(old), bytes(exe)) if m.start() % 4 == 0]
    n = [p for p in n if struct.unpack_from('<I', exe, p + 8)[0] == 0xafa00010]; assert len(n) == 1, (g, [hex(x) for x in n])
    struct.pack_into('<2I', exe, n[0], 0x2405000b, 0x24060004)
    n = [p for p in range(0, len(exe) - 72, 4) if struct.unpack_from('<I', exe, p)[0] == 0x24050007 and struct.unpack_from('<I', exe, p + 32)[0] == 0x24060005
         and struct.unpack_from('<2I', exe, p + 64) == (0x24070002, 0x24420068)]; assert len(n) == 1, (g, [hex(x) for x in n])
    struct.pack_into('<I', exe, n[0], 0x24050006)

if __name__ == '__main__':
    from PIL import Image
    L = lettering(); print('glyphs free', len(L.free)); o = os.path.join(ROOT, 'work', 'source', 'scan')
    f = files(1)['LANG1/IMG.DAT']; off = entries(f); print('IMG.DAT', len(disc('LANG1/IMG.DAT')), '->', len(f))
    im = {k: unpack(lz.decompress(f[off[k]:])[0]) for k in (0, 36, 37, 38, 39, 337, 338, 339, 340, 342)}
    T = np.concatenate([im[k].reshape(16, 8, 16, 8).swapaxes(1, 2).reshape(-1, 8, 8) for k in LETTER])
    rows = []
    for old, new in L.sites + [(b'', bytes(i)) for i, _ in FIXED]:
        for q in range(0, len(new), 12):
            r = np.hstack([np.vstack([np.hstack(T[i*4:i*4+2]), np.hstack(T[i*4+2:i*4+4])]) for i in new[q:q+12]]); rows.append(np.pad(r, ((0, 2), (0, 192 - r.shape[1]))))
    v = np.vstack(rows); pal = np.array([60, 255, 128, 0] + [90] * 12, np.uint8); Image.fromarray(np.kron(pal[v], np.ones((3, 3), np.uint8))).save(o + '/g1.png')
    W = [im[k] for k in (0, 36, 342, 337, 338, 339, 340)]; H = max(a.shape[0] for a in W); Image.fromarray(np.kron(np.hstack([np.pad(a, ((0, H - a.shape[0]), (0, 4))) for a in W]) * 17, np.ones((3, 3), np.uint8)).astype(np.uint8)).save(o + '/g2.png')
