"""Does the translation store agree with the source files? Lists stored lines that no source line produces, and source
lines whose translation is not the stored one. Usage: py -3.11 tools/tr_check.py"""
import glob, sys
from trans import *
from tr_add import tab
bad = 0
for g in (1, 2):
    jp = {r['id']: r['jp'] for r in load_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json'))}; t = load(g)['text']; src = {}
    for f in glob.glob(os.path.join(ROOT, 'work', 'translation', 'en', 'src', f'L{g}_*.txt')):
        for l in open(f, encoding='utf-8'):
            i, _, en = l.rstrip('\n').partition(' '); rid = f'L{g}.{i}'
            if rid not in jp: continue
            en = tab(en).replace('||', '<6><7>').replace('|', '<8>'); src.setdefault(f'{gclass(rid)}:{fp(jp[rid])}', []).append((os.path.basename(f), i, en))
    for k, v in t.items():
        if k not in src: print(f'L{g} {v["src"]} has no source line: {v["en"][:60]}'); bad += 1
        else:
            for f, i, en in src[k]:
                if en != v['en']: print(f'L{g} {i} {f}: source {en[:50]!r} / stored {v["en"][:50]!r}'); bad += 1
print(bad, 'differences')
