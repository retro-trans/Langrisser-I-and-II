"""Contact sheets of IMG.DAT. Entry = LZ( u16 palettes, u16 0, u16 w8, u16 h8, 4bpp rows, w8*8 px wide ).
Usage: py -3.11 tools/imgsheet.py <1|2> [first last [scale]]"""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lz
g = sys.argv[1]; R = 'work/source/'
d = open(R + f'disc/LANG{g}/IMG.DAT', 'rb').read()
off = struct.unpack_from('<%dI' % (struct.unpack_from('<I', d)[0] // 4), d)
a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(off) - 2)
s = int(sys.argv[4]) if len(sys.argv) > 4 else 1
os.makedirs(R + f'img{g}', exist_ok=True)
W = 1560; S = []; x = y = rowh = 0; items = []
for k in range(a, b + 1):
    t = lz.decompress(d[off[k]:])[0]
    open(R + f'img{g}/{k:03d}.bin', 'wb').write(t)
    n, z, w, h = struct.unpack_from('<4H', t); body = t[4 + n * 32 + 4 - (4 if 0 else 0):] if n else t[8:]
    if n: w, h = struct.unpack_from('<2H', t, 4 + n * 32); body = t[8 + n * 32:]
    if not w or not h or len(body) < w * h * 32: items.append((k, None, (n, z, w, h, len(t)))); continue
    p = np.frombuffer(body[:w * h * 32], np.uint8); p = np.stack([p & 15, p >> 4], 1).reshape(h * 8, w * 8)
    items.append((k, np.kron(p, np.ones((s, s), np.uint8)) * 17, (n, z, w, h, len(t))))
print(g, 'odd entries', [(k, i) for k, im, i in items if im is None][:40])
pages = [[]]
for k, im, i in items:
    if im is None: continue
    h, w = im.shape
    if x + w + 3 > W: x = 0; y += rowh; rowh = 0
    if y + h + 14 > 1500: pages.append([]); x = y = rowh = 0
    pages[-1].append((x, y, k, im)); x += w + 3; rowh = max(rowh, h + 14)
for n, pg in enumerate(pages):
    H = max(y + im.shape[0] + 14 for x, y, k, im in pg); I = Image.new('L', (W, H), 40); D = ImageDraw.Draw(I)
    for x, y, k, im in pg: D.text((x, y), str(k), fill=255); I.paste(Image.fromarray(im), (x, y + 12))
    I.save(R + f'img{g}/lin_{a:03d}_{n}.png')
print('pages', len(pages))
