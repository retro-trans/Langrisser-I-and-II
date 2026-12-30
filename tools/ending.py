"""Watch one of the endings of game II. Usage: py -3.11 tools/ending.py <slot> <80-92> <out.png> [frames per shot] [shots]
<slot>: state (hot.py snap) in a battle of the last scenarios (route.py jump <slot> 77, then turns.py)."""
import sys
from play import *
import route, hot
def main(slot, n, out, step='230', shots='24'):
    hot.main('load', slot); duck('act', 'wait:20'); route.clear(int(n)); duck('act', 'cross:6', 'wait:60'); fr = []
    for k in range(int(shots)):
        duck('act', '--fast', *(['circle:6'] if k % 2 else []), 'wait:' + step); i = Image.open(D + r'\latest.png').convert('RGB')
        fr.append(i.resize((298, 224)) if i.width > 320 else i.copy())
    I = Image.new('RGB', (300 * 7, 226 * ((len(fr) + 6) // 7)))
    for k, i in enumerate(fr): I.paste(i, (300 * (k % 7), 226 * (k // 7)))
    I.save(out)
if __name__ == '__main__': main(*sys.argv[1:])
