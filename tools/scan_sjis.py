"""Find Shift-JIS string runs in a file. Usage: python scan_sjis.py <file> <out.txt> [minchars]"""
import re, sys
d = open(sys.argv[1], 'rb').read(); m = int(sys.argv[3]) if len(sys.argv) > 3 else 2
pat = re.compile(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\x0a]){%d,}' % m)
n = 0
with open(sys.argv[2], 'w', encoding='utf-8') as o:
    for x in pat.finditer(d):
        s = x.group()
        if not re.search(rb'[\x81-\x9f\xe0-\xea][\x40-\xfc]', s): continue
        try: t = s.decode('cp932')
        except UnicodeDecodeError: continue
        if sum('\u3040' <= c <= '\u30ff' for c in t) * 3 < len(t) and len(t) < 4: continue
        o.write('%06x\t%s\n' % (x.start(), t.replace('\n', '\\n'))); n += 1
print(sys.argv[1], n)
