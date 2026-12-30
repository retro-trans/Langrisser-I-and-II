"""Langrisser I&II bitstream LZ (LANG1.EXE 0x80011ba4), C-backed (see lz.c for the build line)."""
import ctypes, os
_l = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lz.dll'))

def decompress(b, off=0, limit=1 << 20):
    src = bytes(b[off:]); out = ctypes.create_string_buffer(limit); used = ctypes.c_int()
    n = _l.lz_dec(src, len(src), out, limit, ctypes.byref(used))
    if n < 0: raise ValueError('bad stream')
    return out.raw[:n], off + used.value

def compress(d):
    out = ctypes.create_string_buffer(len(d) * 10 // 8 + 32)
    n = _l.lz_enc(bytes(d), len(d), out)
    return out.raw[:n]

def fix_sectors(raw):
    b = ctypes.create_string_buffer(bytes(raw), len(raw)); _l.cd_fix(b, len(raw) // 2352); return b.raw
