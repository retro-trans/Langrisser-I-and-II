# Real hardware

The patch was tested in an emulator only (DuckStation, software renderer). It has **not** been run on a console. What it changes, and why it should be safe there:

| Change | Why it should hold on a console | Risk |
| --- | --- | --- |
| Text drawing routine (`tools/vwf.py`), 1 KB of MIPS code inside FONT.DAT | only R3000 instructions, load delay slots filled by hand and checked by the build, no unaligned access | the code is data read from disc: a console could run stale instruction-cache lines if other code had run at the same addresses before. Nothing else runs code in the font buffer, and the game programs are started through the system call that clears the cache |
| Font, shared texts and the 2 KB text buffer in the font's own buffer | no memory outside buffers the game already owns is used | none known |
| Texture upload per glyph | one upload per letter as before, from the same 64-entry ring; at most 4 x 14 words instead of 3 x 14 | an English page has more letters, so more uploads in all. The typing speed is tied to them; no delay seen in the emulator |
| Files moved inside the LANG1 and LANG2 areas of the disc | whole Mode 2 Form 1 sectors with correct headers, EDC and ECC; directory entries updated; BGM, voices, movies and the audio track stay where they were | seek times differ slightly |
| LANG2/BG.DAT pictures | same size, same place | none |
| Subtitles in 16 movies | same sectors, same frame rate, sound sectors untouched; each frame keeps its number of sectors, and its decoder data is never larger than the largest frame of the same original movie; frame headers follow the original's rules | many frames now fill their sectors, so the average decoding load is a little higher than before. If a console ever shows a movie stuttering, look here first |
| Memory card titles | same length limits, full-width letters as before | none |

The save routine and the save data were not changed, only the title shown by the console's card manager. Saving, suspending and loading work within
the patched game; loading a save made on the original disc has not been tried.
Emulator save states made with one build do not fit another build; use memory card saves.
