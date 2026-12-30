"""Slices for the review passes (BASE_RULES.md): every text once, in script order, speaker, translation and source side by side.
Writes work/source/dump/review/<g>_<nn>.txt (about 60 KB each, kept out of git). Line: <block>.<group>.<index> speaker> English  ## source
' / ' = new line in the source, ' // ' = button wait. Names are filled in.  Usage: py -3.11 tools/review.py [--en]  (--en: English only)"""
import os, re, sys, glob
import trans
from l12 import *
SRC = os.path.join(ROOT, 'work', 'source', 'dump', 'scene'); OUT = os.path.join(ROOT, 'work', 'source', 'dump', 'review')
def main(en):
    os.makedirs(OUT, exist_ok=True); [os.remove(f) for f in glob.glob(OUT + '/*.txt')]
    for g in (1, 2):
        st = trans.Store(g); jp = {r['id']: r['jp'] for r in load_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json'))}; part = []; size = 0; n = 1; rows = 0
        def flush():
            nonlocal part, size, n
            open(f'{OUT}/{g}_{n:02d}.txt', 'w', encoding='utf-8').write('\n'.join(part) + '\n'); part = []; size = 0; n += 1
        for f in sorted(glob.glob(f'{SRC}/L{g}_*.txt')):
            b = f[-7:-4]; who = lambda t, e: re.sub(r'<9:(\d+)>', lambda m: (st.get(f'L{g}.{b}.1.{int(m[1])+1:03d}', x) if e else x) if (x := jp.get(f'L{g}.{b}.1.{int(m[1])+1:03d}', '')) else m[0], t)
            clean = lambda t: re.sub(r'(<6>)?<7>', ' // ', t).replace('<8>', ' / ')
            part.append(f'=== {b}')
            for l in open(f, encoding='utf-8').read().split('\n'):
                m = re.match(r'(?:(\d)\.)?(\d{3}) \[(.*?)\] (.*?)  ==> (.*)$', l)
                if not m: continue
                sp = m[3]; e = st.get(f'L{g}.{b}.1.{next((i for i in range(120) if jp.get(f"L{g}.{b}.1.{i:03d}") == sp), 999):03d}', sp) if sp else sp
                t = f"{m[1] or 5}.{m[2]} {e or sp}> {clean(who(m[5], True))}" + ('' if en else f"  ## {clean(who(m[4], False)).replace(' / ', '')}")
                part.append(t); size += len(t.encode()); rows += 1
            if size > 45000: flush()
        if part: flush()
        print(g, rows, 'rows', n - 1, 'slices')
main('--en' in sys.argv)
