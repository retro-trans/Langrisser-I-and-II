"""Cut the movies out of a track 1 image as raw 2352-byte sectors and convert them for listening and looking.
py -3.11 tools/movie_extract.py [name ...]      -> work/source/movie/<name>.bin .wav (16 kHz mono) .mp4   (local only)"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from l12 import *
OUT = os.path.join(ROOT, 'work', 'source', 'movie')
def movies(): return {m['path'].split('/')[1][:-4]: m for m in load_json(os.path.join(DISC, 'manifest.json')) if m['path'].startswith('MOVIE/')}
def cut(img, m):
    with open(img, 'rb') as f: f.seek(m['lba'] * 2352); return f.read(m['size'] // 2048 * 2352)
def one(a):
    n, m = a; b = os.path.join(OUT, n); open(b + '.bin', 'wb').write(cut(os.path.join(ROOT, 'Langrisser I & II (Japan) (Track 1).bin'), m)); r = []
    ff = ['ffmpeg', '-v', 'error', '-y', '-f', 'psxstr', '-i', b + '.bin']
    if n != 'MASAYA': r.append(subprocess.run(ff + ['-vn', '-ac', '1', '-ar', '16000', b + '.wav'], capture_output=True, text=True).stderr[-200:])
    r.append(subprocess.run(ff + ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-threads', '2', b + '.mp4'], capture_output=True, text=True).stderr[-200:]); return n, r
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); mv = movies()
    with ThreadPoolExecutor(5) as ex:
        for n, r in ex.map(one, [(n, m) for n, m in mv.items() if not sys.argv[1:] or n in sys.argv[1:]]): print(n, r)
