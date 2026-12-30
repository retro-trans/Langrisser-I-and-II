"""Make the working translation stores (L1.json, L2.json, with the Japanese beside the English) from the copies in git and your own disc.

    py -3.11 tools/restore.py            after tools/iso_extract.py and tools/extract_text.py
    py -3.11 tools/restore.py --force    also replace stores that exist

The stores stay on your computer: .gitignore leaves them out. tools/strip_jp.py goes the other way before a commit."""
import os, sys
from l12 import *
from trans import P, gclass
def main(force):
    for g in (1, 2):
        if os.path.exists(P(g)) and not force: print(f'L{g}.json exists; use --force to replace it'); continue
        en = load_json(P(g).replace('.json', '.en.json')); jp = {}
        for r in load_json(os.path.join(ROOT, 'work', 'source', 'text', f'L{g}.json')): jp.setdefault(f"{gclass(r['id'])}:{fp(r['jp'])}", r['jp']); jp[r['id']] = r['jp']
        lost = [v['at'] for k, v in en['text'].items() if k not in jp]
        t = {k: {'src': v['at'], 'jp': jp.get(k, ''), 'en': v['en']} for k, v in en['text'].items()}
        save_json(P(g), {'text': t, 'id': {k: {'jp': jp.get(k, ''), **v} for k, v in en['id'].items()}})
        print(f'L{g}.json: {len(t)} texts, {len(lost)} without a source on this disc', lost[:5])
if __name__ == '__main__': main('--force' in sys.argv)
