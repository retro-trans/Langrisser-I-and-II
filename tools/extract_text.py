"""Extract every scenario string of both games to work/source/text/L<g>.json (records: id, group, jp, fp)
and check that unchanged data rebuilds byte-exact. Usage: py -3.11 tools/extract_text.py"""
import collections, os, sys
from l12 import *

def run(g):
    d = disc(f'LANG{g}/SCEN.DAT'); bl = blocks(d); recs = []; odd = []; same = 0
    for i, b in enumerate(bl):
        p = parse_scen(b)
        if p is None: odd.append((i, 'not a scenario block', len(b))); continue
        sec, tail, tab = p; tx = parse_text(sec[2]) if len(sec) > 2 else None
        if build_scen(list(sec)) == b: same += 1
        else: odd.append((i, 'padding differs', len(b)))
        if tx is None: odd.append((i, 'no text table')); continue
        gr = tx[0]; dk = next((k for k in range(4, len(gr)) if tx[2][k]), None); dic = [charmap.decode(x) for _, x in gr[dk]] if dk is not None else []   # empty groups alias the next one
        for k, G in enumerate(gr):
            raw = b''.join(x + b'\0' for _, x in G); src = tx[2][k]
            if raw != src[:len(raw)] or src[len(raw):].strip(b'\0'): odd.append((i, k, 'group does not rebuild'))
            for j, (_, x) in enumerate(G):
                t = expand(charmap.decode(x), dic) if k != dk else charmap.decode(x)
                recs.append({'id': f'L{g}.{i:03d}.{k}.{j:03d}', 'jp': t, 'fp': fp(t)})
    assert join_blocks(bl) == d[:len(join_blocks(bl))] and not d[len(join_blocks(bl)):].strip(b'\0')
    save_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json'), recs)
    print(f'L{g}: blocks {len(bl)}, byte-exact rebuild {same}, records {len(recs)}'); [print('   ', o) for o in odd]
if __name__ == '__main__':
    for g in (1, 2): run(g)
