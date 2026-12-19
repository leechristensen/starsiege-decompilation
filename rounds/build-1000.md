# Task note: the 1.000 build

The tree builds 1.000 as well (Feb 20 1999, the retail release; Dynamix's own
`reference/exe/Starsiege_1000_dynamix.exe`, 3,442,688 bytes, sha256 `42569d34...a8a298`), byte for byte: 14747
MATCH, 0 open, `file: identical`. Read `AGENTS.md` first: everything there holds, with what follows on top.

## The version

- `bin/ssm --build 1000 CMD ...` is every `ssm` command against 1.000's original. Its state is `builds/1000/state/`,
  its link order `builds/1000/link.order` (derived with `bin/ssm --build 1000 link --derive-order`; the hand lines
  are 1.002's), its scratch its own.
- The build compiles the version `src/1999-02_1.000/`, whose parent is `1999-04_1.002`: whole copies of the files
  whose 1.000 text differs from 1.002's, nothing else. 1.000 has no file 1.002 lacks and lacks none 1.002 has, so
  its `removed` is empty: the mission editor, `move.cpp` and `lsTexTable.cpp` are absent from both, removed by
  1.002 from 1.003's tree. A copy's text is the parent's except for the change itself; a line an assert passes keeps
  its number. Never change a 1.002, 1.003 or 1.004 file for 1.000, and write no version conditional.
- RemapArt's engine snapshot (`src/1999-02_remapart`) hangs off 1.000 since 2026-12-18: older than 1.000, and none
  of the files RemapArt compiles has a 1.000 copy, so its build reads the same text as under 1.002.
- Markers: `//@1000 0xVA` on a line of its own; `//@ 0xVA`, `//@1002` and `//@1004` are other builds' and are not
  touched.

## Where the text came from

An outside contribution to the published repository built 1.000 from one tree with `#if STARSIEGE_VERSION ==
1000` conditionals in 109 files. Its 1.000 text (the conditionals resolved at 1000, against its own 1.003 text) was
taken as deltas onto this tree's 1.003, then merged with 1.002's copies: where 1.002 already made the same change
(Control's two scroll virtuals, the older `ScrollCtrl`, the HUD weapon display, Ted and the Landscape mapper
before their scripting, the key table, `stdlib.asm` without `__ftol`, ...) 1.000 reads 1.002's file, so 56 of the
109 need no copy. Where the two texts said the same thing in other words, 1.002's was kept and the bytes judged it.

## Gates

    bin/ssm --build 1000 scan --check --base START     # 0 open, +0, -0
    bin/ssm --build 1000 link; bin/ssm --build 1000 image     # file: identical

and, for any file another build reads, every other build as README.md lists them (0 open, +0, -0, identical).
A change to a 1.002 file is a change to 1.000 as well, and to RemapArt where it compiles that file.

## What the 1.000 bytes showed

- **The memory manager** (`MDFmem.cpp`, `memory.h`): one reserved chunk of 0xc800000 bytes grown by committing
  more, with first and last headers; 1.002 reserves a chunk per request (`allocChunk`). The assert that fails to
  load `mem.dll` reports line 576.
- **The texture caches**: OpenGL's is one cache of 0x1000 entries with paletted textures (`GL_EXT_paletted_texture`,
  `glColorTableEXT`) and names made when an entry is chosen; Glide's is the older `TextureCache` whose members do
  the TMU work, each TMU a hash table keyed by (bitmap, sequence). `gOGLTx.cpp` defines `isCurrent` and
  `isCurrentLM` after `refreshBitmap`, where 1.003 has them before the constructor. Member names no string gives
  are guesses, and the comments say so.
- **Smaller ones**: no `formatVersionString` (the version string is used as it is); no `regEqual` command (the ids
  after it one lower); the CD track names a 32 by 32 table; no `rendererNameToDisplayText`/`ToIndex` (the lists
  hold the device names); `stricmp` where 1.002 has `strnicmp` in the 3dfx and GDI tests; the server list pinging every server;
  `Shadow::usesAlphaBitmap` not yet there; `ssInputBindList.cpp` reading the engine's DIK table's names.
- **simVolumetric's five frames** again (rounds/build-1002.md): 1.000 wants another gap. Three explicit
  instantiations at the head of the drawing code (`Vector<Box2F>`, `Vector<SimCanvas*>`, `Vector<Point3F>`) give
  it, as ten more stand-in members in `bitstream.h` would; the first touches one unit, so it is the one kept. A
  stand-in, listed in README.md, "What stands in for unknown text".
