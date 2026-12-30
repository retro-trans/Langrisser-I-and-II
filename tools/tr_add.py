"""Merge translations written as lines "<block>.<group>.<index> English" into the store.
Usage: py -3.11 tools/tr_add.py <1|2> file.txt [--id]   (--id stores per-occurrence overrides)
The line's id only locates the source text; every identical text of the same class shares the translation."""
import sys
from trans import *
import enc
def tab(en):
    """{px} pads the line to that column with 12-px blanks (<5>) and spaces."""
    while (m := re.search(r'\{(\d+)\}', en)):
        a = en[:m.start()]; d = int(m[1]) - (enc.width(a, []) if a else 0); n = max(d, 0) // 12; sp = enc.width('a a', []) - enc.width('aa', [])
        en = a + '<5>' * n + ' ' * ((max(d, 0) - 12 * n + sp // 2) // sp) + en[m.end():]
    return en
def main(g, path, byid=False):
    jp = {r['id']: r['jp'] for r in load_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json'))}
    t = load(g); n = ch = 0; bad = []
    for ln, l in enumerate(open(path, encoding='utf-8'), 1):
        l = l.rstrip('\n')
        if not l.strip() or l[0] == '#': continue
        i, _, en = l.partition(' '); rid = f'L{g}.{i}'
        if rid not in jp: bad.append(f'line {ln}: unknown id {i}'); continue
        en = tab(en).replace('||', '<6><7>').replace('|', '<8>')
        a, b = (sorted(re.findall(r'<[239](?::\d+)?>', x)) for x in (jp[rid], en))
        if a != b: bad.append(f'{i}: tokens {a} -> {b}')
        if byid: t['id'][rid] = {'jp': jp[rid], 'en': en}
        else:
            k = f'{gclass(rid)}:{fp(jp[rid])}'; o = t['text'].get(k, {}).get('en'); ch += o is not None and o != en
            t['text'][k] = {'src': i, 'jp': jp[rid], 'en': en}
        n += 1
    save_json(P(g), t); print(f'L{g}: {n} lines, {ch} changed, store has {len(t["text"])}'); [print('  ?', b) for b in bad]
if __name__ == '__main__': main(int(sys.argv[1]), sys.argv[2], '--id' in sys.argv)
