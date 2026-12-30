# Playtest record, build 0.1.0

Emulator: DuckStation (headless), fresh boots of the built image unless a save state is named. "Seen" means looked at on the screen;
everything else was only checked by the tools (widths, page lengths, codes, read-back of every record).

## Seen in the game

| Area | Game I | Game II |
| --- | --- | --- |
| Title, Start / Load | yes | yes, both title pictures |
| Prologue with the goddess | yes | yes, with tutorial questions |
| Scenario intro, conditions | 1, 5, 7, 10, 14, 18, 20 | 1, 2, 16, 21, 27, 44, 60, 75-78, joke chapter |
| Hire, equip, buy, sell, deploy, sortie | yes | yes |
| Commands, orders, spell list, magic banner | commands, magic banner | all |
| System menu, conditions, settings | menu | all |
| Dialogue with name plates, battle scenes, status bar | yes | yes |
| Results, save after a scenario | yes | yes |
| Suspend and load from the card | yes | yes, after a reboot |
| Load of a regular save | yes, after a reboot | saved and listed, scenario select opened from it; the load itself not tried |
| Endings | epilogue cards of seven commanders, staff roll, closing picture | all 13: movie, epilogue cards, staff roll, closing picture |
| Game over, back to the title | yes | yes |

## Not seen

- Most scenarios' dialogue on the screen: the tours cover the opening turns of the scenarios above. Their text was reviewed in both languages
  and checked by the tools.
- Level-up with class change, treasure messages, the joke endings of single events.
- The attract demo of game II (blocks 100 and 106).
- A complete play-through. Battles were played for a few turns or counted as won by a tool (`route.py clear`).
- A comparison of loading and saving times with the original disc.
- A real console, other emulators.

## Faults found while playing, all corrected

- The staff roll and the hand-drawn title of the joke chapters were Japanese pictures.
- The status bar label of the opening and ending scenes would have shown wrong letters.
- The line "Up to 8 may sortie" began with a stray comma.
- Class names of nine letters covered each other in the battle scene; classes now have at most eight.
- Test traces that are not faults of the build: windows left open by a forced clear (`docs/debug_tools.md`, Limits); no row of the load
  screen answering while the scenario-select shortcut of `route.py` was still in memory (the tool now takes it back).

# Playtest of 2026-12-30, builds 0.1.0 and 0.1.1

Game II only, from a cold boot with an empty card: tutorial, scenario 1 played and won, scenario 2 played to turn 5 and stopped there on request.
Defects B01-B05 were fixed for 0.1.1. B01, B03, B04 and B05 were seen fixed on the screen in game II; B02, and all of them in game I, were only checked
by the tools. Details, screenshots and routes: `work/playtests/langrisser-20261230-pt1/report.md` (local only).

# Movies, build 0.2.0 (2026-12-30)

Run folder: `work/playtests/langrisser-20261230-movies/` (`movie_<n>.png`: frames of the clips as the game showed them; `watch.py` repeats it).

- All 16 subtitled movies were played from the game's movie menu in fast forward, each to its end and back to the menu. The subtitles are
  readable on bright, dark and flashing pictures and lie inside the picture.
- After a cold boot of the final build, a new game I was started: the prologue movie ran with its subtitles and led on to scenario 1. The first
  30 seconds were watched at normal speed.
- After the clips had been watched, one subtitle of OP02 got a better line break; that clip was encoded again and checked with
  `tools/movie_put.py` and as a picture, not watched again.
- Not checked: the timing against the voices by ear (the emulator is muted; the times come from the speech recognition), and a real console.
