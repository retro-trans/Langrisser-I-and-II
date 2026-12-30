# Translation notes

Names and terms: `work/glossary/characters.json`, `terms.json`, `classes.json` (full class and troop names), `short_names.json`
(status-bar names: classes at most 8 letters, people at most 9). Review record: `docs/review_log.md`.

## Staff roll

The staff roll is made of pictures (LANG2/BG.DAT, three blocks at 0x385800, 0x3a6000, 0x3c6800). `tools/credits.py` draws the English lines on
the rows of the original lines, so the timing of the roll is unchanged. Most names use the spelling that the demo of game II already prints in
Latin letters. The readings below appear nowhere else in the game and are the usual readings of the characters, **not confirmed**:

| Role | Name used | Note |
| --- | --- | --- |
| Scenario, Planning | Fuma Yato | pen name, reading is a guess |
| Director | Taiji Hida | given name could also be read Yasuharu |
| Music | Masahiro Kusunoki | family name could be Kusu |
| Digital Audio | Shuichi Mizobata, Ryo Kawanishi | |
| Sales | Toshiyuki Komori, Koichiro Terada | |
| Sales Promotion, Public Relations | Kiyoko Kawazoe, Akihiro Kanawa | |
| Graphics | Masaharu Okada | |
| Dubbing | Yasuyuki Konno, Yasushi Nagura, Hitomi Matsuki | |
| Animation (game I) | Yuji Takahashi, Taizo Iino, Toshihide Masudate, Yoshito Kuwa, Studio Gash | Satoru Kiyomaru is confirmed by [Anime News Network](https://www.animenewsnetwork.com/encyclopedia/people.php?id=10635) |

The original has a stray ";100" after one name in the key animation list; it is left out.

## Kept or left out on purpose

- The voices in the movies and battles stay Japanese; only the movies have subtitles. The movies contain no Japanese lettering.
- PSOP, OP and S_11 are music and sounds, MASAYA is the logo, E_J holds only a laugh: no subtitles.
- Developers' leftover "voice 2647" inside L2.009.5.056 is left out.
- The word dictionary of the original text compression (group 4, and L2.101.6) has no English version: the English text does not use it.
- The joke chapters of game II (scenarios in the 70s) keep their jokes; puns that cannot be carried over are replaced by a joke of the same kind
  (for example L2.079.5.037, L2.083.5.195).
- The hand-drawn title card of the joke chapters reads "Super Der", drawn again in the same style.
- Est is written with neutral wording because the script gives no gender.

## Movie subtitles

There is no script of the movies on the disc, so the lines were written down by ear with two speech recognition models (Whisper large v3 and
v2; a third, Kotoba, for the first pass), compared with each other, with the picture and with the wording of the scenarios. Nobody fluent has
listened to them yet. Almost all lines were heard the same way by both models. These were not, and rest on the scene:

| Movie, second | English | Doubt |
| --- | --- | --- |
| S_14, 45 | "Fall back!" | one shouted word as Elwin strikes; taken as the command he gives in S_13 |
| S_14, 33 | "Don't falter!" | first word of the officer's order |
| S_13, 13-22 | "Fall back!" | shouted over the battle |
| S_06, 12 | "Off you go!" | Vargas slaps Elwin on the back |
| OP02, 40 | "Do not worry." | Bernhardt's short answer to his generals |
| S_16, 28 | "All right, we're heading back!" | |
| INT, 43 | "Unity... by force..." | the dying emperor, almost a whisper |
| S_07, 0 | "goddess of light and law" | "law" was heard two ways |
