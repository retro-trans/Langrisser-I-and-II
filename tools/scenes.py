"""Write each scenario's dialogue in script order with its speakers: work/source/dump/scene/L<g>_<block>.txt
Lines: <index> [speaker] text; '-' = end of an event, '=' marks text translated under an earlier id (shown only with --all).
Usage: py -3.11 tools/scenes.py [--all] [--en]   (--en adds the current translation for review)"""
import sys, trans, events
from l12 import *
def main(all_, en):
    os.makedirs(os.path.join(ROOT, 'work', 'source', 'dump', 'scene'), exist_ok=True)
    for g in (1, 2):
        seen = set(); st = trans.Store(g); jp = {r['id']: r['jp'] for r in load_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json'))}
        for i, b in enumerate(blocks(disc(f'LANG{g}/SCEN.DAT'))):
            if parse_scen(b) is None: continue
            dg = [k for k in range(5, 8) if trans.gclass(f'L{g}.{i:03d}.{k}.000') == 5]; out = []; used = set()
            def put(k, v, who):
                rid = f'L{g}.{i:03d}.{k}.{v:03d}'
                if rid not in jp or not jp[rid]: return
                new = jp[rid] not in seen; seen.add(jp[rid])
                if new or all_: out.append(f"{'' if k == 5 else str(k)+'.'}{v:03d} [{who}] {jp[rid]}" + (f'  ==> {st.get(rid, jp[rid])}' if en else ''))
            if i < (20 if g == 1 else 98):
                name = lambda u, f: jp.get(f'L{g}.{i:03d}.1.{u:03d}', '') if 1 <= u < 32 or 32 <= u < 34 else f'u{u:02x}/f{f}'
                for p, op, u, f, pos, ts in events.script(b)[2][1]:
                    if op == 0xff:
                        if out and out[-1] != '-': out.append('-')
                    for n, v in enumerate(ts):
                        if v - 1 in used: continue
                        used.add(v - 1); put(5, v - 1, name(u, f) if n == 0 else 'CHOICE')
            for k in dg:
                for v in range(400):
                    if k != 5 or v not in used: put(k, v, '?')
            open(os.path.join(ROOT, 'work', 'source', 'dump', 'scene', f'L{g}_{i:03d}.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
main('--all' in sys.argv, '--en' in sys.argv)
