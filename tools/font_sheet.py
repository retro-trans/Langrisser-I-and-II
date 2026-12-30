"""Render a 12x12 1bpp FONT.DAT to a labelled sheet. Usage: python font_sheet.py <FONT.DAT> <out.png> [first] [count] [scale]"""
import sys
from PIL import Image, ImageDraw
def glyph(d, i):
    bits = int.from_bytes(d[i*18:i*18+18], 'big')
    return [[bits >> (143 - y*12 - x) & 1 for x in range(12)] for y in range(12)]
if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    a = int(sys.argv[3], 0) if len(sys.argv) > 3 else 0; n = int(sys.argv[4], 0) if len(sys.argv) > 4 else len(d)//18
    s = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    c = 32; cw = 14*s; rows = (n+c-1)//c
    im = Image.new('L', (40+c*cw, 14+rows*cw), 40); dr = ImageDraw.Draw(im)
    for x in range(c): dr.text((42+x*cw, 1), '%02X' % x, fill=160)
    for k in range(n):
        i = a+k
        if (i+1)*18 > len(d): break
        x0, y0 = 40+(k % c)*cw, 14+(k//c)*cw
        if k % c == 0: dr.text((2, y0+4), '%04X' % i, fill=160)
        for y, r in enumerate(glyph(d, i)):
            for x, b in enumerate(r):
                dr.rectangle([x0+x*s, y0+y*s, x0+x*s+s-1, y0+y*s+s-1], fill=255 if b else 0)
    im.save(sys.argv[2])
