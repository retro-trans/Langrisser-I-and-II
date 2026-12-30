"""Drive the headless emulator and collect a contact sheet.
Usage: py -3.11 tools/play.py out.png "act args" ["act args" ...]   e.g. "circle wait:500" "--fast wait:3000"
Each argument is one 'duck.py act' call; its closing screenshot becomes one tile (2x scale)."""
import subprocess, sys
from PIL import Image
D = r'E:\Emu\DuckStationAI'
def duck(*a): return subprocess.run([sys.executable, D + r'\duck.py', *a], cwd=D, capture_output=True, text=True)
def main(out, acts):
    im = []
    for a in acts:
        r = duck(*a.split()) if a.split()[0] in ('load', 'save', 'shot') else duck('act', *a.split())
        if r.returncode: print(a, r.stdout[-300:], r.stderr[-300:]); break
        im.append(Image.open(D + r'\latest.png').convert('RGB').copy())
    if not im: return
    w = max(i.width for i in im); h = max(i.height for i in im); c = min(3, len(im)); s = Image.new('RGB', (c * (w + 4), (len(im) + c - 1) // c * (h + 4)))
    for k, i in enumerate(im): s.paste(i, (k % c * (w + 4), k // c * (h + 4)))
    z = max(1, min(3, 1200 // s.width)); s.resize((s.width * z, s.height * z), Image.NEAREST).save(out)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
