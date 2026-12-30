# Script review log

Workflow: `BASE_RULES.md` (accuracy, then editorial, then proofreading). Slices are written by `tools/scenes.py --en` and
`tools/review.py`; every row is read in both languages with its neighbours. Slices 1_xx and 2_xx hold dialogue
(group 5, plus group 6 of L1 block 020); slices o1_x and o2_x hold everything else, by text group.

| Slice | Blocks | Rows read | Edited IDs | Notes |
|---|---|---|---|---|
| 1_01 | L1 000-006 | 414 | 001.5.011 | |
| 1_02 | L1 007-014 | 438 | 010.5.049, 014.5.060 | "monsters" was the name token, capital M mid-sentence |
| 1_03 | L1 015-020 | 328 | - | |
| 2_01 | L2 000-001 | 335 | 000.5.044 | "Imperial Soldiers" token replaced by plain words |
| 2_02 | L2 002-003 | 409 | 002.5.186, 002.5.189 | same |
| 2_03 | L2 004-005 | 310 | - | |
| 2_04 | L2 006-007 | 330 | - | |
| 2_05 | L2 008-010 | 412 | - | 009.5.056: stray debug text of the original left out on purpose |
| 2_06 | L2 011-013 | 351 | - | |
| 2_07 | L2 014-016 | 350 | - | |
| 2_08 | L2 017-019 | 354 | - | |
| 2_09 | L2 020-024 | 290 | - | |
| 2_10 | L2 025-029 | 358 | - | |
| 2_11 | L2 030-037 | 341 | - | 032-035 have no new rows (shared text) |
| 2_12 | L2 038-039 | 288 | - | |
| 2_13 | L2 040-041 | 313 | - | |
| 2_14 | L2 042-044 | 375 | - | |
| 2_15 | L2 045-047 | 350 | - | |
| 2_16 | L2 048-049 | 281 | - | |
| 2_17 | L2 050-052 | 269 | - | |
| 2_18 | L2 053-056 | 263 | - | |
| 2_19 | L2 057-059 | 266 | - | |
| 2_20 | L2 060-063 | 391 | - | |
| 2_21 | L2 064-067 | 364 | - | |
| 2_22 | L2 068-069 | 318 | - | |
| 2_23 | L2 070-078 | 446 | - | |
| 2_24 | L2 079-082 | 313 | - | |
| 2_25 | L2 083-097 | 272 | - | |
| 2_26 | L2 098-106 | 257 | - | |
| o1_0-o1_8 | L1 system text, names, items, menus, conditions, intros, epilogues | 944 | - | |
| o2_0-o2_3 | L2 system text, names, items, menus | 863 | - | |
| o2_6 | L2 victory and defeat conditions, basic tactics, endings 102 and 104 | 239 | - | the other 239 rows are the unused word dictionary of block 101 |
| o2_7 | L2 intros, endings of block 101 | 217 | 055.7.000 | |

Found while playing (0.1.0): L1.000.0.141, shared by both games: the line under the commander pictures began with a stray comma; now "Up to 8 may sortie".

Found while playing (0.1.0): class names of nine letters covered each other in the battle scene, where the screen is 256 pixels wide and two names share 16 cells. All classes and troop types now have at most 8 letters in `short_names.json`; people keep 9.

Found while playing (0.1.1): L2.100.6.001/.002/.005/.006 (rows), 000.0.063, 000.0.070, 000.0.086 (wording, both games), L1.001.7.000 and L2.001/.002/.043/.058.7.000 (conditions shortened to one row each). Checked again against the original.

Movies (0.2.0): 209 subtitles in `work/translation/en/movies.txt`. Accuracy pass against the transcripts of two models and the pictures (changed: S_06 12.1, S_14 32.6 and 44.9, S_15 31.1, S_16 27.8), editorial pass for voices as in `characters.json`, proofreading on the finished frames (OP02 19.9 line break). Doubtful lines are listed in `translation_notes.md`.
