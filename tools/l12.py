"""Container and text helpers for Langrisser I&II (SLPS-00897)."""
import hashlib, json, os, re, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import charmap, lz
DISC = os.path.join(ROOT, 'work', 'source', 'disc')
SECTOR = 0x800
for _d in ('output', 'source/dump', 'source/text', 'source/cache', 'source/scan'): os.makedirs(os.path.join(ROOT, 'work', _d), exist_ok=True)      # a fresh clone has none of them

def disc(path): return open(os.path.join(DISC, path), 'rb').read()

def blocks(d):
    """Top-level container: 0x800-byte table of sector-aligned offsets (last one = end)."""
    h = [x for x in struct.unpack('<512I', d[:SECTOR]) if x]
    return [d[a:b] for a, b in zip(h, h[1:])]

def join_blocks(bl):
    out = bytearray(SECTOR); off = SECTOR; tab = [off]
    for b in bl:
        assert len(b) % SECTOR == 0
        out += b; off += len(b); tab.append(off)
    struct.pack_into('<%dI' % len(tab), out, 0, *tab)
    return bytes(out)

def parse_table(b):
    """Leading u32 offset table; the first offset gives the table size."""
    if len(b) < 4: return None
    n = struct.unpack_from('<I', b)[0]
    if n % 4 or not 4 <= n <= len(b) or n > 4096: return None
    t = struct.unpack_from('<%dI' % (n // 4), b)
    return list(t) if list(t) == sorted(t) and t[-1] <= len(b) else None

def parse_scen(b):
    """Scenario block -> (sections, tail). Section 2 is text; the last table entry is the end of data."""
    t = parse_table(b)
    if t is None: return None
    return [b[a:c] for a, c in zip(t, t[1:])], b[t[-1]:], t

def build_scen(sections, limit=None):
    n = len(sections) + 1; off = n * 4; tab = []; body = b''
    for s in sections:
        s += b'\0' * (-len(s) % 4); tab.append(off); body += s; off += len(s)
    tab.append(off); d = struct.pack('<%dI' % n, *tab) + body
    d += b'\0' * (-len(d) % SECTOR)
    if limit and len(d) > limit: raise ValueError('scenario block %#x > %#x' % (len(d), limit))
    return d

def parse_text(s):
    """Text section -> list of groups, each a list of raw strings (no terminator); plus padding per group."""
    t = parse_table(s)
    if t is None: return None
    t = t + [len(s)]; return [charmap.split(s[a:c]) for a, c in zip(t, t[1:])], t[:-1], [s[a:c] for a, c in zip(t, t[1:])]

def build_text(groups):
    n = len(groups) * 4; off = n; tab = []; body = b''
    for g in groups:
        b = b''.join(x + b'\0' for x in g); b += b'\0' * (-len(b) % 4); tab.append(off); body += b; off += len(b)
    return struct.pack('<%dI' % len(tab), *tab) + body

def fp(text): return hashlib.sha1(text.encode('utf-8')).hexdigest()[:10]

def expand(t, dic):
    """Replace dictionary references so a record reads as plain text."""
    return re.sub(r'<4:(\d+)>', lambda m: dic[int(m[1]) - 1] if int(m[1]) <= len(dic) else m[0], t)

def load_json(p): return json.load(open(p, encoding='utf-8'))
def save_json(p, v):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f: json.dump(v, f, ensure_ascii=False, indent=1)
