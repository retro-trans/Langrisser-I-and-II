"""Proportional English glyphs for the 8x12 and 8x8 fonts (drawn for this project).

Each glyph: width in px, top row, then one hex value per row (leftmost pixel = highest bit
of the width). 12-px face: caps rows 1-9, x-height rows 4-9, descenders to row 11.
8-px face: caps rows 0-6, x-height rows 2-6, descender row 7.
Characters outside ASCII that the script uses are mapped onto rare ASCII codes (ALIAS).
"""
import functools
ALIAS = {'—': '`', '–': '`', '…': '{', '→': '}', '×': '|', '○': '^', '△': '\\', '’': "'", '‘': "'", '“': '"', '”': '"', '・': '@'}

F12 = '''
A 5 1 0E 11 11 11 1F 11 11 11 11
B 5 1 1E 11 11 11 1E 11 11 11 1E
C 5 1 0E 11 10 10 10 10 10 11 0E
D 5 1 1E 11 11 11 11 11 11 11 1E
E 4 1 F 8 8 8 E 8 8 8 F
F 4 1 F 8 8 8 E 8 8 8 8
G 5 1 0E 11 10 10 17 11 11 11 0E
H 5 1 11 11 11 11 1F 11 11 11 11
I 3 1 7 2 2 2 2 2 2 2 7
J 4 1 1 1 1 1 1 1 1 9 6
K 5 1 11 11 12 14 18 14 12 11 11
L 4 1 8 8 8 8 8 8 8 8 F
M 5 1 11 1B 1B 15 15 11 11 11 11
N 5 1 11 19 19 15 15 13 13 11 11
O 5 1 0E 11 11 11 11 11 11 11 0E
P 5 1 1E 11 11 11 1E 10 10 10 10
Q 5 1 0E 11 11 11 11 11 15 12 0D
R 5 1 1E 11 11 11 1E 14 12 11 11
S 5 1 0E 11 10 10 0E 01 01 11 0E
T 5 1 1F 04 04 04 04 04 04 04 04
U 5 1 11 11 11 11 11 11 11 11 0E
V 5 1 11 11 11 11 11 0A 0A 04 04
W 5 1 11 11 11 11 15 15 15 0A 0A
X 5 1 11 11 0A 0A 04 0A 0A 11 11
Y 5 1 11 11 11 0A 04 04 04 04 04
Z 5 1 1F 01 01 02 04 08 10 10 1F
0 5 1 0E 11 11 11 11 11 11 11 0E
1 3 1 2 6 2 2 2 2 2 2 7
2 5 1 0E 11 01 01 02 04 08 10 1F
3 5 1 0E 11 01 01 06 01 01 11 0E
4 5 1 02 06 06 0A 0A 12 1F 02 02
5 5 1 1F 10 10 1E 11 01 01 11 0E
6 5 1 06 08 10 1E 11 11 11 11 0E
7 5 1 1F 01 01 02 02 04 04 08 08
8 5 1 0E 11 11 11 0E 11 11 11 0E
9 5 1 0E 11 11 11 11 0F 01 02 0C
a 4 4 6 1 7 9 9 7
b 4 1 8 8 8 E 9 9 9 9 E
c 4 4 6 9 8 8 9 6
d 4 1 1 1 1 7 9 9 9 9 7
e 4 4 6 9 F 8 9 6
f 3 1 3 4 4 7 4 4 4 4 4
g 4 4 7 9 9 9 9 7 1 6
h 4 1 8 8 8 E 9 9 9 9 9
i 1 2 1 0 1 1 1 1 1 1
j 2 2 1 0 1 1 1 1 1 1 1 2
k 4 1 8 8 8 9 A C C A 9
l 1 1 1 1 1 1 1 1 1 1 1
m 5 4 1A 15 15 15 15 15
n 4 4 E 9 9 9 9 9
o 4 4 6 9 9 9 9 6
p 4 4 E 9 9 9 9 E 8 8
q 4 4 7 9 9 9 9 7 1 1
r 3 4 5 6 4 4 4 4
s 4 4 7 8 6 1 1 E
t 3 2 4 4 7 4 4 4 4 3
u 4 4 9 9 9 9 9 7
v 5 4 11 11 11 0A 0A 04
w 5 4 11 11 15 15 15 0A
x 4 4 9 9 6 6 9 9
y 4 4 9 9 9 9 9 7 1 6
z 4 4 F 1 2 4 8 F
! 1 1 1 1 1 1 1 1 0 1 1
" 3 1 5 5 5
# 5 2 0A 0A 1F 0A 0A 1F 0A 0A
$ 5 1 04 0F 14 14 0E 05 05 1E 04
% 5 1 18 19 02 02 04 08 08 13 03
& 5 1 0C 12 12 0C 08 15 12 12 0D
' 1 1 1 1 1
( 3 1 1 2 4 4 4 4 4 2 1
) 3 1 4 2 1 1 1 1 1 2 4
* 5 2 04 15 0E 15 04
+ 5 4 04 04 1F 04 04
, 2 8 1 1 2
- 3 6 7
. 1 8 1 1
/ 4 1 1 1 1 2 2 4 4 8 8
: 1 5 1 1 0 1 1
; 2 5 1 1 0 1 1 2
< 4 2 1 2 4 8 4 2 1
= 4 5 F 0 F
> 4 2 8 4 2 1 2 4 8
? 5 1 0E 11 01 02 04 04 00 04 04
@ 2 5 3 3
[ 2 1 3 2 2 2 2 2 2 2 3
] 2 1 3 1 1 1 1 1 1 1 3
_ 5 11 1F
` 7 6 7F
{ 5 8 15 15
} 7 3 04 02 7F 02 04
| 5 3 11 0A 04 0A 11
^ 7 2 1C 22 41 41 41 22 1C
\\ 7 2 08 08 14 14 22 22 7F
~ 5 5 09 15 12
'''
F8 = '''
A 4 0 6 9 9 F 9 9 9
B 4 0 E 9 9 E 9 9 E
C 4 0 6 9 8 8 8 9 6
D 4 0 E 9 9 9 9 9 E
E 4 0 F 8 8 E 8 8 F
F 4 0 F 8 8 E 8 8 8
G 4 0 6 9 8 B 9 9 7
H 4 0 9 9 9 F 9 9 9
I 3 0 7 2 2 2 2 2 7
J 4 0 1 1 1 1 1 9 6
K 4 0 9 9 A C A 9 9
L 3 0 4 4 4 4 4 4 7
M 5 0 11 1B 15 15 11 11 11
N 4 0 9 D D B B 9 9
O 4 0 6 9 9 9 9 9 6
P 4 0 E 9 9 E 8 8 8
Q 4 0 6 9 9 9 9 A 5
R 4 0 E 9 9 E A 9 9
S 4 0 7 8 8 6 1 1 E
T 5 0 1F 04 04 04 04 04 04
U 4 0 9 9 9 9 9 9 6
V 5 0 11 11 11 0A 0A 04 04
W 5 0 11 11 11 15 15 15 0A
X 4 0 9 9 6 6 6 9 9
Y 5 0 11 11 0A 04 04 04 04
Z 4 0 F 1 2 2 4 8 F
0 4 0 6 9 9 9 9 9 6
1 3 0 2 6 2 2 2 2 7
2 4 0 6 9 1 2 4 8 F
3 4 0 6 9 1 6 1 9 6
4 4 0 2 6 A A F 2 2
5 4 0 F 8 E 1 1 9 6
6 4 0 6 8 8 E 9 9 6
7 4 0 F 1 1 2 2 4 4
8 4 0 6 9 9 6 9 9 6
9 4 0 6 9 9 7 1 1 6
a 4 2 6 1 7 9 7
b 4 0 8 8 E 9 9 9 E
c 3 2 3 4 4 4 3
d 4 0 1 1 7 9 9 9 7
e 4 2 6 9 F 8 6
f 3 0 3 4 7 4 4 4 4
g 4 2 7 9 9 7 1 6
h 4 0 8 8 E 9 9 9 9
i 1 0 1 0 1 1 1 1 1
j 2 0 1 0 1 1 1 1 1 2
k 4 0 8 8 9 A C A 9
l 1 0 1 1 1 1 1 1 1
m 5 2 1A 15 15 15 15
n 4 2 E 9 9 9 9
o 4 2 6 9 9 9 6
p 4 2 E 9 9 E 8 8
q 4 2 7 9 9 7 1 1
r 3 2 5 6 4 4 4
s 3 2 3 4 2 1 6
t 3 1 4 7 4 4 4 3
u 4 2 9 9 9 9 7
v 3 2 5 5 5 5 2
w 5 2 11 11 15 15 0A
x 3 2 5 5 2 5 5
y 4 2 9 9 9 7 1 6
z 4 2 F 1 6 8 F
' 1 0 1 1
, 2 6 1 2
- 3 3 7
. 1 6 1
/ 4 0 1 1 2 2 4 4 8
: 1 2 1 0 0 1
'''
SPACE = {12: 3, 8: 3}                        # advance of a space
GAP = 1                                      # px after every glyph

# raw glyph slots reused for the English face (katakana, spare and unused cells); digits and
# capitals of the original face keep their slots, so runtime numbers still work
SLOTS = {12: list(range(26, 104)) + list(range(124, 130)) + list(range(146, 156)),
         # not 159 (ammunition icon) and nothing from 192 on: the sheet starts at VRAM line 460, row 6 is off screen
         8: list(range(128, 159)) + list(range(160, 188)) + list(range(76, 79)) + list(range(108, 112)) + [190, 191]}
RAW12_DIGITS = 104                           # raw digit cells, redrawn so they sit on the same baseline


def parse(src):
    g = {}
    for ln in src.strip().split('\n'):
        p = ln.split(' ')
        ch = '\\' if p[0] == '\\\\' else p[0]
        g[ch] = (int(p[1]), int(p[2]), [int(v, 16) for v in p[3:]])
    return g


GLYPHS = {12: parse(F12), 8: parse(F8)}
CHARS = [chr(c) for c in range(0x20, 0x7F)]   # index used by the packed codes


@functools.lru_cache(None)
def tables():
    """{mode: (slot per char index, advance per char index)}; slot 0xFF = no glyph"""
    out = {}
    for m in (12, 8):
        slot, adv, free = [0xFF], [SPACE[m]], iter(SLOTS[m])
        for ch in CHARS[1:]:
            if ch in GLYPHS[m]:
                slot.append(next(free))
                adv.append(GLYPHS[m][ch][0] + GAP)
            else:
                slot.append(0xFF)
                adv.append(0)
        out[m] = (slot, adv)
    return out


def bitmap(m, ch, x=0):
    h = 12 if m == 12 else 8
    w, top, rows = GLYPHS[m][ch]
    b = bytearray(h)
    for i, r in enumerate(rows):
        assert r >> w == 0 and top + i < h, (m, ch)
        b[top + i] = (r << (8 - w)) >> x
    return bytes(b)


def patch_font(data):
    """FONT / SFONT / RFONT.BIN with the English glyphs in place"""
    import struct
    d = bytearray(data)
    n = struct.unpack_from('<I', d, 4)[0]
    off = struct.unpack_from('<%dI' % n, d, 8)
    t = tables()
    for m, o, h in ((8, off[2], 8), (12, off[3], 12)):
        for i, ch in enumerate(CHARS):
            s = t[m][0][i]
            if s != 0xFF:
                d[o + s * h:o + s * h + h] = bitmap(m, ch)
    for i in range(10):
        o = off[3] + (RAW12_DIGITS + i) * 12
        d[o:o + 12] = bitmap(12, str(i), 1 + (GLYPHS[12]['0'][0] - GLYPHS[12][str(i)][0] + 1) // 2)   # centred
    return bytes(d)


def width(text, m=12):
    adv = tables()[m][1]
    return sum(adv[ord(ALIAS.get(c, c)) - 0x20] for c in text)
