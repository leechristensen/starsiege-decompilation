# What each version of the sources changed

One file per version and its parent under `src/` (README.md, "Versions"), older first, named
`<older>..<newer>.diff`:

- `1998-11_picanew..darkstar.diff`: picaNew.exe's engine (November 1998, a debug build) against the Tribes branch
  (`src/darkstar`): `g_bitmap.h` and `g_bitmap.cpp` without the bitmap cache's sequence number (a `GFXBitmap` of
  0x50 bytes, `new` and the getters' offsets say so);
- `1999-02_matilda2..darkstar.diff`: matilda2.exe's engine (February 1999) against the Tribes branch: one
  static data member more in `GFXBitmap`, a stand-in for the count g_font.cpp's `.bss` order asks
  (`src/darkstar/README.md`);
- `1999-02_remapart..1999-06_1.003.diff`: RemapArt's engine (February 1999 at the latest) against the
  1.003 game's (June 1999): the four files the remapart version holds, read the other way round;
- `1999-05_textable..1999-06_1.003.diff`: texTable.exe's engine (May 1999, a debug build whose asserts give each
  file's line count) against the 1.003 game's: the twelve files the textable version holds;
- `1999-06_1.003..1999-08_1.004.diff`: 1.003 against 1.004, the 1.003 version's files against the base's.

Each is `bin/ssm versions <older> <newer>` as it prints: a summary (one line per file, `M` changed, `A`
added, `D` removed, with the lines added and removed, then the totals), then a unified diff of each file.
The two versions are compared as their merged trees, as a build compiles them; `src/tools` (a mount) is in
no version and not compared. The headers name each side by version and path (`1999-06_1.003/game/code/x.cpp`)
and, after a tab, the file under `src/` that side reads.

Left out, as the tree's bookkeeping and not the studio's text (`--all` shows them):

- blank lines, among them the pads: where a version dropped lines above an `AssertISV` or a `__LINE__`, blank
  lines stand in their place so the line keeps its number. Both sides' blank lines are taken out before the
  comparison, so the dropped lines show as what they are; the line numbers in the hunks are the files' own,
  and the counts in a hunk's header are of the lines compared (this is a record to read, not a patch);
- the address markers, lines of their own that read `//@ 0xVA`, `//@1004 0xVA` or `//@WRITTEN 0xVA ..`: they
  are ours. A file whose only differences are such lines is not listed (the totals line counts it apart).

What is not left out: our comments (`// 1.004: ..`, a note on what the original's bytes do) where a version's
copy has its own; whitespace inside a line (`-w` leaves it out).

To regenerate after a change to a version's files (`scripts/test_versions.py` fails while they are stale):

    bin/ssm versions --write reference/versions

It writes one file per dated parent and child (a version with no parent, `darkstar`, has none; a dated child of
an undated parent is named older first, `1998-11_picanew..darkstar`) and removes a
`.diff` here that no pair gives. Any other pair, or a part of the tree, on the command line:

    bin/ssm versions                                   # the versions as a tree
    bin/ssm versions 1.003 1.004 --stat                # the summary alone
    bin/ssm versions 1.003 1.004 engine/Dgfx           # a directory (or a file, or a glob: 'game/code/ss*')
    bin/ssm versions remapart 1.004 --names            # the paths that differ, any two versions
