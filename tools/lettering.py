"""The 16x16 outlined menu lettering (IMG.DAT entries 37-39): glyph order and finder for its index lists.
Usage: py -3.11 tools/lettering.py <1|2>   prints every run of glyph indexes that spells a known word."""
import os, re, sys
G = "アイテム装備ショップ指揮官配置兵士属END購入売却選択出撃フェ次ズ終了勝利条件SAVへLODゲーム設定K?Yセ速度高通常戦闘ブンF表示コィグデタをロドしすか面続きらナリオがありせん壊れてどの0123456789まTURCIM_PH移動攻魔法召喚治療令不足で消費最大防御手そこには来味方ユニト敵い行済み可えなスし果報告名前決め下さ突X"
if __name__ == '__main__':

    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'source', 'disc')
    d = open(os.path.join(R, f'LANG{sys.argv[1]}.EXE'), 'rb').read()
    W = '兵士 指揮 魔法 デタ ゲー ゲム シナ アイテ ター TURN 攻撃 移動 設定 条件 戦闘 命令 ユニ 敵 ロー セー SAVE LOAD END 名前 購入 売却 終了 報告 召喚 治療 速度 通常 高速 表示 データ 不足 消費 最大 防御 勝利 来ません 味方 行動 出撃 決め 結果 突撃 OK し下さい シナリオ 可能 配置 配属'.split()
    s = {}
    for w in W:
        try: ix = [G.index(c) for c in w]
        except ValueError: continue
        if len(ix) < 2: continue
        for p in (bytes(ix),):
            for m in re.finditer(re.escape(p), d): s.setdefault(m.start(), []).append(w)
    last = -99
    for a in sorted(s):
        if a - last < 24: last = a; continue
        last = a; b = d[a-8:a+56]
        print(hex(a + 0x8000f800), ''.join('/' if x == 255 else G[x] if x < 166 else f'<{x:x}>' for x in b))
