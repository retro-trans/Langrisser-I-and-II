"""Function tracer: which of these routines run, and who calls them.
Usage: py -3.11 tools/trace.py <slot> "<act arguments>,<act arguments>..." <addr|name> [addr|name ...] [--hits n] [--timeout s]
  e.g. py -3.11 tools/trace.py 3 "cross:6 wait:80,cross:6 wait:80,start:6 wait:90,up:8 wait:40,circle:6 wait:10" interp getstr      (End Phase: the next event)
Calls made while the buttons are still held are missed: end with a short press. Running to an address is slow, so allow 30 s.
For every candidate: load the state, press the buttons, run to the address; prints caller (ra), a0-a3 and the bytes at a0.
Names stand for the known routines of the game the state is in (ADDR below)."""
import json, sys
from play import *
import route
ADDR = {'draw': (0x80015c20, 0x80015cf8), 'drawgrp': (0x80015c8c, 0x80015d64), 'getstr': (0x80015b58, 0x80015c30), 'run': (0x80015bd0, 0x80015ca8), 'putglyph': (0x80016304, 0x800163dc),
        'copystr': (0x80038940, 0x800371e0), 'LoadImage': (0x80066064, 0x80064564), 'section': (0x8001eec0, 0x8001db60), 'menuglyph': (0x8001c248, 0x8001b770), 'interp': (0x8003f3fc, 0x8003dc60)}
def js(*a):
    r = duck('debug', *a)
    try: return json.loads(r.stdout) if r.returncode == 0 else None
    except ValueError: return None
if __name__ == '__main__':
    a = sys.argv[1:]; hits = 3; tmo = '30'
    for o in ('--hits', '--timeout'):
        if o in a:
            i = a.index(o); v = a[i + 1]; del a[i:i + 2]
            if o == '--hits': hits = int(v)
            else: tmo = v
    slot, keys, cand = a[0], a[1].split(','), a[2:]
    for c in cand:
        duck('load', slot); duck('act', 'wait:60'); g = route.game(); ad = ADDR[c][g - 1] if c in ADDR else int(c, 16); [duck('act', *k.split()) for k in keys]; seen = {}
        for k in range(hits * 4):
            if duck('debug', 'until', hex(ad), '--timeout', tmo).returncode: break
            r = js('regs')['registers']; key = r['ra']; seen[key] = seen.get(key, 0) + 1
            if seen[key] == 1:
                p = int(r['a0'], 16); b = js('read', hex(p), '16') if 0x80010000 <= p < 0x801ffff0 else None
                print(f"{c:10} {ad:08x}  ra {key}  a0-a3 {r['a0']} {r['a1']} {r['a2']} {r['a3']}  {b['hex'] if b else ''}")
            if len(seen) >= hits: break
            duck('debug', 'istep')
        if not seen: print(f'{c:10} {ad:08x}  not reached')
