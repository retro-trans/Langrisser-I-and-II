"""Decode the scenario event bytecode (section 0) far enough to know who says which text, in script order.
talk ops: 02 unit pos face ? text | 1d unit pos face ? text lo hi (yes/no) | 43 unit pos face ? text c1 c2 c3 ... (choice).
The ops number the texts from 1, the record ids from 0; the printout shows record ids.
Usage: py -3.11 tools/events.py <1|2> <block>   prints the script as "unit: text"."""
import sys, struct
from l12 import *
SIZE = {0:4,1:2,2:6,3:2,4:4,5:4,6:4,7:4,8:3,9:4,0xa:4,0xb:3,0xc:3,0xd:4,0xe:2,0x10:4,0x11:3,0x12:3,0x13:1,0x16:3,0x17:3,0x18:1,0x19:4,0x1a:4,0x1b:1,0x1c:2,0x1d:8,0x1e:2,
        0x1f:5,0x20:5,0x21:4,0x22:4,0x23:2,0x24:4,0x26:6,0x28:1,0x29:4,0x2a:9,0x2b:5,0x2c:6,0x2d:1,0x2e:3,0x2f:1,0x30:2,0x31:1,0x32:2,0x33:13,0x34:2,0x35:1,0x36:4,0x37:3,0x38:2,0x39:1,
        0x3a:3,0x3b:2,0x3c:4,0x3d:2,0x3e:3,0x3f:4,0x40:3,0x41:4,0x42:4,0x43:12,0x44:3,0x45:2,0x46:2,0x47:2,0x48:1,0x49:3,0x4a:3,0x4b:2,0x4c:2,0x4d:1,0x4e:3,0x4f:1,0x50:1,0x51:3,0x52:2,
        0x53:2,0x54:3,0x14:2,0x15:1,0x25:1,0xf:1,0x55:1,0x56:1,0x57:2,0xff:1}
def sweep(x, s, ntext):
    """Linear decode from s; returns (talk list, offset where it failed or None)."""
    out = []; p = s
    while p < len(x):
        op = x[p]; n = SIZE.get(op) if op != 0x27 else x[p+2] + 5 if p + 2 < len(x) else None
        if n is None or p + n > len(x): return out, p
        if op in (2, 0x1d, 0x43):
            t = [x[p+5]] + (list(x[p+6:p+9]) if op == 0x43 else [])
            if max(t) >= ntext: return out, p
            out.append((p, op, x[p+1], x[p+3], x[p+2], t))
        elif op == 0xff: out.append((p, op, 0, 0, 0, []))
        p += n
    return out, None
def script(b):
    sec = parse_scen(b)[0]; x = lz.decompress(sec[0])[0]; nt = len(parse_text(sec[2])[0][5]); h = struct.unpack_from('<H', x)[0]
    best = None
    for s in range(h, len(x)):
        o, f = sweep(x, s, nt)
        c = len({v for q in o for v in q[5]})
        if best is None or c > best[3]: best = (s, o, f, c)
        if f is None: break
    return x, nt, best
if __name__ == '__main__':
    g = int(sys.argv[1]); bl = blocks(disc(f'LANG{g}/SCEN.DAT')); jp = {r['id']: r['jp'] for r in load_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json'))}
    for i in ([int(sys.argv[2])] if len(sys.argv) > 2 else range(len(bl))):
        if parse_scen(bl[i]) is None: continue
        x, nt, r = script(bl[i]); t = {v for o in r[1] for v in o[5]}
        print(f'== {i}: start {r[0]:#x} len {len(x):#x} fail {r[2] if len(r)>2 else None} covered {len(t)}/{nt}')
        if len(sys.argv) > 2:
            for p, op, u, f, pos, ts in r[1]: print(f'{p:04x} {op:02x} unit {u:02x} face {f:3d} pos {pos} |', ' / '.join(f'{v - 1:03d}:'+jp.get(f'L{g}.{i:03d}.5.{v - 1:03d}', '?')[:40] for v in ts))
