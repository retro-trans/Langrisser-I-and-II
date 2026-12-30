# Translator guide

How to change a line, or take the games into another language. You need your own Japanese disc; the Japanese script is not in this repository.

## Set up once

Follow the first commands under "Translate it" in the [README](../README.md). They extract your disc into `work/source/` and make the working
stores `work/translation/en/L1.json` and `L2.json`, which hold the Japanese beside the English. Both stay on your computer: git leaves them out.

## Change a line

1. Find it: `python tools/find.py "part of the line"` shows its id, for example `L2.001.5.002` (game, scenario block, text group, number),
   and the width of every row.
2. Search `work/translation/en/src/` for the id without the game (`001.5.002`) and change the line there. Files starting with `L1` belong to game I,
   `L2` to game II. If the id is not there, the line is a copy of an earlier one: search for its words instead.
3. Import that file: `python tools/tr_add.py 2 work/translation/en/src/L2_001.txt` (1 or 2 is the game).
4. `python tools/build.py --check` reports lines that are too wide or too long; without `--check` it builds the disc.
5. Before a commit, run `python tools/strip_jp.py`. It writes `L1.en.json` and `L2.en.json`, the copies without Japanese that belong in git.

The same Japanese text in the same kind of record is translated once. Changing one line changes every copy of it. To change a single place,
put the line in a file of its own and import it with `--id`.

## Codes

| In the file | Meaning |
| --- | --- |
| `\|` | new row. Dialogue, intros and epilogues break by themselves, so you rarely need it |
| `\|\|` | wait for a button, then a new page |
| `<9:1>` | name of a character; keep it, and keep the same number |
| `<2>`, `<3>` | values the game fills in; keep them. The import warns when one is missing |
| `<5>` | a blank 12 pixels wide |
| `{96}` | fill with blanks up to that pixel column |

## Room

| Text | Row width | Rows |
| --- | --- | --- |
| Dialogue | 168 px | 3 on the first page, 4 on the next ones |
| Scenario intros and conditions | 190 px | 7 |
| Epilogues | 192 px | 4 |

The font is proportional, so count pixels, not letters: `find.py` does it for you. In battle scenes class names have room for 8 letters and
people for 9; those short forms are in `work/glossary/short_names.json`.

## Movies

The subtitles are in `work/translation/en/movies.txt` as `start end text`, in seconds, with `|` for a line break. After a change run
`python tools/movie_subs.py <clip>`, then `python tools/build.py`. `python tools/movie_subs.py shot <clip> <seconds>` draws one finished frame
into `work/source/movie/shot.png`; clip names are the headings in `movies.txt`.

## Names, voices and rules

Names, places and terms are in `work/glossary/`; `characters.json` also says how each person talks. The rules for translating and the three review
passes (accuracy, editing, proofreading) are in [BASE_RULES.md](../BASE_RULES.md). Decisions and doubtful readings are in
[translation_notes.md](translation_notes.md).
