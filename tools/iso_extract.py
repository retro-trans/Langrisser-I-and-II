"""Extract data files from the MODE2/2352 track (read-only input).
Usage: python -I tools/iso_extract.py <track1.bin> <outdir> [--skip-large]
--skip-large leaves out movies (.STR) and voice packs, which carry no text records."""
import json, os, struct, sys

def main():
    src, out = sys.argv[1], sys.argv[2]
    skip = '--skip-large' in sys.argv
    f = open(src, 'rb')
    def read(lba, size):
        f.seek(lba * 2352)
        n = (size + 2047) // 2048
        raw = f.read(n * 2352)
        return b''.join(raw[i*2352+24:i*2352+24+2048] for i in range(n))[:size]
    man = []
    def walk(lba, size, path):
        d = read(lba, size)
        for s in range(0, len(d), 2048):
            o = s
            while o < s + 2048 and d[o]:
                l = d[o]; r = d[o:o+l]; name = r[33:33+r[32]]
                e, = struct.unpack_from('<I', r, 2); z, = struct.unpack_from('<I', r, 10)
                if name not in (b'\0', b'\1'):
                    p = path + name.decode('ascii').split(';')[0]
                    if r[25] & 2:
                        walk(e, z, p + '/')
                    else:
                        big = p.endswith('.STR') or 'VOICE.PAC' in p
                        man.append({'path': p, 'lba': e, 'size': z, 'dirent': [lba + s // 2048, o - s], 'extracted': not (skip and big)})
                        if not (skip and big):
                            t = os.path.join(out, p); os.makedirs(os.path.dirname(t), exist_ok=True)
                            open(t, 'wb').write(read(e, z))
                o += l
    r = read(16, 2048)[156:190]
    walk(struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0], '')
    json.dump(sorted(man, key=lambda x: x['lba']), open(os.path.join(out, 'manifest.json'), 'w'), indent=1)
    print(len(man), 'files,', sum(m['extracted'] for m in man), 'extracted')
main()
