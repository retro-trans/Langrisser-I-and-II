# Debug tools

How to see any text of the build in the running game, and the facts about the game that the tools rely on.
Everything runs with `py -3.11` from the project folder; set `PYTHONIOENCODING=utf-8`. The emulator is the headless DuckStation in
`E:/Emu/DuckStationAI` (`duck.py start "<cue>" --debug`, `stop`, `status`, `act`, `save`, `load`, `debug ...`). It has no window and no sound.
Run one emulator command at a time, and stop the emulator before building.

## Tools

| Tool | Use |
| --- | --- |
| `tools/build.py` | builds the disc image from the original and `work/translation/en`; `--check` only checks the texts; `--ids` shows record ids instead of missing texts |
| `tools/package.py` | makes the xdelta patch, applies it to a clean copy, compares, checks every changed sector |
| `tools/find.py "<text>"` or `<id>` | from a line on the screen to its record: id, lines as shown, pixel widths, limits; `--around n` for the neighbours |
| `tools/coverage.py` | reads every text back out of the built image; lists Japanese that is left, records that differ, files that changed |
| `tools/iso_extract.py`, `tools/extract_text.py`, `tools/restore.py` | set up a fresh clone from your own disc: files, Japanese text, working stores |
| `tools/release.py <retro-trans-tools>` | writes the files of a GitHub release into `work/output/release-v<x>` and checks them; uploads nothing |
| `tools/tr_check.py`, `tools/qa_scan.py` | source files against the store; suspicious wording and names |
| `tools/play.py out.png "<act>" ...` | press buttons, one screenshot per argument, as one sheet |
| `tools/to_title.py [slot]` | from a running boot to the game-select title; saves it (default slot 7) |
| `tools/route.py setup / load / select / jump / clear` | new game to the first setup menu; load screen; built-in scenario select; start scenario n; count the battle as won |
| `tools/turns.py out.png <seconds> [--jump <slot> <n> ...]` | plays dialogue and turns alone and keeps one picture of every new screen |
| `tools/ending.py <slot> <n> out.png` | shows an ending from a state in a battle of the last scenarios: 80-92 = the thirteen of game II (slot 6), 21 = game I (slot 5) |
| `tools/hot.py snap / load <slot>` | hot reload: a state made with an older build gets the current program, font and texts |
| `tools/preview.py out.png <slot> <id> ...` | scene preview: shows any dialogue records in the game's own window |
| `tools/trace.py <slot> "<act>,<act>..." <name or address> ...` | function tracer: which routines a button press reaches, their callers and arguments |
| `tools/events.py <1/2> <block>` | who says which record of a scenario, in script order |
| `tools/ui_doc.py [screen ...]` | labelled pictures of the UI from `work/ui/ui_elements.json` |
| `tools/movie_extract.py [name ...]` | cuts the movies from the original disc into `work/source/movie` (raw sectors, wav, mp4) |
| `tools/movie_listen.py`, `tools/movie_relisten.py <model> name:from-to ...` | speech recognition of whole clips, or of short stretches again |
| `tools/movie_subs.py [name ...]`, `shot <name> <seconds>` | draws the subtitles of `work/translation/en/movies.txt` into the clips; one finished frame as a picture. Run it after changing the texts, then build |
| `tools/movie_put.py [image]` | reads the movies back from the built disc and compares them with the original: sound, headers, checksums, decoder load, letters |
| `tools/strv2.c` | frame decoder and encoder used by them: `gcc -O2 -shared -static -o tools/strv2.dll tools/strv2.c` |
| `tools/fn.py <1/2/S/M> <start> [end]` | disassembly of a routine |

## A line looks wrong: what to do

1. `tools/find.py "part of the line"` gives the record id and the widths.
2. Correct it in `work/translation/en/src/`, import with `tools/tr_add.py <1/2> <file>`.
3. `tools/build.py`, then `tools/preview.py out.png 3 <id>` to see it.

## Addresses

RAM addresses, game I / game II. The programs load at 0x80010000; file offset = address - 0x8000f800.

| Meaning | I | II |
| --- | --- | --- |
| Which program is loaded (0x80010051 = '1' or '2') | 0x80010051 | 0x80010051 |
| draw text / draw text of a group | 0x80015c20 / 0x80015c8c | 0x80015cf8 / 0x80015d64 |
| address of string n of a group | 0x80015b58 | 0x80015c30 |
| text step per frame | 0x80015bd0 | 0x80015ca8 |
| put one letter (replaced by the proportional one) | 0x80016304 | 0x800163dc |
| copy a string | 0x80038940 | 0x800371e0 |
| class name to dialogue font (replaced) | 0x80016a60 | 0x80016b28 |
| outlined menu lettering | 0x8001c248 | 0x8001b770 |
| LoadImage of the system library | 0x80066064 | 0x80064564 |
| section of the loaded scenario | 0x8001eec0 | 0x8001db60 |
| event interpreter; a0 = event | 0x8003f3fc | 0x8003dc60 |
| its read pointer / skip count (from gp) | gp+0xa54 / gp+0xc98 | gp+0x9c4 / gp+0xc10 |
| table of event commands | 0x80079fd4 | 0x8007a424 |
| gp | 0x8007e560 | 0x8007eae8 |
| scenario buffer, 0x7000 bytes | 0x80163a00 | 0x80179c00 |
| font buffer | 0x80170400 | 0x80168000 |
| scenario shown / next (`NUMBER`) | 0x8007f2ac | 0x8007f7ac |
| current scenario | 0x800a8e70 | 0x800a4760 |
| scenario cleared (`CLEAR`) | 0x8007ee88 | 0x8007f380 |
| commanders to place (`COUNT`) | 0x8007ee2c | 0x8007f324 |
| not 0: Sortie does not check the placing (`FREE`) | 0x8007f250 | 0x8007f750 |
| button-code tables / checker | 0x80077df8 / 0x800118fc | 0x800762f8 / 0x80011908 |
| branch after the button code of the load screen (`GATE`) | 0x80034a84 | 0x80033614 |
| status-bar name tables: classes / units | 0x8007a4cc / 0x8007a944 | 0x8007a928 / 0x8007ada0 |

Event commands used by the tools: `02 unit position face ? text` says a line (texts count from 1, record ids from 0), `1d` asks yes/no, `43` offers three choices, `ff` ends the event.

Font buffer (offsets): glyphs from 0; routine 0x10b0; widths and state 0x1500; upload ring 0x1800; shared texts 0x3400-0x6400; text buffer
0x6400-0x6c00. **Do not write to the ring or the text buffer while a window is open.**

## Built into the game

On the load screen (hold every button at least 10 frames):
- Up Down Up Down Left Right Select Circle: music, sound and movie menu. Wait until the list of saves is there. Movies: Left/Right turns the page; page 3 has those of game I.
- Right Down Up Left R1 Square Start Select Triangle Circle, on a "Scenario n" row: scenario select (Up/Down, then Start). `route.py select` opens it.

## Limits

- After loading a state wait 60 frames before the first button press; earlier ones are ignored.
- **Hot reload** does not update pictures that are already in video memory (status letters, menu lettering, staff roll) or text already drawn.
- **Scene preview** uses the speaker and portrait of the event that was due, needs a state just before an event, and spoils the state.
- **`route.py clear`** works in the player phase only. Called while a dialogue or menu is open, it leaves that window on the screen
  through the results and the ending, with later texts showing in it. That is a trace of the test, not a fault of the build.
- **`route.py jump`** gives commanders without experience, so numbers and classes are not those of a normal game.
- A save state brings back its own disc image and memory card. For the original disc make a title state of its own and set `TITLE_SLOT`.

## Save states

| Slot | Place | Made with |
| --- | --- | --- |
| 1 | I, first setup menu | `route.py setup 1 1` |
| 7 | game-select title, any build | `to_title.py` |
| 8 | II, first setup menu | `route.py setup 2 8` |
| 3 | II, scenario 1, turn 1, player phase | from 8 |
| 9 | II, scenario select open | `route.py select 2 9` |
| 6 | II, last scenario, player phase | `route.py jump 9 77`, `turns.py` |
| 4 | II, SAVE after a cleared scenario | `route.py clear` |
| 10 | I, scenario select open | `route.py select 1 10` |
| 2 | I, scenario 1, player phase | from 1, `turns.py` |
| 5 | I, last scenario, player phase | `route.py jump 10 20`, `turns.py` |

Battle data of game II, found with the playtest helper (read only): map cursor x 0x8007f158, y 0x8007f15c; phase 0x8007f6b4 (1 own, 3 allied, 4 enemy);
scenario 0x800a4760; units 0x800b3938, 0x58 bytes each, up to 8 members of 6 bytes (class, ?, flag, HP, x, y), side at +0x3d; move range 0x800a8360, 2 bytes a square.
