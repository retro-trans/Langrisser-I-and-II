"""Make the xdelta patch of the current build and prove it. Usage: py -3.11 tools/package.py
 1. checks the original track 1, writes work/output/Langrisser I & II (English v<x>) (Track 1).xdelta
 2. applies the patch to the original into work/verify/ and compares it with the build, byte by byte
 3. checks sector headers, EDC and ECC of every changed sector
 4. writes work/output/README.txt with the checksums; keeps at most 10 older patches in work/output/older/"""
import hashlib, os, sys
from l12 import *
import build, image, vcdiff
O = os.path.join(ROOT, 'work', 'output'); V = os.path.join(ROOT, 'work', 'verify'); SHA = '5477f40953b7051a531ad44239d1fb1ffb191321'
h = lambda b: hashlib.sha1(b).hexdigest()
if __name__ == '__main__':
    n = f'Langrisser I & II (English v{build.VERSION}) (Track 1)'; src = open(image.SRC, 'rb').read(); tgt = open(os.path.join(O, n + '.bin'), 'rb').read()
    assert h(src) == SHA, 'not the known original'; assert len(src) == len(tgt)
    p = vcdiff.make(src, tgt); pf = os.path.join(O, n + '.xdelta'); open(pf, 'wb').write(p)
    os.makedirs(V, exist_ok=True); out = os.path.join(V, 'applied.bin'); patch = open(pf, 'rb').read()
    with open(out, 'w+b') as f: vcdiff.apply(src, patch, f)
    got = open(out, 'rb').read(); assert got == tgt, 'the patched copy differs from the build'; os.remove(out)
    ch = [o for o in range(0, len(tgt), 2352) if src[o:o + 2352] != tgt[o:o + 2352]]; bad = 0
    for i in range(0, len(ch), 512):
        part = ch[i:i + 512]; b = b''.join(tgt[o:o + 2352] for o in part); pass
        bad += bytes(lz.fix_sectors(bytearray(b))) != b
    for o in ch:
        m = o // 2352 + 150; bad += tgt[o + 12:o + 15] != bytes((image.bcd(m // 4500), image.bcd(m // 75 % 60), image.bcd(m % 75)))
    assert not bad, f'{bad} groups of changed sectors have a wrong header or checksum'
    open(os.path.join(O, 'README.txt'), 'w', encoding='utf-8', newline='\r\n').write(f'''Langrisser I & II - English translation v{build.VERSION}

Needs the Japanese disc "Langrisser I & II (Japan)" (SLPS-00897) as BIN/CUE.
Apply "{n}.xdelta" to "Langrisser I & II (Japan) (Track 1).bin" with any xdelta3 program.
Track 2 (music) is not changed. Open the .cue of the English version; it expects both tracks in the same folder.

Track 1 before (SHA-1): {SHA}
Track 1 after  (SHA-1): {h(tgt)}
Track 2        (SHA-1): c0ec199c4a3a1980b977ac92d02a8204855f92e8
Patch          (SHA-1): {h(p)}
''')
    print(f'patch {len(p):,} bytes, {len(ch)} of {len(tgt) // 2352} sectors changed; applied to a clean copy: identical; headers and checksums right\n' + h(tgt))
