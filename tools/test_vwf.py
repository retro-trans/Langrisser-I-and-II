"""Run the patched putglyph path in Unicorn, emulate LoadImage into a fake VRAM, compare with a Python
reference and write a picture. Usage: py -3.11 tools/test_vwf.py <1|2> <out.png>"""
import struct, sys
from unicorn import *; from unicorn.mips_const import *
from PIL import Image
from l12 import *; import enc, vwf, font_build
g = int(sys.argv[1]); p = vwf.GAMES[g]; exe = bytearray(disc(f'LANG{g}.EXE')); vwf.patch_exe(exe, g)
gp = {1: 0x8007e560, 2: 0x8007eae8}[g]; font = bytes(font_build.build(g, disc(f'LANG{g}/FONT.DAT')))
mu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN); mu.mem_map(0, 0x200000)
ph = lambda a: a & 0x1fffff
mu.mem_write(ph(0x80010000), bytes(exe[0x800:])); mu.mem_write(ph(p['font']), font)
VW, VH = 256, 96; vram = [[0] * VW for _ in range(VH)]; up = []
def hook(u, a, s, _):
    if a == p['load']:
        x, y, w, h = struct.unpack('<4h', u.mem_read(ph(u.reg_read(UC_MIPS_REG_A0)), 8)); q = ph(u.reg_read(UC_MIPS_REG_A1)); d = u.mem_read(q, w * h * 2); up.append((x, y, w, h))
        for j in range(h):
            for i in range(w * 2):
                b = d[j * w * 2 + i]
                if (x * 4 + i * 2) + 1 < VW: vram[y + j][x * 4 + i * 2] = b & 15; vram[y + j][x * 4 + i * 2 + 1] = b >> 4
        u.reg_write(UC_MIPS_REG_PC, u.reg_read(UC_MIPS_REG_RA))
mu.hook_add(UC_HOOK_CODE, hook, begin=p['load'], end=p['load'])
W = lambda o, v: mu.mem_write(ph(gp + o), struct.pack('<I', v)); R = lambda o: struct.unpack('<I', mu.mem_read(ph(gp + o), 4))[0]
W(p['speed'], 0); W(p['main'], 1); W(p['shad'], 2); W(p['ring'], 60)
def putc(idx):
    mu.reg_write(UC_MIPS_REG_SP, 0x801ff000); mu.reg_write(UC_MIPS_REG_GP, gp); mu.reg_write(UC_MIPS_REG_RA, 0x80001000)
    mu.reg_write(UC_MIPS_REG_V1, idx & 0xffffffff); mu.reg_write(UC_MIPS_REG_A0, 0 if idx < 0 else p['font'] + idx * 18)
    mu.reg_write(UC_MIPS_REG_S0, 0x1234); mu.reg_write(UC_MIPS_REG_S1, 0x5678); mu.reg_write(UC_MIPS_REG_S2, 0x9abc)
    mu.emu_start(p['put'], 0x80001000, count=200000)
    assert mu.reg_read(UC_MIPS_REG_SP) & 0x1fffffff == 0x1ff000 and [mu.reg_read(r) for r in (UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S2)] == [0x1234, 0x5678, 0x9abc]
lines = ['Welcome to Elsaria. My name is', 'Lushiris, Goddess of Light. (100%)', '<5><5>SCENARIO—12: "Exile"…', 'Quick vixens jump; fjord wyzard!?', 'HP 10/10  AT+3 DF-2  ♪ • × ○ △']
ref = [[0] * VW for _ in range(VH)]; bad = 0
for n, t in enumerate(lines):
    y = n * 16; W(p['x'], 0); W(p['y'], y); W(p['n'], 0); b = enc.encode(t); px = 0; i = 0
    for c in b:
        idx = c - 10 if c >= 10 else -1; putc(idx); w = enc.widths()[idx] if idx >= 0 else 12
        if idx >= 0:
            v = int.from_bytes(font[idx * 18:idx * 18 + 18], 'big')
            for r in range(12):
                for k in range(12):
                    if v >> (143 - r * 12 - k) & 1:
                        ref[y + 2 + r][px + k] = 1
                        if ref[y + 3 + r][px + k + 1] == 0 and not (r < 11 and k < 11 and v >> (143 - (r + 1) * 12 - k - 1) & 1): ref[y + 3 + r][px + k + 1] = 2
        px += w
    ok = R(p['n']) == (px + 11) // 12 and R(p['x']) == px // 4 and enc.width(t) == px; bad += not ok
    print(g, px, 'px, counter', R(p['n']), 'ok' if ok else 'MISMATCH')
diff = sum(a != b for r, s in zip(vram, ref) for a, b in zip(r, s)); print('pixels differing from reference:', diff, '| uploads', len(up), 'max words', max(u[2] for u in up))
im = Image.new('RGB', (VW, VH)); im.putdata([{0: (40, 40, 120), 1: (255, 255, 255), 2: (0, 0, 0)}.get(v, (255, 0, 0)) for r in vram for v in r]); im.resize((VW * 4, VH * 4), 0).save(sys.argv[2]); sys.exit(bool(diff or bad))
