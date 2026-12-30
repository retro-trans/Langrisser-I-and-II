"""Labelled screenshots of the game's UI. Usage: py -3.11 tools/ui_doc.py [screen ...]     (emulator running, states of docs/debug_tools.md)
Reads work/ui/ui_elements.json: per screen the save state, the buttons to press, and the elements with x, y, w, h in screen pixels.
Writes work/ui/<screen>.png: the capture at 3x size with every element boxed and numbered, the names listed beside it."""
import json, os, sys
from PIL import ImageDraw, ImageFont
from l12 import ROOT
from play import *
import hot
U = os.path.join(ROOT, 'work', 'ui')
def main(only):
    J = json.load(open(os.path.join(U, 'ui_elements.json'), encoding='utf-8'))
    for name, s in J['screens'].items():
        if only and name not in only: continue
        hot.main('load', str(s['state']))
        for k in s['keys']: duck('act', *k.split())
        im = Image.open(D + r'\latest.png').convert('RGB'); z = 3; b = im.resize((im.width * z, im.height * z), Image.NEAREST); I = Image.new('RGB', (b.width + 420, max(b.height, 40 + 24 * len(s['elements']))), (24, 24, 28)); I.paste(b, (0, 0)); d = ImageDraw.Draw(I)
        f = ImageFont.truetype('arial.ttf', 15); d.text((b.width + 12, 8), name, font=f, fill=(255, 255, 255))
        for i, e in enumerate(s['elements'], 1):
            c = [(255, 90, 90), (90, 220, 255), (255, 220, 70), (140, 255, 140), (255, 150, 255)][i % 5]; x, y, w, h = (v * z for v in (e['x'], e['y'], e['w'], e['h']))
            d.rectangle((x, y, x + w, y + h), outline=c, width=2); d.rectangle((x, y, x + 20, y + 18), fill=c); d.text((x + 3, y), str(i), font=f, fill=(0, 0, 0))
            d.text((b.width + 12, 12 + 24 * i), f"{i}  {e['id']}  ({e['x']},{e['y']} {e['w']}x{e['h']})", font=f, fill=c)
        I.save(os.path.join(U, name + '.png')); print(name)
if __name__ == '__main__': main(sys.argv[1:])
