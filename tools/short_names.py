"""8x8 status-bar names: finds the pointer tables of half-width katakana strings in LANG1/2.EXE.
Usage: py -3.11 tools/short_names.py   lists table address, count, and the strings"""
import struct, sys
from l12 import *
def tables(g):
    """[(table address, [string or None])]"""
    e = disc(f'LANG{g}.EXE'); end = 0x80010000 + len(e) - 0x800; W = lambda a: struct.unpack_from('<I', e, a - 0x8000f800)[0]
    def S(v):
        if not 0x80078000 <= v < end: return None
        o = v - 0x8000f800; s = e[o:o + 16].split(b'\0')[0]
        return s.decode('cp932') if 1 <= len(s) < 16 and any(0xa6 <= c <= 0xdf for c in s) and all(0xa1 <= c <= 0xdf or 0x20 <= c < 0x7f for c in s) else None
    a = 0x80078000; out = []
    while a < end - 16:
        if S(W(a)) and S(W(a + 4)):
            b = a
            while b < end - 16 and any(S(W(b + 4 * k)) for k in range(3)): b += 4
            out.append((a, [S(W(x)) for x in range(a, b, 4)])); a = b
        a += 4
    return out
if __name__ == '__main__':
    for g in (1, 2):
        asm = open(os.path.join(ROOT, 'work', 'source', 'scan', f'LANG{g}.EXE.asm'), encoding='utf-8').read().splitlines()
        for a, L in tables(g):
            lo = (a & 0xffff) - (0x10000 if a & 0x8000 else 0); t = ('-' if lo < 0 else '') + hex(abs(lo))
            print(g, hex(a), len(L), L); print('   ', [l[:8] + ' ' + l[18:] for l in asm if t + '(' in l or l.endswith(', ' + t)][:6])
