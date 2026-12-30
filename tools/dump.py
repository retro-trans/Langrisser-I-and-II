"""Readable source lists: work/source/dump/L<g>.c<class>.txt, one line per unique text at its first occurrence.
Untranslated lines only with --todo. Usage: py -3.11 tools/dump.py [--todo]"""
import sys
import trans
from l12 import *
for g in (1, 2):
    seen = set(); out = {}; st = trans.Store(g)
    for r in load_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json')):
        c = trans.gclass(r['id']); k = (c, r['jp'])
        if k in seen or '--todo' in sys.argv and st.get(r['id'], r['jp']) is not None: continue
        seen.add(k); out.setdefault(c, []).append(f"{r['id'][3:]} {r['jp']}")
    for c in range(9): open(os.path.join(ROOT, 'work', 'source', 'dump', f'L{g}.c{c}.txt'), 'w', encoding='utf-8').write('\n'.join(out.get(c, [])) + '\n')
