"""Disassemble a PS-X EXE to text. Usage: python mdis.py <exe> <out.txt>"""
import struct, sys
from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS32, CS_MODE_LITTLE_ENDIAN
d = open(sys.argv[1], 'rb').read()
pc, gp, base, size = struct.unpack_from('<4I', d, 16)
md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 | CS_MODE_LITTLE_ENDIAN)
with open(sys.argv[2], 'w') as o:
    o.write('# pc=%x base=%x size=%x\n' % (pc, base, size))
    for off in range(0x800, 0x800 + size, 4):
        w, = struct.unpack_from('<I', d, off); a = base + off - 0x800
        i = next(md.disasm(d[off:off+4], a), None)
        o.write('%08x %08x %s\n' % (a, w, (i.mnemonic + ' ' + i.op_str) if i else '.word'))
