# Changelog

## 0.8.0 (2026-12-31)

First public release. The disc is the same, byte for byte, as build 0.2.0; only the version number changed.

- `tools/release.py` prepares the release files: patch, `.cue`, manifest, readme, licenses and checksums.

## 0.2.0 (2026-12-30)

- Movies: all 16 clips with speech (3 of game I, 13 of game II) now have English subtitles, 209 in all, drawn into the picture.
  The sound, the length and every picture without text are the same as on the original disc.
- The opening movies, the ending "S_11" and the short clip "E_J" have no spoken lines, so nothing was added there.
- Repository: README, licenses, translator guide and preview picture added. `tools/restore.py` sets up a fresh clone from your own disc. The
  tools create the folders they need. The build itself did not change.

## 0.1.1 (2026-12-30)

Fixes from a playtest of game II (`docs/playtest.md`).

- Unit demo of game II's title: four captions lost their last row; they now fit.
- Shop: "Elwin cannot be equipped." is now "Elwin cannot equip this."
- Command window: the item icon no longer covers the end of the unit type.
- Status window: "Enemy Infantryunit." is now "Enemy unit: Infantry.", and units that have acted read "Inactive unit: Infantry."
- Scenario intros: in five scenarios the last defeat condition fell onto a page of its own; all conditions are on one page again.

## 0.1.0 (2026-12-30)

First complete English build of both games.

- All dialogue, scenario intros, victory conditions, epilogues and the thirteen endings of game II are translated and reviewed.
- Menus, items, spells, classes, troops, system and memory card messages are in English.
- New proportional font for the text windows; Latin letters for the 8x8 status bar and the outlined menu lettering.
- Redrawn pictures: phase banners, title menu, staff roll, title card of the joke chapters.
- Shared texts are stored once in memory, so the English text fits without cuts.
- Debug tools: hot reload, scenario select, ending viewer, scene preview, function tracer, record finder, coverage scan (`docs/debug_tools.md`).

Known limits: spoken lines in the movies have no subtitles; not tested on a real console (`docs/hardware_notes.md`); some staff names are
unconfirmed readings (`docs/translation_notes.md`).
