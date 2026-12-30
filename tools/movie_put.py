"""Put the subtitled movies on the disc image and check them.
  put(image)                                build.py calls it: every movie with subtitles is written over the original sectors (same place, same size)
  py -3.11 tools/movie_put.py [image]       reads the movies back from the image and compares them with the original disc:
      sound sectors, frame order, sector headers and frames without text unchanged; every frame decodes and needs no more decoder data
      than the largest frame of the original movie; checksums right; the letters are there"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
from l12 import *
import movie_extract, movie_subs as M
JP = os.path.join(ROOT, 'Langrisser I & II (Japan) (Track 1).bin'); RAW = 2352
def put(img):
    mv = movie_extract.movies(); done = []
    with open(img, 'r+b') as f:
        for n, m in mv.items():
            s = M.subs().get(n); d = movie_extract.cut(JP, m)
            if s:
                e, st = f'{M.OUT}/{n}.bin', f'{M.OUT}/{n}.txt'
                if not os.path.exists(st) or open(st, encoding='utf-8').read() != M.stamp(s): raise SystemExit(f'{n}: run tools/movie_subs.py {n} first')
                x = open(e, 'rb').read(); assert len(x) == len(d), n; d = x; done.append(n)
            f.seek(m['lba'] * RAW); f.write(d)
    return done
def check(a):
    import numpy as np
    n, img = a; m = movie_extract.movies()[n]; o, e = movie_extract.cut(JP, m), movie_extract.cut(img, m); s = M.subs().get(n, []); bad = []
    if o == e: return n, bad if not s else ['has no subtitles'], 'unchanged'
    fr, au = M.index(o); f2, a2 = M.index(e)
    if fr != f2 or au != a2: bad.append('frame order')
    vid = {x for _, q in fr for x in q}; out = [i for i in range(0, len(o), RAW) if i not in vid]
    if any(o[i:i+RAW] != e[i:i+RAW] for i in out): bad.append('a sector outside the pictures changed')
    if any(o[i:i+36] != e[i:i+36] or o[i+40:i+44] != e[i+40:i+44] for i in vid): bad.append('a sector header changed')
    ch = [i for i in vid if o[i:i+RAW] != e[i:i+RAW]]; b = b''.join(e[i:i+RAW] for i in ch)
    if bytes(lz.fix_sectors(bytearray(b))) != b: bad.append('checksum')
    mx = max(M.load(o, q)[2] for _, q in fr); used = set(); worst = 99; diff = []
    for i, q in fr:
        w = M.when(i, q, au); t = next((t for u, v, t in s if u <= w < v), None); c, k, z, _ = M.load(e, q)
        if t is None:
            if any(o[x:x+RAW] != e[x:x+RAW] for x in q): bad.append(f'frame {i} without text changed')
            continue
        used.add(t)
        if z > mx: bad.append(f'frame {i} too much data')
        c0, k0, _, _ = M.load(o, q); y = M.planes(c, k)[0]; y0 = M.planes(c0, k0)[0]; al, ol = M.mask(t); full = al > .95; ring = (ol > .95) & (al < .02); worst = min(worst, y[full].mean() - y[ring].mean()); diff.append(np.abs(y - y0)[ol < .004].mean())
    if used != {t for _, _, t in s}: bad.append('text never shown: ' + str({t for _, _, t in s} - used))
    return n, bad, f'{len(s)} texts, {len(diff)} frames; letters at least {worst:.0f} levels brighter than their outline; picture outside differs by {np.mean(diff):.2f} (worst frame {max(diff):.2f}) of 255'
if __name__ == '__main__':
    import build
    img = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work', 'output', f'Langrisser I & II (English v{build.VERSION}) (Track 1).bin'); err = 0
    with ProcessPoolExecutor(6) as ex:
        for n, bad, info in ex.map(check, [(n, img) for n in movie_extract.movies()]): err += len(bad); print(n, info, 'ok' if not bad else bad[:5], flush=True)
    print('problems:', err); sys.exit(bool(err))
