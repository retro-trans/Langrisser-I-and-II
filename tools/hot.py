"""Hot reload: put the current build into a savestate that was made with an older one.
Usage: py -3.11 tools/hot.py snap <slot>   save the emulator state and remember which build it belongs to
       py -3.11 tools/hot.py load <slot>   load it and update program, shared text/font, scenario text and file positions
Not updated: pictures already in video memory (status font, menu lettering), text already converted to pixels,
and any byte the running game has changed (counted as "kept")."""
import os, shutil, struct, sys
from l12 import *
from play import duck
import vwf, trans, build
C = os.path.join(ROOT, 'work', 'source', 'cache'); BUILT = os.path.join(C, 'built'); STATES = os.path.join(C, 'states')
NAMES = ('EXE', 'FONT', 'SCEN')
def store(files):
    """called by build.py: keeps the built files and the disc layout for the next snap/load"""
    shutil.rmtree(BUILT, True); os.makedirs(BUILT)
    for g in (1, 2):
        for n, p in zip(NAMES, (f'LANG{g}.EXE', f'LANG{g}/FONT.DAT', f'LANG{g}/SCEN.DAT')): open(os.path.join(BUILT, f'{g}.{n}'), 'wb').write(files[p])
def ram():
    p = os.path.join(C, 'ram.bin')
    if os.path.exists(p): os.remove(p)
    r = duck('debug', 'dumpram', p); assert r.returncode == 0, r.stdout + r.stderr; return bytearray(open(p, 'rb').read())
def layout(files_dir=None):
    """{name in LANGg: (lba, size)} from the output image"""
    o = os.path.join(ROOT, 'work', 'output'); img = next(os.path.join(o, f) for f in os.listdir(o) if f.endswith('(Track 1).bin')); out = {}
    with open(img, 'rb') as f:
        def rd(l, n): 
            b = b''
            for i in range((n + 2047) // 2048): f.seek((l + i) * 2352 + 24); b += f.read(2048)
            return b[:n]
        def walk(l, n, pre):
            d = rd(l, n); p = 0
            while p < len(d):
                if not d[p]: p = (p // 2048 + 1) * 2048; continue
                nm = d[p+33:p+33+d[p+32]]; l2, s2 = struct.unpack_from('<I', d, p + 2)[0], struct.unpack_from('<I', d, p + 10)[0]
                if len(nm) > 1:
                    nm = nm.decode()
                    if d[p+25] & 2: walk(l2, s2, pre + nm + '/')
                    else: out[pre + nm] = (l2, s2)
                p += d[p]
        r = rd(16, 2048); walk(struct.unpack_from('<I', r, 158)[0], struct.unpack_from('<I', r, 166)[0], '')
    return out
def main(cmd, slot):
    d = os.path.join(STATES, slot)
    if cmd == 'snap':
        r = duck('save', slot); assert r.returncode == 0, r.stdout; shutil.rmtree(d, True); shutil.copytree(BUILT, d); print('saved', slot); return
    r = duck('load', slot); assert r.returncode == 0, r.stdout; m = ram(); g = m[0x10051] - 0x30
    if g not in (1, 2): print('no game program loaded; nothing to update'); return
    rd = lambda base, n: open(os.path.join(base, f'{g}.{n}'), 'rb').read()
    new = bytearray(m); kept = {}
    def put(addr, old, neu, name):
        for i in range(max(len(old), len(neu))):
            a, b = old[i:i+1], neu[i:i+1]
            if a == b or not b: continue
            q = addr + i & 0x1fffff
            if not a or m[q] == a[0]: new[q] = b[0]
            elif m[q] != b[0]: kept[name] = kept.get(name, 0) + 1
    put(0x80010000, rd(d, 'EXE')[0x800:], rd(BUILT, 'EXE')[0x800:], 'program')
    f = vwf.GAMES[g]['font']; put(f, rd(d, 'FONT')[:build.POOL_END], rd(BUILT, 'FONT')[:build.POOL_END], 'font')
    A, B = blocks(rd(d, 'SCEN')), blocks(rd(BUILT, 'SCEN')); at = build.BUF[g] & 0x1fffff; k = None
    for i, b in enumerate(A):
        if len(b) > 64 and sum(x == y for x, y in zip(b[:4096], m[at:at + 4096])) > .97 * min(4096, len(b)): k = i; put(build.BUF[g], b, B[i], 'scenario'); break
    L = layout(); n = 0; bcd = lambda v: v // 10 << 4 | v % 10
    for p, (lba, size) in L.items():
        if not p.startswith(f'LANG{g}/'): continue
        q = 0; key = p.split('/')[1].encode() + b'\0'
        while (q := m.find(key, q + 1)) > 0:
            if m[q-1] == 0 or m[q-8] <= 0x74:
                s = struct.unpack_from('<I', m, q - 4)[0]
                if 0 < s < 1 << 24 and m[q-9:q-8] is not None and q > 0x80000: t = lba + 150; new[q-8:q-4] = bytes((bcd(t // 4500), bcd(t // 75 % 60), bcd(t % 75), 0)); new[q-4:q] = struct.pack('<I', size); n += 1
    i = w = 0
    while i < len(m):
        if m[i] == new[i]: i += 1; continue
        j = i; e = i + 1
        while j < len(m) and j - e < 32 and e - i < 980:
            if m[j] != new[j]: e = j + 1
            j += 1
        r = duck('debug', 'write', hex(0x80000000 + i), bytes(new[i:e]).hex()); assert r.returncode == 0, r.stdout + r.stderr; w += 1; i = e
    print(f'game {g}, scenario block {k}, {n} file records, {w} writes, kept {kept}')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
