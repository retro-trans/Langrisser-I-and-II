"""Slices for the review of everything that is not dialogue: system text, names, items, menus, conditions, intros, endings, epilogues.
Every text once (same source and same translation = one row). Writes work/source/dump/review/o<g>_<group>.txt.  Usage: py -3.11 tools/review_other.py"""
import os, re
import trans
from l12 import *
OUT = os.path.join(ROOT, 'work', 'source', 'dump', 'review')
def main():
    for g in (1, 2):
        st = trans.Store(g); rows = {}; seen = set(); n = {}
        for r in load_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json')):
            _, b, k, i = r['id'].split('.')
            if k in '45' or not r['jp']: continue
            e = st.get(r['id'], r['jp']) or '(none)'; key = (k, r['jp'], e)
            if key in seen: continue
            seen.add(key); c = lambda t: re.sub(r'(<6>)?<7>', ' // ', t).replace('<8>', ' / ')
            rows.setdefault(k, []).append(f"{b}.{i} {c(e)}  ## {c(r['jp'])}")
        for k, v in sorted(rows.items()):
            open(f'{OUT}/o{g}_{k}.txt', 'w', encoding='utf-8').write('\n'.join(v) + '\n'); print(g, k, len(v), sum(map(len, v)))
if __name__ == '__main__': main()
