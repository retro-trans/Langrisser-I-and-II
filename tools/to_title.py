"""Game-select title (sword, "I / II") from a running boot; saves the state in slot 7. The state is taken before
LANG1/2.EXE is read, so it stays usable after a rebuild. Usage: py -3.11 tools/to_title.py [slot]
Then: play.py out.png "load 7" "circle:6 wait:300" (I)  or  "load 7" "down:4 wait:10" "circle:6 wait:300" (II)"""
import sys, numpy as np
from play import *
REF = np.asarray(Image.open('work/ui/ref/game_select.png').convert('RGB')).astype(int)
SLOT = sys.argv[1] if len(sys.argv) > 1 else '7'
def title():
    a = np.asarray(Image.open(D + r'\latest.png').convert('RGB')).astype(int)
    return a.shape == REF.shape and abs(a - REF)[:160].mean() < 12
for k in range(12):
    duck('act', '--fast', 'start:6', 'wait:30')
    if title() or (duck('act', '--fast', 'wait:20') and title()): print('title', k, duck('save', SLOT).stdout[-60:]); break
    duck('act', '--fast', 'wait:60')
else: print('not reached')
