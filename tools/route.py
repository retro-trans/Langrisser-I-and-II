"""Unattended routes through the front end.
  py -3.11 tools/route.py setup <1|2> <slot>          new game to the first setup menu, then hot.py snap <slot>
  py -3.11 tools/route.py load <1|2>                  the LOAD screen
  py -3.11 tools/route.py select <1|2> <slot>         built-in scenario select, opened on the first regular save row (needs a "Scenario n" save there); snap
  py -3.11 tools/route.py jump <slot> <n>             from such a state: start scenario n
  py -3.11 tools/route.py clear <n>                   in battle: count the scenario as cleared, n comes next
All start from state 7 (game-select title, saved by to_title.py; valid for every build)."""
import os, sys, numpy as np
from play import *
import hot
CODE = {'select': 'right down up left r1 square start select triangle circle', 'sound': 'up down up down left right select circle'}   # tables at 0x80077df8 (I), 0x800762f8 (II)
GATE = {1: '0x80034a84', 2: '0x80033614'}      # branch after the button-code check of the load screen
NUMBER = {1: '0x8007f2ac', 2: '0x8007f7ac'}    # scenario number shown by scenario select
TITLE = os.environ.get('TITLE_SLOT', '7')        # savestates bring their own disc back: use another title state for the original disc
COUNT = {1: '0x8007ee2c', 2: '0x8007f324'}     # commanders to place before Sortie is allowed
FREE = '0x8007f250'             # game I: not 0 = Sortie does not check that everyone is placed
CLEAR = {1: '0x8007ee88', 2: '0x8007f380'}     # set to 1 in battle: the scenario counts as cleared and NUMBER is the next one
def game():
    import json; return int(json.loads(duck('debug', 'read', '0x80010051', '1').stdout)['hex']) - 30
def poke(a, v): r = duck('debug', 'write', a, v.to_bytes(4, 'little').hex()); assert r.returncode == 0, r.stdout + r.stderr
def jump(slot, n):
    hot.main('load', slot); act('wait:80'); poke(NUMBER[game()], n); act('start:10', 'wait:30')
def clear(n): g = game(); poke(NUMBER[g], n); poke(CLEAR[g], 1)
def img(): return np.asarray(Image.open(D + r'\latest.png').convert('RGB')).astype(int)
def act(*a): duck('act', *a)
def setup():      # green digits of the gold box at the top, golden status frame at the bottom
    a = img()
    if a.shape[1] > 400 or a.shape[0] < 222: return False
    s = a[8:36, 20:156]; bar = a[186:222]
    return ((s[..., 1] > 180) & (s[..., 0] < 120) & (s[..., 2] < 150)).sum() > 60 and ((bar[..., 0] > 170) & (bar[..., 1] > 120) & (bar[..., 2] < 90)).sum() > 150
def logo():       # the red bar under the logo: x of the menu cursor, or None. The picture exists with the menu on the left and on the right
    a = img()
    if a.shape[1] > 400 or a.shape[0] < 200: return None
    red = (a[73:76, :, 0] > 150) & (a[73:76, :, 1] < 70); return 51 if red[:, 4:120].mean() > .9 else 210 if red[:, 175:293].mean() > .9 else None
def row():        # title menu: 0 = Start, 1 = Load, None = no cursor visible (it blinks)
    x = logo()
    if x is None: return None
    a = img(); q = [int((a[y:y + 11, x:x + 8, 0] > 180).sum()) for y in (156, 168)]; return None if max(q) < 12 else q.index(max(q))
def loadscreen():  # the two gold side pillars and the white LOAD lettering
    a = img(); return a.shape[1] < 400 and a.shape[0] > 200 and a[60:180, 22:34, 0].mean() > 110 and a[60:180, 264:276, 0].mean() > 110 and (a[40:55, 110:190].min(axis=2) > 200).sum() > 100
def menu_row():    # setup menu: 0 Hire, 1 Equip, 2 Deploy, 3 Sortie (orange arrow left of the words)
    a = img()
    if not setup(): return None
    q = [int(((a[y:y + 13, 24:38, 0] > 220) & (a[y:y + 13, 24:38, 1] > 120) & (a[y:y + 13, 24:38, 2] < 90)).sum()) for y in (50, 66, 82, 98)]
    return q.index(max(q)) if max(q) > 15 else None
def menu(n):       # move to a row of the setup menu and choose it
    for k in range(30):
        r = menu_row()
        if r == n: act('circle:6', 'wait:80'); return True
        act('wait:20' if r is None else 'down:6', 'wait:16')
    return False
def deploy():
    """put the first commander on the first flag, tell the game that is all of them, leave by Sortie without saving"""
    w = img()[35:48, 168:270].min(axis=2)
    if (w > 150).sum() > 15:                     # placed commanders are listed in dark grey
        if not menu(2): return False
        act('wait:20'); act('circle:8', 'wait:80'); act('circle:8', 'wait:90')
    if game() == 2: poke(COUNT[2], 1); r = menu(3); act('circle:8', 'wait:120'); return r
    poke(FREE, 1); r = menu(3); act('wait:120'); poke(FREE, 0); return r        # game I: the count also sizes the list, so the check is skipped
def title(g):
    r = duck('load', TITLE); assert r.returncode == 0, r.stdout
    act('wait:20')
    if str(g) == '2': act('down:4', 'wait:20')
    act('circle:6', 'wait:200')
    for k in range(80):
        if row() is not None: return
        if logo(): act('--fast', 'wait:23')           # the menu opens after a while; never press here, it would choose
        else: act('--fast', *(['circle:6'] if k % 8 == 7 else []), 'wait:20')     # skip the movie
    sys.exit('title menu not found')
def pick(n):
    for k in range(40):
        r = row()
        if r == n: act('circle:8', 'wait:120'); return
        act('up:6' if r is not None else 'wait:5', 'wait:12')
    sys.exit('title cursor lost')
def load(g):
    title(g); pick(1)
    for k in range(60):
        if loadscreen(): act('wait:120'); return
        act('--fast', 'wait:20')
    sys.exit('load screen not found')
def code(name):
    for b in CODE[name].split(): act(b + ':10', 'wait:24')
def new_game(g, slot):
    title(g); pick(0); print('new game')
    for k in range(400):     # circle only: cross leaves the prologue; the setup menu is caught before the next press
        act('--fast', 'circle:8', 'wait:60')
        if setup(): act('wait:60'); print('setup after', k); hot.main('snap', slot); return
    sys.exit('setup menu not found')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'setup': new_game(a[1], a[2])
    elif a[0] == 'load': load(a[1])
    elif a[0] == 'select':
        load(a[1]); act('--fast', 'wait:1400'); g = int(a[1])
        duck('debug', 'write', GATE[g], '00000000')      # the button code is accepted without entering it (test session only)
        act('down:10', 'wait:40'); act('circle:10', 'wait:60'); duck('debug', 'write', GATE[g], '0d004010'); hot.main('snap', a[2])      # put back, else no save can be loaded
    elif a[0] == 'jump': jump(a[1], int(a[2]))
    elif a[0] == 'clear': clear(int(a[1]))
