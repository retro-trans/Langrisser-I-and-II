"""Every Japanese text left in the built image, file by file, compared with the original.
Usage: py -3.11 tools/coverage.py [track1.bin]     report on screen (counts only); the found text goes to work/source/dump/coverage.txt
Checks
  scenario text  all strings of both SCEN.DAT files: any record that still draws a Japanese glyph, any record with no English
  programs       SLPS/LANG1/LANG2/MOVIE: Shift-JIS and half-width runs, split into changed / same as the original
  other files    listed as changed / unchanged, so nothing is skipped silently; pictures are covered by docs/coverage.md
Runs that may stay are listed in SKIP with the reason; everything else is printed as OPEN."""
import re, sys
from l12 import *
import collections
import build, enc, exe_text, vwf
SJIS = re.compile(rb'(?:\x81[\x40-\x5b\x5d-\x7e\x80-\xac]|\x82[\x4f-\x58\x60-\x79\x81-\x9a\x9f-\xf1]|\x83[\x40-\x7e\x80-\x96]|[\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){3,}')
def files(path):
    man = load_json(os.path.join(DISC, 'manifest.json')); out = {}
    with open(path, 'rb') as f:
        for m in man:
            if not m.get('extracted', True): continue
            sec, off = m['dirent']; f.seek(sec * 2352 + 24 + off + 2); lba = struct.unpack('<I', f.read(4))[0]; f.seek(sec * 2352 + 24 + off + 10); n = struct.unpack('<I', f.read(4))[0]
            f.seek(lba * 2352); raw = f.read((n + 2047) // 2048 * 2352); out[m['path']] = b''.join(raw[i + 24:i + 2072] for i in range(0, len(raw), 2352))[:n]
    return out
LATIN = {v: k for k, v in exe_text.CODE.items()}
KANA = re.compile(rb'[\xa6-\xdf]{4,}')
SKIP = {'ラングリッサー１中断データ': 'old memory-card title, replaced by the Suspend title; no code points to it', 'ラングリッサー１': 'as above', 'ラングリッサー２中断データ': 'as above', 'ラングリッサー２': 'as above'}
def runs(d):
    """Japanese strings of a program: full-width runs and null-separated half-width runs that are not status-tile Latin"""
    r = []
    for m in SJIS.finditer(d):
        try: t = m.group().decode('cp932')
        except UnicodeDecodeError: continue
        if any('\u3040' <= c <= '\u30ff' for c in t): r.append((m.start(), t))
    for m in KANA.finditer(d):
        a, b = m.span(); t = m.group().decode('cp932'); a0 = d.rfind(b'\0', 0, a) + 1; e = d.find(b'\0', b); x = d[a0:e]
        if len(x) > 24 or any(c < 0x20 for c in x) or 0x1000 < a < 0x60000 or len(set(t)) < 3: continue      # machine code, tables
        if x[:1] and all(c in LATIN for c in x) and ''.join(LATIN[c] for c in x) in NAMES: continue
        r.append((a, t))
    return r
NAMES = set(load_json(os.path.join(ROOT, 'work', 'glossary', 'short_names.json'))['names'].values()) | {'Opening', 'Ending'}
SL = {v + 10: k for k, v in enc.SLOT.items()}
def decode(b, i):
    """one string of the rebuilt text -> (text or None when a byte has no English glyph, next offset)"""
    o = ''; ok = True
    while b[i]:
        c = b[i]
        if c in (1, 4, 9): o += f'<{c}:{b[i + 1]}>'; i += 2; continue
        if c < 10: o += f'<{c}>'
        elif c in SL: o += SL[c]
        else: ok = False
        i += 1
    return (o if ok else None), i + 1
def scenario(new, g):
    """read every record back out of the image and compare it with what the build meant to write"""
    scen = blocks(new[f'LANG{g}/SCEN.DAT']); src = blocks(disc(f'LANG{g}/SCEN.DAT')); font = new[f'LANG{g}/FONT.DAT']; B = build.Build(g); n = collections.Counter(); bad = []
    for i, b in enumerate(src):
        p = parse_scen(b)
        if p is None: n['not a scenario block'] += 1; continue
        gr, _, raw = parse_text(p[0][2]); q = parse_scen(scen[i]); so = q[2][2]; sec = scen[i][so:]; tab = struct.unpack_from('<%di' % len(gr), sec)
        for k, G in enumerate(gr):
            if not raw[k]: continue
            if raw[k] == com(g): n['dictionary (unused in English)'] += len(G); continue
            if not 0 <= tab[k] < len(sec): buf, at = font, tab[k] + build.BUF[g] + so - vwf.GAMES[g]['font']
            else: buf, at = sec, tab[k]
            for j in range(len(G)):
                rid = f'L{g}.{i:03d}.{k}.{j:03d}'; t, at = decode(buf, at); want = B.text(rid)
                if g == 2 and k == 7 and i in B.endings and j not in B.endings[i]: n['ending page no ending shows'] += 1; want = ''
                if t is None: n['OPEN'] += 1; bad.append((rid, 'glyph without English letter'))
                elif decode(enc.encode(want) + b'\0', 0)[0] != t: n['OPEN'] += 1; bad.append((rid, 'differs from the build'))
                elif want.startswith('#'): n['OPEN'] += 1; bad.append((rid, 'no translation'))
                else: n['own' if buf is sec else 'shared'] += 1
    return n, bad
_c = {}
def com(g):
    if g not in _c: _c[g] = parse_text(parse_scen(blocks(disc(f'LANG{g}/SCEN.DAT'))[0])[0][2])[2][4]
    return _c[g]
if __name__ == '__main__':
    o = os.path.join(ROOT, 'work', 'output'); path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(o, f'Langrisser I & II (English v{build.VERSION}) (Track 1).bin')
    new = files(path); rep = open(os.path.join(ROOT, 'work', 'source', 'dump', 'coverage.txt'), 'w', encoding='utf-8'); left = 0
    print('files unchanged:', ', '.join(p for p, d in sorted(new.items()) if d == disc(p))); print('files changed:  ', ', '.join(p for p, d in sorted(new.items()) if d != disc(p)))
    for p in ('SLPS_008.97', 'MOVIE.EXE', 'LANG1.EXE', 'LANG2.EXE'):
        r = runs(new[p]); op = [x for x in r if x[1] not in SKIP]; left += len(op); print(f'{p:12} Japanese strings: original {len(runs(disc(p)))}, now {len(r)}, of them documented {len(r) - len(op)}, OPEN {len(op)}')
        for a, t in r: rep.write(f'{p} {a + 0x8000f800:x} {t} {SKIP.get(t, "OPEN")}\n')
    for g in (1, 2):
        n, bad = scenario(new, g); left += len(bad); print(f'LANG{g}/SCEN.DAT', dict(n))
        for x in bad: rep.write(' '.join(x) + '\n')
    print('OPEN in total:', left); sys.exit(bool(left))
