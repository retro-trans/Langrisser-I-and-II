"""English side of the text encoding: characters -> FONT.DAT slots, widths, glyph bitmaps, byte strings.
Slots 0x55-0x5E stay digits because the game prints numbers with them; 0x54 is a digit-wide blank."""
import re
from font_glyphs import GLYPHS, GAP
PUNCT = '!?.,\'"-:;()/&+%*=[]^>#$_~—…×○△•♪'
SLOT = {}
for _i, _c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz' + PUNCT): SLOT[_c] = _i
for _i, _c in enumerate('1234567890'): SLOT[_c] = 0x55 + _i
SLOT['\u2007'] = 0x54                   # figure space
SLOT[' '] = 0x5F
ALIAS = {'’': "'", '‘': "'", '“': '"', '”': '"', '–': '—', '\u3000': '\u2007'}
SRC = {'—': '`', '…': '{', '×': '|', '○': '^', '△': '\\', '•': '@'}
EXTRA = {'^': (5, 2, [0x04, 0x0A, 0x11]), '…': (7, 8, [0x49, 0x49]), '♪': (5, 2, [0x04, 0x06, 0x05, 0x05, 0x04, 0x1C, 0x1C]), '•': (3, 4, [7, 7, 7]), "'": (2, 1, [1, 1, 2])}
CELL = 12                               # cells of code 5 and of glyphs beyond the width table

def glyph(c):
    """(ink width, top row, rows) in the 12 px face."""
    return EXTRA.get(c) or GLYPHS[12][SRC.get(c, c)]

def adv(c):
    c = ALIAS.get(c, c)
    if c == ' ': return 3
    if c == '\u2007' or c.isdigit(): return 6
    return glyph(c)[0] + GAP

def widths():
    w = [CELL] * 237
    for c, s in SLOT.items(): w[s] = adv(c)
    return w

def cell(c):
    """18-byte packed 12x12 bitmap."""
    v = 0
    if c not in (' ', '\u2007'):
        w, top, rows = glyph(c); pad = (5 - w + 1) // 2 if c.isdigit() else 0
        for i, r in enumerate(rows): v |= r << (12 - w - pad) << (12 * (11 - top - i))
    return v.to_bytes(18, 'big')

TOK = re.compile(r'<(\d)(?::(\d+))?>')
def encode(t):
    """Text with <n> / <n:arg> control tokens -> bytes. Raises on characters without a glyph."""
    o = bytearray(); i = 0
    while i < len(t):
        m = TOK.match(t, i)
        if m:
            o.append(int(m[1])); i = m.end()
            if m[2] is not None: o.append(int(m[2]))
            continue
        c = ALIAS.get(t[i], t[i])
        if c not in SLOT: raise ValueError('no glyph for %r in %r' % (c, t))
        o.append(SLOT[c] + 10); i += 1
    return bytes(o)

def width(t, names=None, runtime=60):
    """Pixel width of one line. names: list for <9:n>; <2>/<3> count as `runtime` px."""
    w = 0; i = 0
    while i < len(t):
        m = TOK.match(t, i)
        if m:
            k = m[1]; i = m.end()
            if k == '5': w += CELL
            elif k == '9': w += width(names[int(m[2]) + 1]) if names and int(m[2]) + 1 < len(names) else runtime
            elif k in '23': w += runtime if k == '2' else 18
            continue
        w += adv(t[i]); i += 1
    return w
