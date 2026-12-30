"""Record inspector: from a line seen on screen (or a record id) to its source.
  py -3.11 tools/find.py "drove back the Rayguard"      English text; page breaks and line breaks are ignored
  py -3.11 tools/find.py L2.045.5.012                   by id (a prefix such as L2.045.6 works too)
  --around <n>   also show n records before and after        --jp   write the Japanese source to work/source/dump/find.txt
For every hit: id, text kind, the lines as the game shows them, their pixel widths against the limit, what does not fit."""
import re, sys
from l12 import *
import build, enc, trans, wrap
def plain(t): return re.sub(r'\s+', ' ', re.sub(r'<[678]>', ' ', t)).strip().lower()
def show(B, rid):
    e = B.text(rid); f = build.flow(rid, trans.gclass(rid)); print(rid, f'width {f[0]} px, rows {f[1]} then {f[2]}' if f else 'single text')
    for pg in re.split('<7>', e):
        for ln in pg.replace('<6>', '').split('<8>'): print(f'    {enc.width(ln, B.names):4} px  {ln}')
        print('    --')
    for x in (wrap.check(e, *f, B.names) if f else []): print('    !!', x)
if __name__ == '__main__':
    a = sys.argv[1:]; n = 0; jp = '--jp' in a
    if jp: a.remove('--jp')
    if '--around' in a: i = a.index('--around'); n = int(a[i + 1]); del a[i:i + 2]
    q = a[0]; out = []; c = 0
    for g in (1, 2):
        if re.match(r'L\d', q) and q[1] != str(g): continue
        B = build.Build(g); ids = list(B.jp)
        hit = [i for i, r in enumerate(ids) if (r.startswith(q) if re.match(r'L\d', q) else plain(q) in plain(B.st.get(r, B.jp[r]) or ''))]
        if not n and len(hit) > 12: print(f'L{g}: {len(hit)} hits, the first 12:'); hit = hit[:12]
        for k in sorted({j for i in hit for j in range(max(0, i - n), min(len(ids), i + n + 1))}): show(B, ids[k]); out.append(ids[k] + ' ' + B.jp[ids[k]]); c += 1
    if jp: open(os.path.join(ROOT, 'work', 'source', 'dump', 'find.txt'), 'w', encoding='utf-8').write('\n'.join(out))
    print(c, 'records')
