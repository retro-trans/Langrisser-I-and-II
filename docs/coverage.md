# Text and picture coverage

Status of build 0.2.0. `py -3.11 tools/coverage.py` reads every text back out of the built disc image and compares it with what the build meant
to write; it ends with `OPEN in total: 0`.

## Translation coverage (texts)

| Where | What | Records | English |
| --- | --- | --- | --- |
| LANG1/SCEN.DAT | dialogue, opening | 1,374 | all |
| | names, items and spells, menus, system messages | 969 | all |
| | victory conditions, scenario intros, epilogues | 168 | all |
| LANG2/SCEN.DAT | dialogue of 78 scenarios, tutorial, demo | 12,872 | all |
| | names, items and spells, menus, system messages | 937 | all |
| | victory conditions, demo captions | 475 | all |
| | scenario intros, 13 endings | 329 used | all; 126 copies in ending blocks that never show them are left empty |
| LANG1.EXE, LANG2.EXE | class and unit names (status bar and windows), Opening / Ending labels, memory card titles | 205 / 183 strings | all |
| Dictionary of the original text compression | L1 and L2 group 4, L2.101.6 | - | not needed: English does not use it |

Numbers count each text once; most system text is stored in every scenario block on the original disc and once in the patched one.

## Pictures with lettering

| Where | What | State |
| --- | --- | --- |
| LANG1, LANG2 IMG.DAT 0, 342 | 8x8 status font | Latin letters drawn over the kana (`tools/gfx.py`) |
| IMG.DAT 37-39 | outlined menu lettering | redrawn (`tools/lettering.py`, `tools/gfx.py`) |
| IMG.DAT banners, title menu | phase banners, Start / Load | redrawn (`tools/gfx.py`) |
| LANG2/BG.DAT 0x385800, 0x3a6000, 0x3c6800 | staff roll | redrawn (`tools/credits.py`) |
| LANG2/BG.DAT 0x53000 | hand-drawn title of the joke chapters | redrawn (`tools/credits.py`) |
| LANG2/BG.DAT, other pictures | landscapes, title pictures, closing pictures | lettering is already in Latin letters |
| FACE.DAT | portraits | all 129 distinct portraits looked at: no lettering; the small entries beside them are eye and mouth pictures |
| MOVIE/*.STR | 21 movies | no Japanese lettering; the 16 with speech have English subtitles (`work/translation/en/movies.txt`, `tools/movie_subs.py`), checked by `tools/movie_put.py` |

## Playtest coverage

See `docs/playtest.md`.
