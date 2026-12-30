"""Langrisser II scenario intros: split into unique headings, story pages and condition lines, then reassemble.
py -3.11 tools/intro_pages.py dump        -> work/source/dump/L2_pages.txt (local only)
py -3.11 tools/intro_pages.py build       <- work/translation/en/src/L2_pages.txt, writes L2_c7.txt for tr_add
Page file lines: H<n> title | S<n> story page | C<n> condition line."""
import sys, re, json
from l12 import *
SRC = os.path.join(ROOT, 'work', 'source', 'text', 'L2.json')
IDS = os.path.join(ROOT, 'work', 'source', 'dump', 'L2_pages.json')
EN = os.path.join(ROOT, 'work', 'translation', 'en', 'src')
def norm(s): return re.sub(r'^(<5>)+|(<5>)+$', '', s.strip())
def recs():
    seen = {}
    for r in load_json(SRC):
        if r['id'].split('.')[-2] == '7' and r['jp']: seen.setdefault(r['jp'], r['id'][3:])
    return [(i, t) for t, i in seen.items()]
def parse(t):
    """-> list of (kind, key or list)"""
    out = []
    for p in t.split('<6><7>'):
        if 'SCENARIO' in p or re.search(r'「[^」]*」$', p) and p.startswith('<5><8>'):
            num = re.search(r'SCENARIO－(.*?)<8>', p); out.append(('H', norm(p.split('<8>')[-1]), num and num.group(1)))
        elif '勝利条件' in p or '敗北条件' in p: out.append(('C', [norm(x) for x in p.split('<8>')], p))
        elif norm(p.replace('<8>', '')) == '': out.append(('E', p, None))
        else: out.append(('S', p, None))
    return out
def ids():
    d = {'H': [], 'S': [], 'C': []}; at = {}
    for i, t in recs():
        for k, v, x in parse(t):
            if k == 'E': continue
            for q in (v if k == 'C' else [v]):
                if q and q not in d[k]: d[k].append(q); at[k, q] = i
    return d, at
if sys.argv[1] == 'dump':
    d, at = ids(); json.dump(d, open(IDS, 'w', encoding='utf-8'), ensure_ascii=False)
    with open(IDS.replace('.json', '.txt'), 'w', encoding='utf-8') as f:
        for k in 'HCS':
            for n, q in enumerate(d[k]): f.write(f"{k}{n} [{at[k, q][:3]}] {q}\n")
    print({k: len(v) for k, v in d.items()}, len(recs()))
else:
    d = json.load(open(IDS, encoding='utf-8')); en = {}
    for l in open(os.path.join(EN, 'L2_pages.txt'), encoding='utf-8'):
        m = re.match(r'([HSC]\d+) (.*)', l.rstrip('\n'))
        if m: en[m[1]] = m[2]
    miss = set(); out = []
    def g(k, q):
        i = f'{k}{d[k].index(q)}'
        if i not in en: miss.add(i)
        return en.get(i, '')
    for i, t in recs():
        ps = []
        for k, v, x in parse(t):
            if k == 'E': ps.append(''.join('|' if y == '<8>' else y for y in re.findall(r'<\d+(?::\d+)?>', v)))
            elif k == 'H' and v.startswith('SCENARIO'): ps.append('<5>|<5><5>SCENARIO-<3>')
            elif k == 'H': ps.append((f'<5>|<5><5>SCENARIO-{x}|' if x is not None else '<5>|') + '<5><5><5>"' + g(k, v).strip('"') + '"')
            elif k == 'S': ps.append(g(k, v))
            else:
                ls = []
                for q in v:
                    if not q: ls.append('<5>'); continue
                    e = g(k, q)
                    ls += [('<5>• ' if q.startswith('・') else '<5><5>') + e.split('|')[0]] + ['<5><5>' + y for y in e.split('|')[1:]] if not q.startswith('×') else [e]
                ps.append('|'.join(ls))
        out.append(f"{i} {'||'.join(ps)}")
    open(os.path.join(EN, 'L2_c7.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    print(len(out), 'intros; missing', sorted(miss)[:40], len(miss))
