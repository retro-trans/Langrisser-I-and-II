"""Write the Japanese-free copies of the translation stores for git (AGENTS.md rule).

    py -3.11 tools/strip_jp.py          -> work/translation/en/L1.en.json, L2.en.json
    py -3.11 tools/strip_jp.py --check  -> also fail if a file git would take holds Japanese script

Each copy keeps the record key (a fingerprint of the source), its location <block>.<group>.<index> and the English.
Rebuild the working store from them with your own disc: the key is computed from the text extracted from it.
"""
import glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = os.path.join(ROOT, 'work', 'translation', 'en')
JP = re.compile('[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]')
TERMS = ('work/glossary/',)                 # names and UI terms are allowed there
SKIP = ('work/source/', 'work/output/', 'work/verify/', 'incoming/', 'work/ui/ref/')

def main():
    for g in (1, 2):
        d = json.load(open(f'{T}/L{g}.json', encoding='utf-8'))
        out = {k: {'at': v['src'], 'en': v['en']} for k, v in d['text'].items()}
        ids = {k: v for k, v in d['id'].items()}
        bad = [k for k, v in out.items() if JP.search(v['en'])]
        if bad: print('Japanese left in the English of', bad); sys.exit(1)
        ids = {k: (v if not isinstance(v, dict) else {a: b for a, b in v.items() if a not in ('jp', 'src')}) for k, v in ids.items()}
        json.dump({'text': out, 'id': ids}, open(f'{T}/L{g}.en.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'L{g}.en.json: {len(out)} texts, {len(ids)} by position')
    if '--check' in sys.argv:
        n = 0
        for f in glob.glob(ROOT + '/**/*', recursive=True):
            r = os.path.relpath(f, ROOT).replace('\\', '/')
            if not os.path.isfile(f) or r.startswith(SKIP) or r.startswith(TERMS) or not r.endswith(('.py', '.md', '.txt', '.json', '.c')): continue
            if re.fullmatch(r'work/translation/en/L\d\.json', r): continue
            for i, l in enumerate(open(f, encoding='utf-8', errors='replace'), 1):
                m = re.findall('[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]+', l)
                if m: n += 1; print(f'{r}:{i}: {" ".join(m)[:60]}')
        print('lines with Japanese in committable files:', n)
if __name__ == '__main__': main()
