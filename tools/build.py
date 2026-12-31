"""Build the patched track 1 into work/output. Usage: py -3.11 tools/build.py [--ids] [--check]
--ids shows record ids instead of untranslated text; --check stops after the data checks."""
import collections, os, sys
from l12 import *
import credits, endings, enc, wrap, trans, vwf, font_build, image
try: import exe_text
except ImportError: exe_text = None
try: import gfx
except ImportError: gfx = None
VERSION = '0.8.0'
BUF = {1: 0x80163a00, 2: 0x80179c00}            # scenario buffer (0x7000 bytes)
LIMIT = 0x7000
TEXTBUF = {1: (0x800aef30, (0x80013a54, 0x80019890, 0x80033524, 0x800389e0, 0x800395f8, 0x8003ae2c, 0x8003d43c, 0x8003f30c, 0x8005fe94, 0x8005ff30)),
           2: (0x800aa820, (0x80013ad4, 0x80019954, 0x80031f74, 0x80037280, 0x80037e98, 0x800396f8, 0x8003bd24, 0x8003db70, 0x8005e3a8, 0x8005e444))}
POOL, POOL_END, TB_END = vwf.FREE, 0x6400, 0x6C00   # inside FONT.DAT: shared strings, then the 2 KB text buffer
# class: (width px, rows on the first page, rows on later pages); classes without an entry are not reflowed
FLOW = {5: (168, 3, 4), 7: (190, 7, 7), 8: (192, 4, 4)}
DEMO = (224, 6, 6)
UNITS = (224, 4, 4)                              # unit demo of game II (100.6.000-006): the window shows four rows, the title included

def flow(rid, c):
    """(line width px, rows on the first page, rows on later pages) of a record, or None."""
    b = int(rid.split('.')[1]) if rid.startswith('L2') else 0
    if c == 7 and b >= 101: return FLOW[8]                              # endings use the epilogue window
    if b == 100 and rid.split('.')[2] == '6' and int(rid.split('.')[3]) < 7: return UNITS
    if b in (100, 106) and rid.split('.')[2] == '6': return DEMO        # opening, unit demo and credits are laid out by hand
    return FLOW.get(c)

def w32(b, a, v): struct.pack_into('<I', b, a - 0x80010000 + 0x800, v)
def r32(b, a): return struct.unpack_from('<I', b, a - 0x80010000 + 0x800)[0]

def move_textbuf(exe, g):
    """The dialogue buffer holds 512 bytes; English needs more. Point its ten users at the font area."""
    old, sites = TEXTBUF[g]; new = vwf.GAMES[g]['font'] + POOL_END
    for a in sites:
        h, l = r32(exe, a), r32(exe, a + 4); assert h >> 26 == 15 and l >> 26 == 9
        assert ((h & 0xffff) << 16) + ((l & 0xffff) ^ 0x8000) - 0x8000 == old, hex(a)
        w32(exe, a, h & 0xffff0000 | (new + 0x8000) >> 16); w32(exe, a + 4, l & 0xffff0000 | new & 0xffff)

class Build:
    def __init__(s, g, ids=False):
        s.g = g; s.ids = ids; s.st = trans.Store(g); s.miss = collections.Counter(); s.done = collections.Counter(); s.warn = []; s.cache = {}
        s.jp = {r['id']: r['jp'] for r in load_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json'))}
        s.endings = endings.used() if g == 2 else {}
        s.names = [s.text(f'L{g}.000.1.{i:03d}') for i in range(200) if f'L{g}.000.1.{i:03d}' in s.jp]
    def text(s, rid):
        """Final token text of one record."""
        jp = s.jp[rid]; c = trans.gclass(rid); e = s.st.get(rid, jp)
        if e is None:
            if not re.sub(r'<[^>]*>', '', jp).strip(): return jp
            s.miss[c] += 1; _, b, k, i = rid.split('.'); return f'#{b}.{k}.{i}'
        s.done[c] += 1
        f = flow(rid, c); c = f
        if f and (c, e) not in s.cache:
            w, a, b = f; t = wrap.wrap(e, w, a, b, s.names); s.cache[c, e] = t
            s.warn += [f'{rid} {x}' for x in wrap.check(t, w, a, b, s.names)]
        return s.cache.get((c, e), e)
    def group(s, b, k, n):
        # The five ending blocks carry the text of every ending; English only fits without the pages an ending never shows.
        skip = set(range(n)) - s.endings[b] if s.g == 2 and k == 7 and b in s.endings else ()
        r = b''.join((b'' if i in skip else enc.encode(s.text(f'L{s.g}.{b:03d}.{k}.{i:03d}'))) + b'\0' for i in range(n)); return r + b'\0' * (-len(r) % 4)
    def scen(s, pool):
        """pool: bytearray that receives the groups shared by all scenarios (at font + POOL)."""
        base = vwf.GAMES[s.g]['font'] + POOL; src = blocks(disc(f'LANG{s.g}/SCEN.DAT')); out = []; shared = {}; s.sizes = []
        com = parse_text(parse_scen(src[0])[0][2])
        for k in (0, 3, 2, 1):
            d = s.group(0, k, len(com[0][k]))
            if len(pool) + len(d) <= POOL_END - POOL: shared[com[2][k]] = base + len(pool); pool += d
        for i, b in enumerate(src):
            p = parse_scen(b)
            if p is None: out.append(b); continue
            sec = list(p[0]); gr, _, raw = parse_text(sec[2]); n = len(gr); so = (len(sec) + 1) * 4 + sum(len(x) + -len(x) % 4 for x in sec[:2]); tab = [None] * n; body = b''
            for k in range(n):
                if not raw[k]: continue
                if k == n - 1 and False: pass
                if raw[k] == com[2][4]: tab[k] = n * 4 + len(body); body += b'\0' * 4; continue       # old dictionary: unused
                if raw[k] in shared and i != 106: tab[k] = (shared[raw[k]] - BUF[s.g] - so) & 0xffffffff; continue
                tab[k] = n * 4 + len(body); body += s.group(i, k, len(gr[k]))
            last = n * 4 + len(body)
            for k in range(n - 1, -1, -1):
                if tab[k] is None: tab[k] = tab[k + 1] if k + 1 < n else last
            sec[2] = struct.pack('<%dI' % n, *tab) + body
            d = build_scen(sec); s.sizes.append((len(d), i))
            if len(d) > (len(b) if i == 106 else LIMIT): s.warn.append(f'L{s.g}.{i:03d} block {len(d):#x} too large')
            out.append(d)
        return join_blocks(out)
    def files(s):
        g = s.g; d = f'LANG{g}/'; pool = bytearray(); f = {d + 'SCEN.DAT': s.scen(pool)}
        exe = bytearray(disc(f'LANG{g}.EXE')); vwf.patch_exe(exe, g); move_textbuf(exe, g)
        exe_text.patch(exe, g, pool); exe_text.patch_titles(exe, g); gfx.patch_exe(exe, g); gfx.patch_layout(exe, g); f.update(gfx.files(g))
        font = font_build.build(g, disc(d + 'FONT.DAT')); font[POOL:] = b'\0' * (len(font) - POOL); assert len(pool) <= POOL_END - POOL, hex(len(pool))
        font[POOL:POOL + len(pool)] = pool; s.pool = len(pool)
        f[d + 'FONT.DAT'] = bytes(font); f[f'LANG{g}.EXE'] = bytes(exe)
        return f

if __name__ == '__main__':
    files = {}; bad = 0
    for g in (1, 2):
        b = Build(g, '--ids' in sys.argv); files.update(b.files()); bad += len(b.warn)
        print(f'L{g}: translated {dict(sorted(b.done.items()))} missing {dict(sorted(b.miss.items()))} pool {b.pool}/{POOL_END-POOL} largest block {max(b.sizes)}')
        for w in b.warn[:40]: print('  !', w)
        if len(b.warn) > 40: print('   ...', len(b.warn), 'warnings')
    files['LANG2/BG.DAT'] = credits.patch()
    if '--check' in sys.argv: sys.exit(bool(bad))
    o = os.path.join(ROOT, 'work', 'output'); t1 = os.path.join(o, f'Langrisser I & II (English v{VERSION}) (Track 1).bin')
    print(image.write_image(files, t1)); import hot; hot.store(files)
    import movie_put; print('movies:', movie_put.put(t1))
    t2 = 'Langrisser I & II (Japan) (Track 2).bin'
    if not os.path.exists(os.path.join(o, t2)): os.link(os.path.join(ROOT, t2), os.path.join(o, t2))
    cue = open(os.path.join(ROOT, 'Langrisser I & II (Japan).cue')).read().replace('(Japan) (Track 1)', f'(English v{VERSION}) (Track 1)')
    open(os.path.join(o, f'Langrisser I & II (English v{VERSION}).cue'), 'w').write(cue); print('done')
