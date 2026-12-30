"""Names stored in LANG1.EXE / LANG2.EXE as half-width katakana behind two pointer tables (255 classes, 196/167 units).
They are drawn on two kinds of surface:
 - 8x8 tiles (status bar, unit lists, battle screen) straight from the tables: these get the short names of
   short_names.json (at most 9 cells), written over the old strings. The kana tiles hold Latin letters (gfx.latin).
 - the dialogue font, classes only, through a converter: it is replaced by a lookup of the full names of classes.json,
   which are stored one after another in the shared pool."""
import os, re, struct
from l12 import *
import enc, vwf, short_names
CONV = {1: 0x800168e8, 2: 0x800169c0}      # katakana -> font codes(src, dst)
ENTRY = {1: 0x80016a60, 2: 0x80016b28}     # class name in the dialogue font(class, dst)
TABLE = {1: 0x8007a4cc, 2: 0x8007a928}
COUNT = 255
LABEL = {1: 0x80010558, 2: 0x80010564}
G = os.path.join(ROOT, 'work', 'glossary')
off = lambda a: a - 0x80010000 + 0x800
# the 55 tiles the unchanged draw routines reach with a single byte: letter -> tile, string byte
CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.\'-'
TILE = dict(zip(CHARS, list(range(0x41, 0x6f)) + list(range(0x72, 0x7b))))
code = lambda t: 0xb0 if t == 0x6e else t + 0x70 if t < 0x6e else t + 0x35
CODE = {c: code(t) for c, t in TILE.items()} | {' ': 0x75}      # 0x75 -> tile 0x40, blank in both fonts
def short(s): assert len(s) <= 9, s; return bytes(CODE[c] for c in s) + b'\0'

def kana(b): return ''.join(chr(c + 0xfec0) if 0xa1 <= c <= 0xdf else chr(c) for c in b)
def read(exe, g):
    out = []
    for i in range(COUNT):
        o = off(struct.unpack_from('<I', exe, off(TABLE[g]) + 4 * i)[0]); out.append(kana(exe[o:exe.index(b'\0', o)]))
    return out

def patch(exe, g, pool):
    names = load_json(os.path.join(G, 'classes.json'))['classes']; base = vwf.GAMES[g]['font'] + vwf.FREE + len(pool); idx = []; order = []
    for k in read(exe, g):
        en = names[k]['en'] if k.strip() else ''
        if en not in order: order.append(en); b = enc.encode(en); assert len(b) < 24, en; pool += b + b'\0'
        idx.append(order.index(en))
    pool += b'\0' * (-len(pool) % 4); assert len(order) < 256
    c = CONV[g]; hl = lambda a: ((a + 0x8000) >> 16, a & 0xffff); (h1, l1), (h2, l2) = hl(c), hl(base)
    asm = [0x3C080000 | h1, 0x01044021, 0x91080000 | l1, 0x3C060000 | h2, 0x24C60000 | l2,      # t0 = index[class]; a2 = names
           0x11000007, 0,                                                                        # while t0:
           0x90C20000, 0x24C60001, 0x1440FFFD, 0, 0x1000FFF9, 0x2508FFFF,                        #   skip a string
           0x90C20000, 0x24C60001, 0xA0A20000, 0x1440FFFC, 0x24A50001, 0x03E00008, 0]            # copy
    assert 0x100 + 4 * len(asm) <= ENTRY[g] - c
    exe[off(c):off(c) + COUNT] = bytes(idx); struct.pack_into('<%dI' % len(asm), exe, off(c) + 0x100, *asm)
    struct.pack_into('<2I', exe, off(ENTRY[g]), 0x08000000 | (c + 0x100 & 0xfffffff) >> 2, 0)
    # 8x8 names
    sh = load_json(os.path.join(G, 'short_names.json'))['names']; free = set(); todo = []; seen = {}
    for a, L in short_names.tables(g):
        for i, k in enumerate(L):
            if not k: continue
            p = off(a) + 4 * i; o = off(struct.unpack_from('<I', exe, p)[0]); n = exe.index(b'\0', o) + 1; free |= set(range(o, n + -n % 4)); todo.append((p, sh[k]))
    runs = []
    for o in sorted(free):
        if runs and runs[-1][1] == o: runs[-1][1] = o + 1
        else: runs.append([o, o + 1])
    for a, b in runs: exe[a:b] = b'\0' * (b - a)
    for s in sorted({s for _, s in todo}, key=lambda s: (-len(s), s)):
        b = short(s); r = next((r for r in runs if r[1] - r[0] >= len(b)), None)
        if r is None: seen[s] = vwf.GAMES[g]['font'] + vwf.FREE + len(pool); pool += b; continue
        exe[r[0]:r[0] + len(b)] = b; seen[s] = r[0] - 0x800 + 0x80010000; r[0] += len(b)
    for p, s in todo: struct.pack_into('<I', exe, p, seen[s])
    pool += b'\0' * (-len(pool) % 4)
    # status-bar labels that replace the scenario and turn numbers during the opening and ending scenes, 12 bytes each
    for a, k, en in ((LABEL[g], 'ｵｰﾌﾟﾆﾝｸﾞ', 'Opening'), (LABEL[g] + 12, 'ｴﾝﾃﾞｨﾝｸﾞ', 'Ending')):
        o = off(a); assert kana(exe[o:exe.index(b'\0', o)]) == k; exe[o:o + 12] = short(en).ljust(12, b'\0')

# Memory-card titles (full-width Shift-JIS, shown by the console's card manager). Two inline copies of fixed length,
# "suspend data" at START and normal data 0x94 bytes later, become string loops; the strings use the space this frees.
TITLE = {1: 0x80014430, 2: 0x800144b0}
def wide(s): return ''.join('　' if c == ' ' else chr(ord(c) + 0xfee0) for c in s).encode('cp932') + b'\0'
def patch_titles(exe, g):
    a = TITLE[g]; W = lambda x: struct.unpack_from('<I', exe, off(x))[0]; dst = [W(a + 8), W(a + 12)]
    assert W(a) == W(a + 0x94) == 0x3C058001 and W(a + 4) == 0x24A5013C and W(a + 0x98) == 0x24A50158 and dst == [W(a + 0x9c), W(a + 0xa0)] and W(a + 0x8c) >> 26 == 2
    n = 'I' * g; s1 = wide(f'LANGRISSER {n} Suspend'); s2 = wide(f'LANGRISSER {n}')
    loop = lambda p: [0x3C050000 | (p + 0x8000) >> 16, 0x24A50000 | p & 0xffff] + dst + [0x90A20000, 0x24A50001, 0xA0820000, 0x1440FFFC, 0x24840001]
    j = W(a + 0x8c); data = s1 + s2; assert 0x2c + len(data) <= 0x94
    # leave the first branch through its own jump, placed before the strings
    k = a + 0x24; struct.pack_into('<2I', exe, off(k), j, 0); at = k + 8; t2 = at + len(s1)
    struct.pack_into('<9I', exe, off(a), *loop(at)); exe[off(at):off(a + 0x94)] = data + b'\0' * (0x94 - 0x2c - len(data))
    struct.pack_into('<9I', exe, off(a + 0x94), *loop(t2)); exe[off(a + 0x94 + 0x24):off(a + 0xf0)] = b'\0' * (0xf0 - 0x94 - 0x24)
