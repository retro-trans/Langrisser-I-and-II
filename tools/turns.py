"""Play unattended and keep a contact sheet of the distinct frames.
  py -3.11 tools/turns.py <out.png> <seconds> [frames between shots]                 from where the game stands
  py -3.11 tools/turns.py <out.png> <seconds> [frames] --jump <slot> <n> [n ...]     one sheet per scenario (out-<n>.png), from a scenario-select state
Presses circle through dialogue, leaves the setup menu by Sortie, and ends the phase when the map has been still for a while."""
import sys, time, numpy as np
from play import *
import route
def play(out, limit, step='60', most=48):
    t = time.time(); keep = []; still = 0; last = []; n = 0; sorties = 0
    while time.time() - t < limit and len(keep) < most:
        duck('act', '--fast', *(['circle:6'] if n % 3 else ['cross:6'] if n and sorties else ['circle:6']), 'wait:' + step); n += 1
        im = Image.open(D + r'\latest.png').convert('RGB'); a = np.asarray(im.resize((74, 56))).astype(int)
        if a.mean() < 8: continue
        if any(abs(a - b).mean() < 4 for b in last): still += 1
        else: still = 0; keep.append(im.copy())
        last = (last + [a])[-6:]
        if route.setup():
            sorties += 1; ok = route.deploy()
            if sorties > 3: break
        elif still > 5:
            still = 0; [duck('act', x, 'wait:40') for x in ('cross:6', 'cross:6', 'cross:6', 'start:6', 'up:6', 'circle:6')]
    w = 6; I = Image.new('RGB', (300 * w, 226 * max(1, (len(keep) + w - 1) // w)))
    for i, im in enumerate(keep): I.paste(im.resize((298, 224)) if im.width > 320 else im, (300 * (i % w), 226 * (i // w)))
    I.save(out); print(out, len(keep), 'frames', n, 'presses', sorties, 'sorties')
if __name__ == '__main__':
    a = sys.argv[1:]; j = a.index('--jump') if '--jump' in a else len(a); b = a[:j]; step = b[2] if len(b) > 2 else '60'
    if j == len(a): play(b[0], float(b[1]), step)
    else:
        for n in a[j + 2:]: route.jump(a[j + 1], int(n)); play(b[0].replace('.png', f'-{n}.png'), float(b[1]), step)
