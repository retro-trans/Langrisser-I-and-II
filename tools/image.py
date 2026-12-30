"""Write rebuilt files into a copy of the track-1 image. Files of each game directory are laid out again
inside that directory's original sector range, so everything else on the disc keeps its position."""
import os, shutil, struct
from l12 import *
SRC = os.path.join(ROOT, 'Langrisser I & II (Japan) (Track 1).bin')
RANGES = {'LANG1/': (531, 2817), 'LANG2/': (13138, 25130)}   # [first, end) of the relocatable files
RAW = 2352
bcd = lambda n: n // 10 << 4 | n % 10

def raw_sectors(lba, data):
    n = (len(data) + 2047) // 2048; data = data + b'\0' * (n * 2048 - len(data)); out = bytearray()
    for i in range(n):
        m = lba + i + 150; sub = bytes((0, 0, 0x89 if i == n - 1 else 8, 0))
        out += b'\0' + b'\xff' * 10 + b'\0' + bytes((bcd(m // 4500), bcd(m // 75 % 60), bcd(m % 75), 2)) + sub * 2 + data[i*2048:i*2048+2048] + b'\0' * 280
    return lz.fix_sectors(out)

def write_image(files, dst):
    """files: {path: bytes} replacements. Returns the layout."""
    man = {m['path']: m for m in load_json(os.path.join(DISC, 'manifest.json'))}; plan = []; log = []
    for pre, (a, end) in RANGES.items():
        cur = a
        for m in sorted((m for p, m in man.items() if p.startswith(pre) and a <= m['lba'] < end), key=lambda m: m['lba']):
            d = files.get(m['path']) or disc(m['path']); plan.append((m, cur, d)); cur += (len(d) + 2047) // 2048
        if cur > end: raise ValueError(f'{pre} needs {cur - end} more sectors')
        plan.append((None, cur, b'\0' * 2048 * (end - cur))); log.append((pre, end - cur))
    for p, d in files.items():
        if any(p.startswith(r) and RANGES[r][0] <= man[p]['lba'] < RANGES[r][1] for r in RANGES): continue
        if len(d) != man[p]['size']: raise ValueError(p + ' must keep its size')
        plan.append((man[p], man[p]['lba'], d))
    if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(SRC): shutil.copyfile(SRC, dst)
    dirs = {}
    with open(SRC, 'rb') as s, open(dst, 'r+b') as f:
        for m, lba, d in plan:
            if not d: continue
            f.seek(lba * RAW); f.write(raw_sectors(lba, d))
            if m:
                sec, off = m['dirent']
                if sec not in dirs: s.seek(sec * RAW); dirs[sec] = bytearray(s.read(RAW))
                for o, v in ((2, lba), (10, len(d))): dirs[sec][24+off+o:24+off+o+8] = struct.pack('<I', v) + struct.pack('>I', v)
        for sec, r in dirs.items(): f.seek(sec * RAW); f.write(lz.fix_sectors(r))
    return log
