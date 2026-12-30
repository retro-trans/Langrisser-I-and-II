"""Scene preview: show any dialogue lines of the current build in the running game, in the game's own window.
Usage: py -3.11 tools/preview.py <out.png> <slot> <id> [id ...] [--keys "start:6 wait:60,up:6 wait:30,circle:6 wait:30"]
   e.g. py -3.11 tools/preview.py a.png 3 L2.045.5.012 L2.045.5.013
<slot>  savestate of the same game made with hot.py snap, standing just before an event (default keys: End Phase on turn 1)
How: stop at the entry of the event interpreter (argument = event pointer), write an event of plain talk ops there, and point the
dialogue group of the loaded scenario at the wanted strings, copied to the unused end of the scenario buffer.
Texts are numbered from 1 in the talk ops. Speaker name and portrait are those of the event that was due. The state is spoiled afterwards: load it again."""
import struct, sys, json
from l12 import *
from play import *
import hot, build, route, charmap
INTERP = {1: 0x8003f3fc, 2: 0x8003dc60}
END = 0x7000                       # size of the scenario buffer
def rd(a, n): return bytes.fromhex(json.loads(duck('debug', 'read', hex(a), str(n)).stdout)['hex'].replace(' ', ''))
def wr(a, b):
    for i in range(0, len(b), 256): r = duck('debug', 'write', hex(a + i), b[i:i+256].hex()); assert r.returncode == 0, r.stdout + r.stderr
def strings(g, ids):
    B = blocks(open(os.path.join(hot.BUILT, f'{g}.SCEN'), 'rb').read()); out = []
    for i in ids:
        _, b, k, n = i.split('.'); s = parse_scen(B[int(b)])[0][2]; t = struct.unpack_from('<8I', s); out.append(charmap.split(s[t[int(k)]:])[int(n)][1])
    return out
def main(out, slot, ids, keys):
    hot.main('load', slot); act = lambda *a: duck('act', *a); act('wait:60'); g = route.game(); assert all(i.startswith(f'L{g}.') for i in ids), 'the state holds the other game'
    for k in keys: act(*k.split())
    r = duck('debug', 'until', hex(INTERP[g]), '--timeout', '30'); assert r.returncode == 0, 'no event came up: ' + r.stdout + r.stderr
    a0 = int(json.loads(duck('debug', 'regs').stdout)['registers']['a0'], 16); ev = rd(a0, 128); q = next((i for i in range(len(ev) - 6) if ev[i] == 2 and ev[i+1] < 64), None)
    head = ev[q:q+5] if q is not None else bytes((2, 1, 0, 0xff, 0)); S = strings(g, ids); body = b'\0'.join(S) + b'\0'
    buf = build.BUF[g]; tab = struct.unpack('<4I', rd(buf, 16)); at = END - (len(body) + 3 & ~3); assert at >= tab[3], 'the loaded scenario leaves too little room; use fewer lines'
    wr(buf + at, body); wr(buf + tab[2] + 5 * 4, struct.pack('<I', at - tab[2])); wr(a0, b''.join(head + bytes((n + 1,)) for n in range(len(ids))) + b'\xff')
    im = []; act('wait:400')      # the window and the portrait take their time
    for s in S:
        for page in range(s.count(b'\x07') + 1):
            last = None; same = 0
            for k in range(16):      # until the typing stops: same picture three times, the blinking arrow aside
                act('wait:90'); i = Image.open(D + r'\latest.png').convert('RGB'); t = i.crop((80, 60, 260, 122)).tobytes()
                same = same + 1 if t == last else 0
                if same == 2: break
                last = t
            im.append(i.copy()); act('circle:4', 'wait:40')
    w = min(4, len(im)); I = Image.new('RGB', (300 * w, 226 * ((len(im) + w - 1) // w)))
    for i, x in enumerate(im): I.paste(x, (300 * (i % w), 226 * (i // w)))
    I.save(out); print(len(im), 'pages')
if __name__ == '__main__':
    a = sys.argv[1:]; keys = 'cross:6 wait:80,cross:6 wait:80,start:6 wait:90,up:8 wait:40,circle:6 wait:10'
    if '--keys' in a: i = a.index('--keys'); keys = a[i+1]; del a[i:i+2]
    main(a[0], a[1], a[2:], keys.split(','))
