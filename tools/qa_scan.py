"""Mechanical review of the script: rows whose English does not look like a translation of its own Japanese.
Usage: py -3.11 tools/qa_scan.py [1|2]   -> work/source/dump/qa.txt (local file, holds source text)"""
import collections, sys
from trans import *
Q, X, D = '??', '!!', '‥…'
def feats(jp, en):
    f = []; tail = lambda s: re.sub(r'<[^>]*>|[」』"\'\s]', '', s)
    a, b = tail(jp), tail(en); r = len(re.sub(r'<[^>]*>', '', en)) / max(1, len(re.sub(r'<[^>]*>', '', jp)))
    q = lambda s: sum(s.count(c) for c in Q); x = lambda s: sum(s.count(c) for c in X)
    if q(jp) and not q(en): f.append('question lost')
    if q(en) and not q(jp) and not re.search('か[。‥!<」]|か$|の[。‥<]|の$|かな|かしら|だと|だって|って|何|なぜ|どう|誰|だれ|どこ|ですって|は‥|んだ', jp): f.append('question added')
    if x(jp) > 1 and not x(en): f.append('shout lost')
    if x(en) and not x(jp): f.append('shout added')
    if len(a) > 6 and (r > 4.6 or r < 1.1): f.append(f'length {r:.1f}')
    n = lambda s: sorted(re.findall(r'\d+', re.sub(r'<[^>]*>', '', s).translate(str.maketrans('0123456789', '0123456789'))))
    if n(jp) and n(jp) != n(en): f.append('numbers')
    if re.search(r'[ぁ-んァ-ヶ一-龥]', en): f.append('Japanese left')
    if re.search(r'\b(\w+) \1\b', en, re.I) and not re.search(r'\b(\w+), \1', en): f.append('doubled word')
    if re.search(r' ,| \.(?!\.)|\(\s|,,|[a-z]\.[A-Z]|  ', re.sub(r'<[^>]*>', '', re.sub(r'(<[678]>)+', '\n', en))): f.append('spacing')
    if a[-1:] in D and '...' not in en and '`' not in en and '—' not in en: f.append('trailing dots')
    return f
if __name__ == '__main__':
    out = open(os.path.join(ROOT, 'work', 'source', 'dump', 'qa.txt'), 'w', encoding='utf-8'); c = collections.Counter()
    for g in ([int(sys.argv[1])] if len(sys.argv) > 1 else (1, 2)):
        for k, v in sorted(load(g)['text'].items(), key=lambda t: t[1]['src']):
            if k[0] in '0123': continue
            f = feats(v['jp'], v['en'])
            if f: c.update(x.split()[0] for x in f); out.write(f"L{g}.{v['src']} [{', '.join(f)}]\n  {v['jp']}\n  {v['en']}\n")
    print(c)
