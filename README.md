# Langrisser I & II — translation project

An English translation of **Langrisser I & II** (PlayStation, Masaya, 1997), and the tools it is built with.
Both games on the disc are translated. It supports the original Japanese release, **SLPS-00897**.

## Contribute

The whole script of both games is translated, but no human has proofread it yet, and only part of each game has been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player, and someone who can hear Japanese, are listed under [Status](#status).

## Play it

**[Download the latest release (v0.8.0)](https://github.com/retro-trans/Langrisser-I-and-II/releases/latest)**. It covers:

- All dialogue: 1,374 entries in game I and 12,872 in game II, with the tutorial, the demo and the joke chapters.
- Scenario intros, conditions, epilogues, and the thirteen endings of game II.
- Menus, items, spells, classes, troops, system and memory card messages.
- Text in pictures: phase banners, title menu, staff roll and the title card of the joke chapters.
- English subtitles in all 16 movies with speech, 209 in total. The voices stay in Japanese.
- A proportional English font, so no line had to be cut.

### Apply

The disc has two tracks. The patch changes only track 1; track 2 is the music.

1. Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), choose **Automatic**, and click **Refresh catalog**.
2. Select **track 1** of your Japanese disc, the big BIN. The CUE and a CHD of this two-track disc do not work there.
3. Choose **Latest**, name the new file `Langrisser I & II (English v0.8.0) (Track 1).bin`, and click **Patch**.
4. Put `Langrisser-I-and-II-English-v0.8.0.cue` from the release and your own `Langrisser I & II (Japan) (Track 2).bin` next to it, and open the CUE.

To patch by hand, use Delta Patcher or xdelta3 in place of steps 1 to 3 and keep checksum verification on:

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PlayStation | Original (SLPS-00897) | Track 1 of the Japanese disc as a raw BIN, 673,483,440 bytes | `Langrisser-I-and-II-English-v0.8.0.xdelta` |

```sh
xdelta3 -d -s "Langrisser I & II (Japan) (Track 1).bin" Langrisser-I-and-II-English-v0.8.0.xdelta "Langrisser I & II (English v0.8.0) (Track 1).bin"
```

| Track 1 | Japanese | English v0.8.0 |
| --- | --- | --- |
| SHA-1 | `5477f40953b7051a531ad44239d1fb1ffb191321` | `e866c1f5ad2b0bd2ea11c64651a8fbff96e8b165` |
| SHA-256 | `fa59077594094e9dd562691280bdc2a1ff06b7f4cffad337cd5f21097c7fdedd` | `ba953cb750bd4411a0e2dbb86bfc11028469315d4a406225d9e232d429576f7e` |

Other editions have not been checked.

**Start the patched game from a cold boot.** Emulator save states from the Japanese disc or an older build keep the old program in memory.
Back up your memory card: saves made with the Japanese version have not been tested.

## Check the translation

After the [setup below](#translate-it), these write every dialogue line with its speaker, our English and the Japanese beside it to
`work/source/dump/review/`:

```sh
python tools/scenes.py --en
python tools/review.py
python tools/find.py "goddess of light"      # search the English, with ids and widths
```

The English is stored by its position on the disc. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the games into another language, start with **[docs/translator_guide.md](docs/translator_guide.md)**.

Put both tracks and the `.cue` of your disc in this folder, named `Langrisser I & II (Japan) (Track 1).bin`,
`Langrisser I & II (Japan) (Track 2).bin` and `Langrisser I & II (Japan).cue`. Then:

```sh
python tools/iso_extract.py "Langrisser I & II (Japan) (Track 1).bin" work/source/disc   # extract the disc
python tools/extract_text.py      # export the Japanese text
python tools/restore.py           # put it beside the English
python tools/movie_extract.py     # cut out the movies
python tools/movie_subs.py        # draw the subtitles (about a minute on 8 cores)
#   edit work/translation/en/src/ and import it with tools/tr_add.py
python tools/build.py             # build the disc in work/output
python tools/coverage.py          # read every text back from the disc
python tools/movie_put.py         # check the movies on the disc
python tools/package.py           # make the xdelta patch and prove it
```

With nothing changed, this gives exactly the v0.8.0 disc above.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translator_guide.md](docs/translator_guide.md) | **start here**: how to change lines, codes, room for text |
| [docs/debug_tools.md](docs/debug_tools.md) | every tool, addresses, and shortcuts for testing scenes |
| [docs/translation_notes.md](docs/translation_notes.md) | decisions, unconfirmed staff names, doubtful movie lines |
| [docs/coverage.md](docs/coverage.md) | where text is on the disc, and what is translated |
| [docs/playtest.md](docs/playtest.md) | what has been seen in the game, and what has not |
| [docs/hardware_notes.md](docs/hardware_notes.md) | what could matter on a real console |
| [docs/review_log.md](docs/review_log.md) | record of the review passes |
| [tools/](tools) | extraction, font, build, movie, checking, patch and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation and movie subtitles |
| [work/glossary/](work/glossary) | characters and their voices, names, terms, classes |
| [work/ui/](work/ui) | labelled screenshots and coordinates of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

They were written and tested on Windows with Python 3.11:

```sh
pip install numpy pillow keystone-engine
```

- `movie_extract.py` needs `ffmpeg`. The subtitles use Arial Bold from Windows.
- `lz.dll` and `strv2.dll` are built from `lz.c` and `strv2.c`; the command for `strv2` is in [docs/debug_tools.md](docs/debug_tools.md).
- The tools read your disc image and never change it. The patched copy goes to `work/output`.
- The playtest tools (`play.py`, `route.py`, `preview.py` and others) also need a local DuckStation controller; its path is at the top of
  `play.py`. `mdis.py` needs `capstone`, `test_vwf.py` needs `unicorn`, and the speech recognition tools need `faster-whisper`. You do not need
  any of these to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

This is an unofficial fan translation, not connected to the owners of Langrisser. This repository has no disc image and no Japanese script. You
need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced and then
edited by machine passes. The movies were taken down by speech recognition (Whisper).

The letters of the in-game font were drawn for this project.

## Status

| | |
| --- | --- |
| Translation | complete: all text records, all lettering found in pictures, all 16 movies with speech |
| Human proofreading | not started. The script has had three machine passes: accuracy, editing, proofreading |
| Playtesting | partial, in DuckStation only |

**Played in English:** scenario 1 of game II, won from a new game, and the first turns of scenario 2. Opening turns of 7 scenarios of game I and
more than ten of game II were sampled, along with menus, hiring, battles, magic, saving and loading. The ending of game I and all thirteen
endings of game II were reached with test shortcuts. Every subtitled movie was played to its end in fast forward.

**Not played yet:** most scenarios beyond their opening turns, class changes, treasure messages, and anything on a real console.

**Needs someone who can hear Japanese:** the disc has no script for the movies. Doubtful lines are listed in
[docs/translation_notes.md](docs/translation_notes.md), and the timing has not been checked by ear.

[CHANGELOG.md](CHANGELOG.md) lists every version.
