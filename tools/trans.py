"""Translation store: work/translation/en/L1.json and L2.json.
{"text": {"<class>:<fp>": {"jp":..., "en":..., "st": "draft|reviewed"}}, "id": {"<record id>": {"en":...}}}
class = text group (0..8) as the game uses it; identical source text in one class is translated once, and an
"id" entry overrides it for one occurrence. L2 falls back to L1 for identical strings of the same class."""
import os, re
from l12 import *
P = lambda g: os.path.join(ROOT, 'work', 'translation', 'en', f'L{g}.json')

def load(g): return load_json(P(g)) if os.path.exists(P(g)) else {'text': {}, 'id': {}}

def gclass(rid):
    """Meaning of the group a record sits in (the special L2 blocks 98-106 shift their group numbers)."""
    g, b, k, _ = rid.split('.'); b = int(b); k = int(k)
    if g == 'L1' and b == 20 or g == 'L2' and b in (98, 100): return {6: 5}.get(k, k)
    if g == 'L2' and 101 <= b <= 105: return {3: 1, 6: 5 if b in (102, 104) else 4}.get(k, k)
    if g == 'L2' and b == 106: return {5: 4, 6: 5}.get(k, k)
    return k

class Store:
    def __init__(s, g):
        s.g = g; s.t = [load(g)] + ([load(1)] if g == 2 else [])
    def get(s, rid, jp):
        e = s.t[0]['id'].get(rid)
        if e: return e['en']
        k = f'{gclass(rid)}:{fp(jp)}'
        for t in s.t:
            if k in t['text'] and t['text'][k].get('en') is not None: return t['text'][k]['en']
