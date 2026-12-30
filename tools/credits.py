"""Staff roll of both games: three 4-bit pictures at the end of LANG2/BG.DAT (each: 32-byte palette, 512x512 px).
Cut into columns of 128 px they form one strip, 128 px wide and 5120 rows long (12 columns, the last two empty).
Every original line is replaced where it stood, so the roll keeps its timing; the file keeps its size.
Usage: py -3.11 tools/credits.py <out.png>   picture of the new strip.
Readings of names that no other text of the game confirms are listed in docs/translation_notes.md."""
import sys, numpy as np
from l12 import *
import gfx
OFFS = (0x385800, 0x3a6000, 0x3c6800); INK = 1       # palette entry 1 is the brightest
# one entry per line of the original, top to bottom; '*' = heading (bold)
LINES = '''*Langrisser I & II|*< Cast >|*Langrisser I|Ledin|Ryo Horikawa|Chris|Yuko Minaguchi|Narm|Yumi Toma|Volkoff|Shinji Ogawa|Jessica|Aya Hisakawa
Taylor|Hideo Ishikawa|Albert|Tomohisa Aso|Hawking|Aruno Tahara|Thorne|Hisao Egawa|Ilzak|Tamio Oki|Chaos|Takeshi Watabe|Bozel|Kaneto Shiozawa
Lance|Kazuhiko Inoue|Digos|Tomohisa Aso|Zeld|Yasuhiko Kawazu|Leticia|Emi Uwagawa|Lyas|Ichiro Nagata
*Langrisser II|Elwin|Takeshi Kusao|Liana (Lana)|Mariko Kouda|Cherie|Chisa Yokoyama|Hein|Kappei Yamaguchi|Jessica|Keiko Han|Lester|Kazuki Yao|Keith|Hideyuki Hori
Loren|Shinichi Yamada|Scott|Shinichiro Miki|Aaron|Hidekatsu Shibata|Bernhardt|Shigezo Sasaoka|Leon|Ryotaro Okiayu|Laird|Ryo Horikawa|Egbert|Takeshi Aono
Vargas|Daisuke Gori|Eliza|Yuka Koyama|Imelda|Hiromi Tsuru|Bozel|Kaneto Shiozawa|Chaos|Takeshi Watabe|Lushiris|Akiko Hiramatsu|Rohga|Tessho Genda
Sonya|Michie Tomizawa|Baldo|Yasuhiko Kawazu|Fias|Yusuke Numata|Est|Manami Nakayama|Ost|Tetsu Inada|Morgan|Yoshiyuki Kono|Camilla|Machiko Toyoshima
Priest|Tomohisa Aso|Monsters|Shogo Sakamoto
*< Dubbing Staff >|Director|Isao Mizoguchi|(Two Five)|Animation Sound Effects|Yasuyuki Konno|(Swara Production)|Engineer|Yasushi Nagura|(Avaco|Creative Studio)
Dubbing Studios|Avaco|Creative Studio|Two Five Studio|Assistant|Hitomi Matsuki|(Two Five)
*< Animation|*Staff >|*Langrisser I|Animation Production|Astro Vision|Storyboards, Direction,|Animation Director|Hideki Araki
Key Animation|Satoru Kiyomaru|Yuji Takahashi|Taizo Iino|Toshihide Masudate|In-betweens|Studio Gash|Studio Junio|Art|Studio Uni|CG|Yoshito Kuwa
*Langrisser II|Direction|Koji Yoshikawa|Storyboards|Koji Yoshikawa|Hideki Araki|Animation Director|Hideki Araki
Key Animation|Futoshi Higashide|Shinji Sato|Shinya Uchida|Yasuhiro Hayashi|Kenji Hayama|Animation Check|Keizo Ichikawa|In-betweens & Finishing|F.A.I|International
Color Design|Yoshimasa Masuda|Special Effects|Makoto Nishiyama|Art Director|Junichiro Nishikawa|Backgrounds|Studio Uni|Director of Photography|Yoshiaki Yasuhara
Editing|Shigeru Nishiyama|Production Manager|Masae Kawakami|Shinichi Omata|Production|Tetsuhisa Yamada|Tatsuya Hoshino|Hiroyuki Keima
Production Cooperation|Phoenix|Entertainment|Animation Production|Astro Vision
*< Staff >|Main Program|Kazuhisa Mitani|Technical|Advisor|Tomohiko Matsuda|Scenario|Fuma Yato|Scenario Assistance|Hiroaki Hori|Yo Hazuki|Planning|Fuma Yato
Planning Assistance|Masayuki Suzuki (NCS)|Main Graphics|Shuichi Furuno|Masayuki Suzuki (NCS)|Graphics|Masahiro Oba|Masaharu Okada|Takahide Saito (NCS)|Takeyoshi Akane
Sound|Producer|Isao Mizoguchi|(Two Five)|Sound|Direction|Koji Yoshimura|(Two Five)|Music|Noriyuki Iwadare|(Two Five)|Masahiro Kusunoki
Digital Audio|Shuichi Mizobata|(Two Five)|Ryo Kawanishi|Sales|Toshiyuki Komori|Koichiro Terada|Sales Promotion|Kiyoko Kawazoe|Public Relations|Akihiro Kanawa
Character|Design|Satoshi Urushihara|Director|Taiji Hida|Hiroaki Hori|Producer|Shinjiro Takada|Produced by Career Soft|Published by NCS|(C) 1997 NCS'''.replace('\n', '|').split('|')
def read(d):
    c = []
    for o in OFFS:
        a = np.frombuffer(d, np.uint8, 0x20000, o + 0x20).reshape(512, 256); p = np.stack([a & 15, a >> 4], 2).reshape(512, 512); c += [p[:, i:i + 128] for i in range(0, 512, 128)]
    return np.concatenate(c)
def lines(s):
    r = (s > 0).any(1); out = []; y = 0
    while y < len(r):
        if r[y]:
            e = y
            while r[e] or r[e + 1]: e += 1
            x = np.nonzero((s[y:e] > 0).any(0))[0]; out.append((y, int(x[0]))); y = e
        else: y += 1
    return out
# hand-drawn title card of the joke chapters (8-bit picture at 0x53000, pixels at +0x208): the words "Super" / "Der" as pen strokes
CARD = 0x53000 + 0x208
PEN = [[(52, 38), (40, 28), (24, 30), (16, 42), (24, 53), (42, 60), (50, 72), (44, 88), (28, 95), (13, 86)], [(64, 60), (62, 82), (70, 94), (82, 90), (88, 62)], [(88, 62), (89, 84), (96, 94)],
       [(108, 60), (110, 90), (108, 122)], [(109, 70), (120, 60), (131, 66), (132, 82), (122, 93), (109, 88)], [(146, 78), (170, 74), (166, 61), (153, 60), (145, 72), (147, 88), (158, 95), (173, 89)],
       [(186, 60), (188, 94)], [(187, 76), (196, 63), (208, 62)], [(92, 142), (94, 206)], [(82, 144), (112, 142), (132, 156), (134, 182), (118, 202), (84, 208)],
       [(150, 188), (176, 184), (171, 170), (157, 169), (148, 182), (150, 199), (162, 207), (180, 200)], [(194, 168), (197, 208)], [(195, 186), (205, 172), (222, 170)]]
def card():
    """thin lines whose colour runs through palette entries 7-11, like the original"""
    m = np.zeros((256, 256), np.uint8)
    for st in PEN:
        q = np.array([st[0]] + st + [st[-1]], float); k = 0
        for i in range(1, len(q) - 2):                  # smooth curve through the points
            for t in np.arange(0, 1, .005):
                a, b, c, e = q[i - 1:i + 3]; x, y = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)
                if not m[int(round(y)), int(round(x))]: m[int(round(y)), int(round(x))] = 7 + k // 7 % 5; k += 1
    return m
def patch():
    d = bytearray(disc('LANG2/BG.DAT')); d[CARD:CARD + 65536] = card().tobytes(); s = read(d); at = lines(s); assert len(at) == len(LINES), (len(at), len(LINES)); n = np.zeros_like(s)
    for (y, x), t in zip(at, LINES):
        m = gfx.mask(t.lstrip('*'), t[0] == '*') > 0; w = m.shape[1]; assert w <= 126, (t, w); x = min(x, 127 - w)
        n[y:y + 12, x:x + w][m] = INK
    for i, o in enumerate(OFFS):
        p = np.concatenate([n[(i * 4 + k) * 512:(i * 4 + k + 1) * 512] for k in range(4)], 1); d[o + 0x20:o + 0x20 + 0x20000] = (p[:, ::2] | p[:, 1::2] << 4).astype(np.uint8).tobytes()
    assert (read(d) == n).all(); return bytes(d)
if __name__ == '__main__':
    from PIL import Image
    Image.fromarray((card() > 0).astype(np.uint8) * 255).save(sys.argv[1].replace('.png', '-card.png'))
    s = read(patch())[:5120]; Image.fromarray(np.concatenate([np.pad((s[i:i + 640] > 0).astype(np.uint8) * 255, ((0, 0), (0, 4)), constant_values=60) for i in range(0, 5120, 640)], 1)).save(sys.argv[1])
