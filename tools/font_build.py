"""English FONT.DAT image (glyphs + renderer code, tables and free space). See vwf.py for the layout."""
import enc, vwf
def build(g, orig):
    f = bytearray(orig); f[:vwf.CODE] = b'\0' * vwf.CODE
    for c, s in enc.SLOT.items(): f[s * 18:s * 18 + 18] = enc.cell(c)
    code, data = vwf.build(g, enc.widths())
    f[vwf.CODE:vwf.FREE] = b'\0' * (vwf.FREE - vwf.CODE)
    f[vwf.CODE:vwf.CODE + len(code)] = code; f[vwf.DATA:vwf.DATA + len(data)] = data
    return f
