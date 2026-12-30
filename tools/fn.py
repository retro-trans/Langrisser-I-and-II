"""Print disassembly by address range or whole function. Usage: python fn.py <1|2|SLPS> <start> [end]"""
import os, sys
f = {'1': 'LANG1.EXE', '2': 'LANG2.EXE', 'S': 'SLPS_008.97', 'M': 'MOVIE.EXE'}[sys.argv[1][0].upper()]
a = int(sys.argv[2], 16); b = int(sys.argv[3], 16) if len(sys.argv) > 3 else None
on = 0
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'source', 'scan', f + '.asm')):
    if l[0] == '#': continue
    x = int(l[:8], 16)
    if x < a: continue
    if b and x > b: break
    print(l[2:8], l[18:].rstrip())
    if not b:
        if on: break
        on = l[18:].startswith('jr $ra')
