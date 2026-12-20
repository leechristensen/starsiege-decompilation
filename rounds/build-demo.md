# Task note: the demo build

The tree builds the Starsiege demo as well (`V 001.000r`, compiled Mar 26 1999 14:17:08, linked Apr 7 1999;
Dynamix's own `reference/exe/Starsiege_demo_dynamix.exe`, 3,444,736 bytes, sha256 `13fe836b...a9d1`), byte for
byte: 14753 MATCH, 0 open, `file: identical`. Read `AGENTS.md` first: everything there holds, with what follows on
top.

## The version

- `bin/ssm --build demo CMD ...` is every `ssm` command against the demo's original. Its state is
  `builds/demo/state/`, its link order `builds/demo/link.order` (1.000's, then derived with `bin/ssm --build demo
  link --derive-order`; the hand lines are 1.000's), its scratch its own. It is built as Dynamix's own
  (`-DSTARSIEGE_DYNAMIX` for `glLoader.cpp`, the build's `file_flags`) and has no `functions` list.
- The build compiles the version `src/1999-03_demo/`, whose parent is `1999-02_1.000`: whole copies of the 28 files
  whose demo text differs from 1.000's, nothing else, and no `removed`. Never change a 1.000, 1.002, 1.003 or 1.004
  file for the demo, and write no version conditional.
- Markers: none. A `//@demo 0xVA` would be read as the default build's marker (its pattern takes any word after
  `@` that is not a number); the demo needs none, every function is placed by the search.

## Why 1.000 is the parent

The bytes decide. With no file of its own, the demo scanned against 1.000 leaves 140 open, against 1.002 98: it
is closer to 1.002 by functions, because its graphics drivers are 1.002's. By files it is 1.000's: its game,
network, memory manager and server list are 1.000's text, and of the 52 files 1.000 has its own copy of, the demo
reads 1.000's in all but the drivers. Under 1.000 it needs 28 files (12 of them 1.002's text unchanged); under
1.002 it would need its 15 own files and about 28 more to carry 1.000's text back, some 43. The compile date
(between 1.000's Feb 20 and 1.002's Apr 10) fits either; the demo is a branch off 1.000 that took 1.002's drivers
while 1.002 was being made.

## What the demo changes

From 1.002, unchanged (the drivers and what the shadows read): `gOGLSfc.cpp`/`.h`, `gOGLTx.h` (1.003's text, which
1.002 reads), `glidetx.cpp`/`.h`, `glidesfc.cpp`, `gglidedev.cpp`, `gfxPlugin.cpp`, `shellOpenPlugin.cpp`,
`baseShadowRenderImage.cpp`, `simVolumetric.cpp` (1.002's, without 1.000's explicit instantiations: the demo's
`home()` gap is 1.002's), `ssSensorAiModule.cpp`, and `ts_shadow.cpp` with `Shadow::usesAlphaBitmap` (the base's
text; 1.000 lacks it).

From 1.002, with 1.000's text kept in part: `gOGLDev.cpp` (`setResolution` without the gamma save and restore),
`gOGLFn.cpp` (`flushCache`'s fan loop still `glBegin( GL_POLYGON )`), `gOGLTx.cpp` (the cache sizes `{ 2048, 1024,
1024, 512, 16, 4 }`).

The demo's own:
- `dlgMainMenu.cpp`: no multiplayer module; the tutorial button opens the tutorial with no CD (redbook) check;
  `IDGUI_TRAINING` does nothing; single player goes straight to its tab; `onNewContentControl` greys the tutorial
  and multiplayer buttons (`ActiveCtrl::active = false`) and rebuilds the canvas's tab list; the attract mode
  records for 60 s (1.000: 287); 1.002's `IDSMK_DYNAMIX` case (the web site on a click of the Dynamix movie).
- `dlgOptions.cpp`: the chat tab selects no panel (a stand-in, below).
- `esBasePlugin.cpp`: `regOk` reads no registry and sets no trap: it sets `$Version` to `DEMO 1.00` and answers
  `true`.
- `ssHercPlugin.cpp`: no `dataDump` command (its id falls to the default arm).
- `ssRecPlayerDelegate.cpp`: the next recording after 32 s (1.000: 15).
- `ssSPMainDelegate.cpp`: a loaded game's campaign uses the planet inventory and is held to the human campaign's
  first two missions, `ha0` and `ha1` (anything else is sent back to `ha0`).
- `ssHudManager.cpp`: a `HudBitmapCtrl` at the HUD's lower right corner, always drawn, from `dyna_low.bmp` and
  `dyna_high.bmp` (tags 160027 and 160028, `IDBMP_DYNA_LOW`/`HIGH`, added to the base's `ssTags.h`).
- `ssSplashDelegate.cpp`: the 8-bit display warning also turns OpenGL off (`g_oglDisabled = true`).
- `ssCampaignState.cpp`: `findPlanetByName` compares with `stricmp`.
- `buildStamp.h`: `Mar 26 1999`, `14:17:08` (the About box's strings).

## The two stand-ins in C++

- `HercPlugin::consoleCallback`: without `dataDump` the cases map to the original's arms, and the allocation
  differs. `alloc --cut` and `--propose` give `pad@30`: one entry more in the table, one temporary pushed below
  the cut of 31. `alloc --source --target-from-rewrite pad@30` finds no weight-only rewrite; a dead definition at
  the top (`Int32 lines = 1;`, never read: no code) gives MATCH, and so does any dead int, pointer or bool there.
  Which one the studio had is not known.
- `OptionsDelegate::onMessage`: the original keeps an arm for the chat tab that only jumps out. `case
  IDOPT_TAB_CHAT: break;` shares the common break (5 bytes fewer); `selectOptionsTab( IDOPT_PNL_CHAT )` calls;
  `{ DWORD panel = IDOPT_PNL_CHAT; } break;`, a declaring block that emits nothing, gives the arm. The studio's
  text is not known (likely the panel's call taken out and something left).

Both are listed in README.md, "What stands in for unknown text".

## The assembler

`b_blit.asm` (`jnz @@byte_loop`) and `p_rastdc.asm` (`jl @@setupLoopStart`) each have a backward jump of exactly
-128 bytes. The demo has it short (2 bytes); Turbo Assembler 5.2 (ours, and C++Builder 3's TASM32, another build
of 5.2) makes it near (6 bytes) under `/m`, `/m1`, `/m9` and no `/m` alike, as 1.000 and the later releases have
it from the same text: the demo's modules were assembled by another assembler (which one is not known). The demo's copies of the two mounted
files (`src/1999-03_demo/darkstar/Dgfx/code/`) say `short`. For that, `ssm/versions.py` lets a version's copy of
a mounted file replace the mount's (`scripts/test_versions.py`), and `ssm versions` compares it with the mount's.

## Gates

    bin/ssm --build demo scan --check --base START     # 0 open, +0, -0
    bin/ssm --build demo link; bin/ssm --build demo image     # file: identical

and, for any file another build reads, every other build as README.md lists them. A change to a 1.000 file (or
to the 1.002 text 1.000 reads) is a change to the demo as well.
