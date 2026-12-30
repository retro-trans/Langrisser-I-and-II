"""Langrisser II: which ending pages (group 7 of SCEN blocks 101-105) each ending can show.
The routine at 8004757c walks a small script from FIGHT.DAT (offset table at +0x10):
f5 t: show | f6 lo hi: jump | f7 n.. ff lo hi: jump unless the ending is listed | f8 n.. ff a b: show a if the ending is listed, else b |
f9/fb/fd c a b: show a or b | fa/fc/fe c lo hi: maybe jump | other: end."""
import struct, sys
from l12 import *
ENDINGS = range(80, 93)                 # stage numbers of the thirteen endings
def tables():
    """({ending: (scenario block, [character scripts])}, FIGHT.DAT)"""
    e = disc('LANG2.EXE'); b = lambda a: e[a - 0x80010000 + 0x800]; w = lambda a: struct.unpack_from('<I', e, a - 0x80010000 + 0x800)[0]; r = {}
    for k in ENDINGS:
        p = w(0x8007b794 + 4 * k); L = []
        while b(p) != 255: L.append(b(p)); p += 1
        r[k] = (100 + b(0x80079520 + k), L)
    return r, disc('LANG2/FIGHT.DAT')
def walk(t, ch, k):
    u16 = lambda p: t[p] | t[p + 1] << 8
    seen, use, todo = set(), [], [u16(u16(0x10) + 2 * ch)]
    while todo:
        p = todo.pop()
        if p in seen: continue
        seen.add(p); op = t[p]
        if op == 0xf5: use.append(t[p + 1]); todo.append(p + 2)
        elif op == 0xf6: todo.append(u16(p + 1))
        elif op in (0xf7, 0xf8):
            q = t.index(255, p + 1); hit = k in t[p + 1:q]
            if op == 0xf7: todo.append(q + 3 if hit else u16(q + 1))
            else: use.append(t[q + 1 if hit else q + 2]); todo.append(q + 3)
        elif op in (0xf9, 0xfb, 0xfd): use += [t[p + 2], t[p + 3]]; todo.append(p + 4)
        elif op in (0xfa, 0xfc, 0xfe): todo += [u16(p + 2), p + 4]
    return use
def used():
    """{SCEN block index: set of group 7 record numbers any of its endings can show}"""
    r, t = tables(); u = {}
    for k, (b, L) in r.items():
        for ch in L: u.setdefault(b - 1, set()).update(x - 1 for x in walk(t, ch, k))
    return u
if __name__ == '__main__':
    r, t = tables(); print(len(t), [hex(x) for x in struct.unpack_from('<10H', t)], r)
    for b, u in sorted(used().items()): print(b, len(u), sorted(u))
