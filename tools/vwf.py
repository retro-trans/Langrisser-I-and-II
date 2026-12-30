"""Variable-width text renderer for Langrisser I&II.

The original putglyph (L1 0x80016304 / L2 0x800163dc) uploads one 12x14 px tile per glyph and moves the
cursor 3 VRAM words. The hook composes glyphs at pixel positions and uploads only the words it touched.
Code, width table, state and the 64-entry upload ring live inside the resident FONT.DAT image, in glyph
slots of kanji the English text never uses, so no RAM outside the font's own buffer is claimed.
R3000 rules kept: explicit load-delay slots, no unaligned access, no MIPS II opcodes."""
import struct, sys
from keystone import Ks, KS_ARCH_MIPS, KS_MODE_MIPS32, KS_MODE_LITTLE_ENDIAN

CODE = 0x10B0            # offsets inside FONT.DAT
DATA = 0x1500
RING = 0x1800            # 64 * 112 bytes, one per possible libgpu queue entry (same guarantee as the original ring)
FREE = 0x3400            # start of free space for relocated EXE strings
NW = 237                 # glyphs reachable with one-byte codes have a width entry
SPREAD, SUB, PX, TOG, CARRY, WTAB = 0, 0x20, 0x24, 0x28, 0x2C, 0x48

GAMES = {
 1: dict(font=0x80170400, put=0x80016304, x=0xa04, y=0xa14, n=0xb78, speed=0x80c, main=0x934, shad=0xa90, ring=0xb94, load=0x80066064),
 2: dict(font=0x80168000, put=0x800163dc, x=0x974, y=0x984, n=0xaec, speed=0x77c, main=0x8a4, shad=0xa00, ring=0xb04, load=0x80064564),
}

SRC = '''
 addiu $sp,$sp,-0x28
 sw $ra,0x20($sp)
 sw $s1,0x18($sp)
 sw $s2,0x1c($sp)
 lui $t9,{dhi}
 ori $t9,$t9,{dlo}
 sltiu $v0,$v1,{NW}
 beqz $v0,1f
 addiu $t8,$zero,12
 addu $v0,$t9,$v1
 lbu $t8,{WTAB}($v0)
1:
 lw $t0,{n}($gp)
 nop
 bnez $t0,2f
 nop
 sw $zero,{SUB}($t9)
 sw $zero,{PX}($t9)
 sw $zero,{C0}($t9)
 sw $zero,{C1}($t9)
 sw $zero,{C2}($t9)
 sw $zero,{C3}($t9)
 sw $zero,{C4}($t9)
 sw $zero,{C5}($t9)
 sw $zero,{C6}($t9)
2:
 lw $t7,{SUB}($t9)
 move $a2,$zero
 addu $t0,$t7,$t8
 srl $t5,$t0,2
 beqz $a0,7f
 addiu $t6,$t0,3
 srl $t6,$t6,2
 lw $v1,{ring}($gp)
 lui $a2,{rhi}
 addiu $v1,$v1,1
 andi $v1,$v1,0x3f
 sw $v1,{ring}($gp)
 ori $a2,$a2,{rlo}
 sll $v0,$v1,7
 sll $v1,$v1,4
 subu $v0,$v0,$v1
 addu $a2,$a2,$v0
 lbu $s0,{main}($gp)
 lbu $s1,{shad}($gp)
 move $a1,$a0
 addiu $a3,$t9,{CARRY}
 move $t4,$zero
 move $t3,$zero
 move $t2,$a2
3:
 sltiu $v0,$t3,12
 beqz $v0,5f
 move $t0,$zero
 andi $v0,$t3,1
 lbu $v1,1($a1)
 bnez $v0,4f
 nop
 lbu $t0,0($a1)
 srl $v1,$v1,4
 sll $t0,$t0,8
 sll $v1,$v1,4
 b 5f
 or $t0,$t0,$v1
4:
 lbu $t0,2($a1)
 andi $v1,$v1,15
 sll $v1,$v1,12
 sll $t0,$t0,4
 or $t0,$t0,$v1
 addiu $a1,$a1,3
5:
 srlv $t0,$t0,$t7
 srl $t1,$t4,1
 nor $v0,$t0,$zero
 and $t1,$t1,$v0
 move $t4,$t0
 lhu $a0,0($a3)
 move $s2,$zero
 move $v0,$zero
6:
 srl $v1,$t0,12
 sll $v1,$v1,1
 addu $v1,$v1,$t9
 lhu $v1,{SPREAD}($v1)
 sll $t0,$t0,4
 multu $v1,$s0
 andi $t0,$t0,0xffff
 srl $v1,$t1,12
 sll $v1,$v1,1
 addu $v1,$v1,$t9
 mflo $ra
 lhu $v1,{SPREAD}($v1)
 or $a0,$a0,$ra
 sll $t1,$t1,4
 multu $v1,$s1
 andi $t1,$t1,0xffff
 nop
 mflo $ra
 or $a0,$a0,$ra
 bne $v0,$t5,8f
 nop
 move $s2,$a0
8:
 sh $a0,0($t2)
 addiu $t2,$t2,2
 addiu $v0,$v0,1
 bne $v0,$t6,6b
 move $a0,$zero
 sh $s2,0($a3)
 addiu $a3,$a3,2
 addiu $t3,$t3,1
 sltiu $v0,$t3,14
 bnez $v0,3b
 nop
 b 9f
 nop
7:
 beqz $t5,9f
 nop
 sw $zero,{C0}($t9)
 sw $zero,{C1}($t9)
 sw $zero,{C2}($t9)
 sw $zero,{C3}($t9)
 sw $zero,{C4}($t9)
 sw $zero,{C5}($t9)
 sw $zero,{C6}($t9)
9:
 lw $v0,{x}($gp)
 lw $v1,{y}($gp)
 sh $v0,0x10($sp)
 addu $v0,$v0,$t5
 sw $v0,{x}($gp)
 addiu $v1,$v1,2
 sh $v1,0x12($sp)
 sh $t6,0x14($sp)
 addiu $v0,$zero,14
 sh $v0,0x16($sp)
 addu $v0,$t7,$t8
 andi $v0,$v0,3
 sw $v0,{SUB}($t9)
 lw $v0,{PX}($t9)
 lui $v1,0
 addu $v0,$v0,$t8
 sw $v0,{PX}($t9)
 addiu $v0,$v0,11
 ori $v1,$v1,0xaaab
 multu $v0,$v1
 mflo $v0
 srl $v0,$v0,19
 sw $v0,{n}($gp)
 beqz $a2,1f
 nop
 addiu $a0,$sp,0x10
 lui $v0,{lhi}
 ori $v0,$v0,{llo}
 jalr $v0
 move $a1,$a2
1:
 lui $t9,{dhi}
 ori $t9,$t9,{dlo}
 lw $v0,{TOG}($t9)
 lw $v1,{speed}($gp)
 xori $v0,$v0,1
 sw $v0,{TOG}($t9)
 bnez $v0,2f
 nop
 move $v1,$zero
2:
 lw $ra,0x20($sp)
 lw $s1,0x18($sp)
 lw $s2,0x1c($sp)
 jr $ra
 addiu $sp,$sp,0x28
'''

def assemble(text, addr):
    """Two-pass numeric-label resolver on top of keystone (keystone's MIPS local labels are unreliable)."""
    ks = Ks(KS_ARCH_MIPS, KS_MODE_MIPS32 | KS_MODE_LITTLE_ENDIAN); ins = []; labs = {}
    for l in text.split('\n'):
        l = l.split('#')[0].strip()
        if not l: continue
        if l.endswith(':'): labs.setdefault(l[:-1], []).append(len(ins)); continue
        ins.append(l)
    out = b''
    for i, l in enumerate(ins):
        a = l.rsplit(',', 1) if ',' in l else l.split(' ', 1); t = a[-1].strip(); op = l.split()[0]
        if t[-1] in 'fb' and t[:-1].isdigit() and op in ('b', 'beqz', 'bnez', 'bne', 'beq'):
            c = labs[t[:-1]]; tgt = min(x for x in c if x > i) if t[-1] == 'f' else max(x for x in c if x <= i)
            d = (tgt - i - 1) & 0xffff; r = [REG[x.strip().lstrip('$')] for x in l[len(op):].split(',')[:-1]]
            rs, rt = (r + [0, 0])[:2]
            out += struct.pack('<I', (4 if op in ('b', 'beqz', 'beq') else 5) << 26 | rs << 21 | rt << 16 | d); continue
        e, _ = ks.asm('.set noreorder\n.set noat\n' + l, addr + 4 * i); assert len(e) == 4, (l, len(e)); out += bytes(e)
    return out
REG = {n: i for i, n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}

def check_delay(code):
    """No instruction may read a register loaded by the lw/lbu/lhu directly before it."""
    w = struct.unpack('<%dI' % (len(code) // 4), code)
    for i in range(len(w) - 1):
        if w[i] >> 26 in (0x20, 0x21, 0x23, 0x24, 0x25):
            r = w[i] >> 16 & 31; n = w[i + 1]; op = n >> 26
            reads = {n >> 21 & 31} | ({n >> 16 & 31} if op in (0, 4, 5, 0x28, 0x29, 0x2b) else set())
            if r and r in reads: raise ValueError('load delay hazard at +%#x' % (i * 4))

def build(g, widths):
    p = GAMES[g]; d = p['font'] + DATA; r = p['font'] + RING; c = {'C%d' % i: CARRY + 4 * i for i in range(7)}
    s = SRC.format(dhi=d >> 16, dlo=d & 0xffff, rhi=r >> 16, rlo=r & 0xffff, lhi=p['load'] >> 16, llo=p['load'] & 0xffff,
                   NW=NW, SPREAD=SPREAD, SUB=SUB, PX=PX, TOG=TOG, CARRY=CARRY, WTAB=WTAB, **c, **{k: p[k] for k in ('x', 'y', 'n', 'speed', 'main', 'shad', 'ring')})
    code = assemble(s, p['font'] + CODE); check_delay(code)
    data = b''.join(struct.pack('<H', sum(1 << 4 * k for k in range(4) if b >> (3 - k) & 1)) for b in range(16)) + b'\0' * (WTAB - 0x20) + bytes(widths)
    assert CODE + len(code) <= DATA and DATA + len(data) <= RING, (hex(len(code)), hex(len(data)))
    return code, data

def patch_exe(exe, g):
    """Redirect putglyph; exe is a bytearray of the PS-X EXE file."""
    p = GAMES[g]; o = p['put'] - 0x80010000 + 0x800; w = lambda k: struct.unpack_from('<I', exe, o + k)[0]
    assert w(8) >> 26 == 4 and w(0x40) >> 26 == 4 and w(0xc) == 0xafb00018, 'unexpected putglyph code'
    struct.pack_into('<I', exe, o + 8, 3 << 26 | (p['font'] + CODE) >> 2 & 0x3ffffff)
    for k in range(0x10, 0x40, 4): struct.pack_into('<I', exe, o + k, 0)
