# Handoff

Written 2026-11-16, updated the same day after the first verification pass. Read `README.md`
first, then `PROCESS.md`.

The dated log below cites files that are not in this repository: the per-round task notes
(`rounds/*-2026-*.md`), the sweeps' outputs (`reference/shapes/sweep-*.tsv`, `.chains/`,
`exhausted.tsv`) and the batch runs' tables (`reference/alloc/*-2026-12-0*.tsv` and `.chains/` but
`solve-source-tables-2026-12-03.json`, a test's fixture; `reference/flow/`; `reference/rounds/`;
`reference/v1004/`; `reference/image/functions-2026-12-09.tsv`) and the notes on where the originals were
searched for (`reference/WEB-SOURCES.md`). They recorded work on functions that
all match now; what they found is in this
file, `lessons/` and `reference/shapes/kinds.tsv`.

## Where this came from

`<starsiege-rebuild>` is the earlier attempt. Its per-function compile was fast, but every
change went through a link, a name-keyed pairing against the linked image, and a multi-hour
"candidate" cycle. This project replaces that with a matcher that decides from object files alone.
The old repository is untouched and is still the place to look for history, notes on individual
functions (`fixes/queue/`), and Borland codegen findings (`docs/agents/borland-pitfalls.md`,
`docs/agents/codegen-idioms.tsv`).

`src/` here is a copy of the old repository's working tree `src/` taken 2026-11-16 (branch
`session/2026-10-27`, near commit `6fe38c6aa`). One file has been changed since:
`src/game/code/ssInitializeServer.cpp` (`SSTimerSet::addObject` now matches; two `//@` markers).
The two trees will drift; nothing syncs them.

This directory is a git repository since 2026-11-16; the first commit is the tree as handed over,
with `state/` committed so each commit shows what it gained or lost.

## State

    functions: 15099 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)   (35 COPY, 645 UNUSED)
    .text: 2908160 of 2908160 bytes are ours (100.00%): functions 2881734, padding 21378, import thunks 1900, section fill 3148
    image (the last link, current): .text 0 and .data 0 bytes differ; as linked .text 0, .data 0; the file is identical
    ssm image: file: identical (3545600 bytes, sha256 7dde1c9cfbdd71839d2b2fdd689b93c01fd8b1ce988c11a837f71ed33a6c185b)

Where the tree gives the original's bytes by text or a setting that is not known to be the studio's: README.md, "What stands in for unknown text".

**2026-12-15: the 1.004 build is its original, byte for byte, from the same tree** (`bin/ssm --build 1004 scan`:
16694 MATCH, 0 open; `link`, `image`: `file: identical (3615232 bytes, sha256 59f6d94e...2e37)`). "2026-12-15:
1.004 closed" below has what the last steps were. Both releases also come out as Dynamix's own with the
`dynamix` config (`scripts/ssm_config.py`; README.md, "Status").

The counts in the dated sections below are those the work was measured with, while the links took six prebuilt
engine libraries: 16522 for 1.003, 16844 for 1.004, 16198 for 1.002, 16117 for 1.000 and 922 for RemapArt with the
copies the work was measured with, 16531, 16694, 16205, 16078 and 921 with the `darkstar-libs-v1` copies this
repository fetched. Since 2026-12-19 no build links a prebuilt engine library or object and both trees count the
same: 15099, 15296, 14775, 14747 and 837 ("2026-12-19: the engine's assembler modules from source").

**2026-12-19: no prebuilt engine library or object is linked.** Every Borland build assembles the engine's `.asm`
modules from `src/darkstar` with TASM 5.2 and BORLAND.MAK's flags, each object the library member it replaces byte
for byte; the fetched `rb*.lib` (`scripts/fetch_libs.py`, gone) and the three `rbobj` objects are gone. The counts
fell where a library member's row stood beside our source's at one address; no address was lost and every image
is still its original.

**2026-12-19: the Starsiege demo is its original too** (`bin/ssm --build demo scan`: 14753 MATCH, 0 open; `link`,
`image`: `file: identical (3444736 bytes, sha256 13fe836b...a9d1)`; README.md, "The demo build"). It is the version
`src/1999-03_demo`, 28 files over 1.000, Dynamix's variant alone; "2026-12-19 (later): the demo" below.

**2026-12-15: the master server, `mstrsvr.exe`, is its original too** (`bin/ssm --build mstrsvr scan`: 53 MATCH, 0
open; `link`, `image`: `file: identical (17920 bytes, sha256 d356d75c...8a6f)`; README.md, "The master server"). Its
sources are the studio's later ones taken back to the binary's revision (`reference/mstrsvr/README.md`); the tool
learned what a second program needs: a build's own link (`link` in `ssm.json`: options, startup object, output name,
the libraries' order; `reference/LINK.md`, "Another program's link"), the runtime imported from its DLL
(cw32mti.lib's names; a variable bcc32 declares imported, COMENT 0xFB flag 1, read through its import address table
slot, not its thunk; `scripts/test_imports.py`), and an import thunk never taken as a library member's address
(cw32mti.lib's `__strchr.ASM` beside the import of the same name). SETARGV2.C is placed by a hand line in its
`link.order`. It links none of the engine libraries, and it is the same build from either variant's config (its
entry in `builds` keeps its own `exe` and an empty `file_flags`).

**2026-12-16: the volume tools, `extract.exe`, `vtList.exe` and `vt.exe`, are their originals** (`--build extract`,
`vtlist`, `vt`: 656, 671 and 840 MATCH, 0 open; `image`: `file: identical`; README.md, "The volume tools"). They
were built by Borland C++ 5.3 (C++Builder 3), not the game's 5.02: a build now names its own compiler tree
(`"compiler": "bcb3"`, the path in the config `scripts/ssm_config.py --bcb3` writes). "2026-12-16: the volume tools" below.

**2026-12-16: `RemapArt.exe`, `InfiniteSpawn.exe` and `BaBuild.exe` are their originals** (`--build remapart`,
`infinitespawn`, `babuild`: 922, 299 and 558 MATCH, 0 open; `image`: `file: identical`; README.md, "RemapArt,
InfiniteSpawn and BaBuild"). "2026-12-16 (later): RemapArt, InfiniteSpawn and BaBuild" below.

**2026-12-16: `zedShape.exe`, `zedBuild.exe`, `zedLight.exe` and `launch.exe` are their originals**
(`--build zedshape`, `zedbuild`, `zedlight`, `launch`: 0 open, `file: identical`; README.md, "zedShape, zedBuild
and zedLight", "Launch"). zedBuild's and zedLight's last 3 and 7 bytes were bcc32's own heap garbage in
`_vector_new_ldtc_`'s destructor mode; the judge sets them aside and the stamp sets them as a kind of their own,
compiler operands ("2026-12-16 (later): compiler operands" below). `RemapSkins.exe` was set aside then and is its
original since ("2026-12-16 (later): the 1998 engine").
"2026-12-16: zedShape, zedBuild, zedLight and Launch" below.

**2026-12-16: `matilda2.exe`, the first Microsoft-built target, is judged** (`--build matilda2`, Visual C++ 6.0;
README.md, "matilda2"): `ssm` reads COFF objects and drives `CL.EXE`, and follows the incremental-link thunks.
Matilda's own sixteen files are all MATCH (450); of the engine it links, 103 functions differ only in an assert's
line number. Not linked. "2026-12-16: matilda2, the first Microsoft target" below.

**2026-12-16: `Zed.exe` is judged** (`--build zed`, Visual C++ 6.0, MFC, debug; README.md, "Zed"): 4718 MATCH, 56
REF, 0 DIFF, 0 LOST, 0 EXTRA. Zed's own files are `<tribes>`'s taken to the binary's revision in seven files
(`reference/tools/README.md`, "Zed"); the REF are calls into the assembler modules the build does not make and
five of `itrbasiclighting.cpp`'s `.bss` order. The tool learned the precompiled header and a file's own flags
(`msvc.pch`, `msvc.file_flags`), and two placements for Microsoft objects. Not linked. "2026-12-16 (later): Zed"
below.

**2026-12-16: `RemapSkins.exe` is its original, and the 1998 engine three versions** (`--build remapskins`: 491
MATCH, 0 open; `image`: `file: identical (82432 bytes, sha256 faa82307...a02b)`; README.md, "RemapSkins"). Its code
is written from the binary; its engine is `src/1998-07_remapskins`, between picaNew's `1998-11_picanew` and
VMerge's `1998-05_vmerge`. picaNew was at 2 open then (libpng frames laid out by heap garbage in bcc32), VMerge at 2
(`GFXFont::getCharInfo` and its library copy; its 1998 `resManager`, `tagDictionary` and `gfxRes` written from the
binary), neither linked identical. "2026-12-16 (later): the 1998 engine" and "VMerge's 1998 resManager" below.
Linked since: picaNew's every differing byte is those two functions' (`png_do_bgr` 4 bytes longer moves what
follows); VMerge's `.data` is the original's but for `resManager.cpp`'s 564 bytes of discarded functions' template
strings, its `.text` 16 bytes (`getCharInfo`) and 48 (two `StreamIO` inlines another module lays out) off.
"2026-12-16 (later): VMerge and picaNew linked" below.

**2026-12-17: `VMerge.exe` is its original** (`--build vmerge`: 534 MATCH, 0 open; `image`: `file: identical
(105472 bytes, sha256 0c52c49e...c039d)`). `getCharInfo` matched from a declaration with its initialiser; the other
two causes are closed by text that gives the bytes and is not the studio's: a stand-in file for an unknown member of
the 1998 Core library (`streamByte.cpp`, a hand line after `base.cpp`), and a reading of `resManager.cpp`'s
discarded functions that calls the `Vector` members its data names, in the data's order. "2026-12-17: VMerge
identical" below says what is evidence and what is not. Both have since been replaced by the code of the game's
first alpha (the first Alpha Tech Release's executable, Feb 1998): `bitstream.cpp` for the stand-in, 16 functions
byte for byte there, and the alpha's resource manager for the reading, 45 functions byte for byte there and
VMerge's `_DATA` to the byte; the file is the same. "2026-12-17 (later): VMerge's stand-in and reading replaced
from the alphas" below.

**2026-12-17: `picaNew.exe` is its original** (`--build picanew`: 563 MATCH, 0 open; `image`: `file: identical
(152576 bytes, sha256 45e3bc3e...152a)`). Its two libpng frames were bcc32 5.3 reading an alignment mask from a
heap byte it never sets; that heap's history follows from the paths of the files bcc32 opens, and with the
compiler's `INCLUDE` named by 33 characters (`studio.borland`, 25) every one of the six such bytes in the program
is the original's, at no other length from 4 to 200. The length is evidence, the directory's name a stand-in.
`reference/BCC32-53-FRAMES.md`; "2026-12-17: picaNew identical" below.

**2026-12-16: the sources are versions** (README.md, "Versions"): `src/1999-08_1.004/` is the complete base,
`src/1999-06_1.003/` the 79 files 1.003 has its own text of; no `#if STARSIEGE_VERSION` is left. Every build is as
it was. "2026-12-16 (later): the sources as versions" below.

**2026-12-16: the tools out of the engine** (README.md, "Versions"): the tools' own files are `src/tools/<tool>/`,
in every build's view as `tools/` (`mounts`); RemapArt's older engine is the version `src/1999-02_remapart`, and
`ENGINE_PRE_1000` is gone; 1.003's empty `gridToTerr.cpp` is a `removed` entry. Every build is as it was.
"2026-12-16 (later): tools out of the engine" below.

**2026-12-16: the Tribes-branch tools compile `src/darkstar`** (README.md, "Versions"): `<tribes>`'s engine, changed
in nine files where the bytes say so (`src/darkstar/README.md`), for zedShape, zedBuild, zedLight (identical as
before) and matilda2 (1644 MATCH, 48 REF, 0 DIFF: every engine function's bytes are the original's; 1648 since
`MFCS42D.LIB`, "2026-12-16 (later): Zed");
`ENGINE_TRIBES` is gone. "2026-12-16 (later): the Tribes branch as src/darkstar" below.

**2026-12-16: 1.002 is a version and builds its original byte for byte** (`--build 1002`: 16198 MATCH, 0 open;
`file: identical (3453952 bytes, sha256 00177f0d...52bc)`; README.md, "The 1.002 build"; `rounds/build-1002.md`).
RemapArt's engine hangs off it. "2026-12-16 (later): 1.002" and "2026-12-16 (later): 1.002's last two" below.

**2026-12-09: the built and linked file is the original, byte for byte.** The last steps that day: two more unit
merges and a generated constructor read from the relocation table's order, the seventeen server settings as one
object `gServerSettings` (`reference/image/README.md`, "The relocation table's order"), and the maintainer's rulings on
the last five functions, each a statement proved necessary and written plainly with a comment above the function:

- `&newGui;` / `&newContent;` first in `InputConfigDelegate::` and `MapViewDelegate::onNewContentControl`, and
  `ssProjectilePointVisibleToLocalView`'s parameter as `const Point3F *point` with `&point;` after the offset: a
  pointer parameter whose address the original takes and drops (`reference/BCC32-ALLOCATOR.md`, "Every address node").
- `Canvas *root; HelpCtrl *hc;`, never used, in `SPMainDelegate::onNewContentControl`'s scramble block (an 8-byte
  home in the original's frame; the names are a guess).
- a bare `manager;` before the append in `registerOrReplaceEntry`.

These five are the only exceptions to the 2026-11-25 rule against statements that exist for the bytes alone.

**Open, by the maintainer's ruling of 2026-12-09:** the stamp (`ssm/stamp.py`: 299 fields, 40,075 bytes set from the
original after the link: 41 time stamps and the bytes ilink32 leaves holding its buffers' contents) "stands for now",
to be REVISITED once it is known whether the final image runs.

**The built exe runs (2026-12-09, wine 8.0, Xvfb, Mesa's software GL; `scripts/run_exe.py`).** Three images went
through one scripted scenario in a private copy of the game: the original, our stamped link (the same bytes: `cmp`),
and our `--no-stamp` link, the image as ilink32 writes it (6,578 bytes differ from the original, all inside the
stamped fields). The scenario: start, intro, `exec("server.cs")` with the training1 mission from the telnet console,
the client connected to that server (the waiting room), JOIN GAME clicked, the mission's world rendered (a free
camera over the terrain with the editor panel, as the original does in this setup), then `listObjects()` on server
and client. Result for both of ours against the original: the process alive at the end, no access violation in
wine's log, the console transcript identical (190 lines, both object lists), and every screenshot identical pixel
for pixel (waiting room, world). A control (the old project's `rebuilt.exe`) fails the same comparison. So the
stamp is not needed for the image to run; it is needed only for the file to be the original byte for byte. Whether
it stays is the maintainer's call. NOT covered by this run: sound (a null ALSA device), a herc spawned and driven,
combat, the campaign and its scripts, the shell's other screens, the mission editor's tools, Glide and Direct3D,
network play between two machines, real Windows. Two faults seen are the ORIGINAL's own in this environment, not
ours: without a wine virtual desktop it faults in `SimCanvas::surfaceChanged` (no surface on a bare X root), and
with `-s prefs.cs` in `SimWinConsolePlugin::endFrame`.

As handed over it read 13623 MATCH, 230 REF, 1080 LOST, 72.98%. No source changed since. 130
functions went from MATCH to REF as the matcher learned to check three things it did not (see
"What MATCH did not cover"); of the 1,080 LOST, 297 are now EXTRA and about 80 are DIFF with an
address found by resemblance or from a calling function. Every EXTRA function has since been removed
from `src/` or folded into its callers (below), and the first agent pilot added 37 matched
addresses.

## Removing the EXTRA functions (2026-11-17)

No function is EXTRA now. No matched address regressed at any step, and the matched byte count
did not change.
- 247 were deleted by script (commit `3258ad0`, about 7,100 lines in 52 files), and 19 more that
  became EXTRA once `PlayerManager.cpp`'s boundaries were exact.
- The old project's link-pull mechanism went as a whole: about 40 one-byte `ss_force_*` stubs,
  their declarations, their calls from `main.cpp` and the pull pointers in `ssJoinEvents.cpp`.
  The original has none of it, and this project links nothing yet.
- About 20 were removed by hand: engine functions of classes the image lacks, six `operator new`
  adapters and their declarations in eleven headers, two persistent-tag registrations.
- Five helpers were folded into their callers: `ssBeamSetSortValue`, `ssDamageNodeNameForKind`,
  `ssRunEndMission`, `ssConsoleEndMission`, and the shared body of `ssSSSetEnabledStateA`/`B`,
  which the original emits twice (each is now 95 bytes, the original's size, and DIFF at its
  address). Two callers score lower after the fold, because the helper happened to steer
  registers: `ESBeam::buildLitRenderImage` 318 to 290 of 511, `Damage::linkShapeNode` 60 to 57 of
  82. In both the original has no call where the helper was.
- Three kinds of row are no longer called EXTRA, because there is no function to delete:
  `_STCON0_`/`_STDES0_` (compiler-generated from the file's statics with constructors), an
  out-of-line copy of a header inline, and a function with no room that something still refers
  to (`PlayerManager::setCdAudioCycle`). They are LOST with that reason attached.

Measured before exact boundaries were added, by origin of the matched bytes: game source 21.2%,
engine source 47.8%, prebuilt libraries and Borland runtime 2.9%. Game layer
`0x410000-0x4b0000`: 38.5% matched. `state/gaps.tsv` lists the 1,033 uncovered ranges.

Timings on this machine (8 cores): one file 1.0 s; scan with nothing to compile 16 s when written,
27 s now (lining up DIFF callers runs `objdump` a few hundred times); everything from scratch
about 90 s.

## What has been verified, and how

- **Against the old project's table** (`scripts/xval_old_pairs.py`): where the old table says
  bytes-identical, `ssm` says MATCH at the same original address for 11,359 functions, REF for 107,
  DIFF for 17, and has no unit there for 553.
- **Wrong callees are caught**: `ssSSFindEntryById` is byte-identical to a thunk at `0x0047c674`
  whose original calls `Timer::reset`; it reports REF, not MATCH.
- **Line records (`-y`) do not change code**: 665 of 666 objects equal the old production objects.
  The exception is `main.cpp`; cause not investigated.
- **Debug records (`-v -vi`) change code in 3 files** (`PlayerManager`, `simVolumetric`,
  `toolPlugin`), so the twin's function list is carried over by its fixups, with the plain object's
  line records settling a boundary where the code changed length (`bcc._carry`). Every file has
  exact boundaries since 2026-11-17; which three files differ changes with the headers.
- **The loop works on a real function**: `SSTimerSet::addObject`, 5 of 24 instructions to MATCH in
  two edits.
- **The 269 functions `ssm` calls MATCH and the old table calls differing**: every one opened,
  one explained row each in `scripts/xval_269.tsv` (`scripts/xval_269.py` regenerates it; 267 rows
  now, two functions have since gone to REF under the data check). Each row was disassembled on
  both sides: 26,285 original instructions, and in 249 rows every one is reproduced. The other 18
  rows (15 functions) differ in 1 to 9 instructions, and every one of those is an operand into the
  file's own `_DATA`/`_BSS`: the function is consistent with itself, but implies a different base
  for the file's data than most of the file does. The code is the original's; the operand bytes
  will not be until the file's data layout is (open work 4). The rows were also compared with the
  old project's linked image `build/pin/rebuilt-preadopt-n9.exe`, the one its table was scored
  on. None is a false MATCH in the bytes:
  - 72 UNKNOWN rows (fewer functions; one function can carry several rows): "site anchor" rows
    for trace points, never a function comparison. For 66 the old image at the row's rebuilt
    address equals the original outside operands; the other 6 give a mid-function site or another
    function's start as the rebuilt address, so there is nothing to compare from there, and the
    function `ssm` matched is in the old image by content.
  - 148 STRUCTURAL with no byte score: never compared. 138 are statics (`static:<file>` in the
    table), which the old link map cannot locate; all 138 are in the old image by content. The
    other 10: four 6-byte runtime stubs, six whose source changed after the image was linked.
  - 25 STRUCTURAL and 13 ALIGNED with a byte score (D2 to D104): the old tool's own `s0.compare`
    was rerun on all 38 and gives the same scores today. Every byte it counts (68 sites) is a
    relocated address used as the immediate of an `add` or `sub` (`add eax, offset table`) or, in
    one row, a call inside a jump-table region. Its header says immediates of arithmetic are never
    masked, so these are that tool's blind spot, not differences. Five of the ALIGNED are Borland
    runtime members, which cannot differ from themselves.
  - 11 DIFFERS: ten had their source fixed after the n9 image was linked (the commits say "Match
    ..."). The eleventh, 0x006b4628, was paired by the old table with a different function
    (`ssAiEvaluateNetworkNodes`); `BayesNet::EvaluateNetwork` is what matches there.
- **References, through a real link**: for every MATCH function found in that linked image, each
  call and data operand was resolved by the linker and compared with the old table's pairing of
  original and rebuilt addresses. 54,518 references checked, 666 disagree. All but 6 are calls to
  `Vector<T>::resize` instantiations that match at one original address, 0x00402830 (below); the
  other 6 look like the same thing and were not all opened.
- **Mutation test** (`scripts/mutate.py`): 341 mutants that compile and change the function's
  object code (138 constants, 82 swapped callees, 121 reordered statements; two seeds). 340 left
  MATCH. The survivor changed a string literal, which nothing checked. After the fix below, 24 of
  24 string mutants that reach the object drop to REF (16 more sat in assert messages the release
  build compiles out). No mutant stayed MATCH under `ssm tu` that dropped under `ssm scan`.
  Rerun on the final tool (seeds 7 and 8, all four kinds): 220 and 212 effective mutants, none
  stays MATCH under `scan` or `tu`. A string mutant counts when the function refers to the changed
  literal; a literal passed to an empty inline (`CheckBounds` in `ts_shape.cpp`) is in the file's
  data but no code refers to it, so no function verdict can see it (data comparison, open work 4).
  The first of those runs showed a broken copy of a matched function reported as EXTRA
  (`mungeOutsideBits` in `itrportal.cpp`, whose twin in `interiorPlugin.cpp` keeps the address
  matched). A function that resembles code in the image is now DIFF at that code, never EXTRA.
  Two later runs found two more real holes, both fixed (below): a swapped call between two
  functions of one file, and an index changed on an uninitialised static. On the final matcher,
  seeds 10 and 11: 238 and 222 effective mutants, none stays MATCH and none becomes EXTRA.

## The first agent pilot (2026-11-17)

Three workers, each in its own worktree on one file, working only from `AGENTS.md` and
`PROCESS.md`, 45 minutes allowed, no Ghidra (the daemon was down).

| file | open before | moved to MATCH | minutes used | left |
|---|---|---|---|---|
| `engine/Dgfx/code/gOGLTx` (mostly REF) | 9 | 9 | 14 | 0 |
| `game/code/esNavMarker` (small DIFFs) | 8 | 6 | 24 | 2 DIFF at 253/258 and 52/53 |
| `game/code/ssWeaponArray` (mixed) | 24 attempted | 15 | 30 | 2 improved, 7 no gain |

- **Throughput**: 30 functions matched in 69 worker-minutes, about 26 per worker-hour, including
  14 minutes spent waiting for three concurrent first scans (4.5 minutes each instead of 90 s).
  All three stopped early because
  they had no untested idea left, not because time ran out: what remains in those files is
  register choice, and the rate on that will be far lower.
- **Merged result**, checked independently of the workers' reports: +37 addresses matched, none
  regressed, +10,424 matched bytes. Every DIFF function was scored (original instructions
  reproduced) before and after: 8 better, 1 worse by one instruction (`WeaponArray::inspectRead`,
  which its worker reported).
- **Does it read as human code**: yes, and better than before. The matches came from replacing
  hand-expanded field arithmetic, view casts and wrapper structs with the engine's own inlines and
  real types. Across the pilot's diff 16 `void *` uses and 3 unions went away and none was added.
  Judgement calls the workers flagged themselves, for review: an unused `const int maxTexUnit` in
  the inline `setTexUnit` (matches; name and use are a guess), two inline setters inferred from
  codegen alone (`Projectile::setDamageScale`, `Weapon::setAmmoCount`), and one cast
  (`*(const Point3F *) descriptor->positionOffset`) where retyping a field was left undone.
- **What the brief lacked** is now in `AGENTS.md` ("What usually works", "Scope"). The tool gaps
  all three hit are fixed: `ssm data` shows original data, `ssm scan --base HEAD` compares with
  the committed state instead of the last scan, `ssm next` no longer lists members of the prebuilt
  libraries as source work.
- **Not fixed, from their reports**: see open work 3.

## The second agent pilot (2026-11-17, Opus workers)

Same brief and setup as the first, changed in three ways: the workers ran on Opus, the files were
picked for having many DIFFs rather than near misses (mean instructions reproduced 42%, 68%, 71%),
and 90 minutes were allowed. No Ghidra again.

| file | open before | moved to MATCH | minutes used | left |
|---|---|---|---|---|
| `game/code/ssCameraOrbit` | 10 DIFF | 9 | 31 | constructor, 129 to 217 of 292 |
| `game/code/ssShippedProjectile` | 15 DIFF, 1 REF, 3 LOST | 16, plus 1 new function | 48 | 1 DIFF at 338/345, 2 new constructors at 66/71 and 69/74 |
| `game/code/ssSubsysSensor` | 20 DIFF, 1 REF, 3 LOST | 12, plus 1 in another file | 61 | 3 DIFF, improved; 7 forwarders deleted |

- **Merged result**, checked independently: +39 addresses matched, none regressed, +21,016 matched
  bytes (71.00% to 71.72%). Of the DIFF functions still DIFF, 20 score better and 3 worse.
- **Throughput**: 39 addresses in 140 worker-minutes, 17 per worker-hour. Per function that is below the first pilot's 26 per hour, but the functions were
  larger and further off: matched bytes per worker-hour are the same, about 9,000 in both rounds.
  Functions at 1 of N, 22 of 186 and 210 of 467 reached MATCH. All three workers again stopped
  early, with only register allocation left.
- **What the matches came from**: the same as before (engine inlines, real types), plus three new
  kinds. Forwarders that are not functions were deleted and their callers call the real function.
  Missing code was written (a missile loop, a constructor pair, a setter). Real logic errors were
  fixed (`Projectile::unpackMovementUpdate` did not add the correction to the position and
  cleared the wrong flag). 24 `void *` uses and 3 `volatile` went; none was added.
- **A side effect, fixed**: adding a member to `ssVehicleShipped.h` made the debug twin of
  `PlayerManager.cpp` differ from the plain compile, so its boundaries fell back to inferred. The
  two objects differed in 17 bytes of one function: debug flags keep a dead 12-byte local, so the
  frame size and the stack offsets after it change and nothing moves. `bcc._shape` now asks for
  equal section lengths and fixups, not equal bytes. `PlayerManager` and `toolPlugin` have exact
  boundaries again (only `simVolumetric` does not); two "matched addresses" in `toolPlugin` that
  were tail pieces of an inferred split, not function starts, went away with no byte lost.
- **Judgement calls flagged by the workers, for review**: `SimGui::HudManager::get()` and
  `setViewportFlags(bool, bool)` as static members (names invented; nine files changed);
  `BitStream::writeNormalVector` defined in `bitstream.cpp` (it was declared and never defined, and
  its address is in that file's range); two globals moved into `ssShippedProjectile.cpp` to give
  its data the original's order, and `#include <simTerrain.h>` put first for the string pool;
  six `projectile.h` fields retyped `bool`; `SSControlAxisMode::operator=` written by hand;
  `ground = ground + 1.0f` and `isLocallyOwned() == false` kept because the plainer form differs;
  one statement order found by trying all 24.
- **Acted on**: `AGENTS.md` has the new source-shape rules and the forwarder and missing-function
  rules. Its commit step said `scan --check`, which writes no state, so two workers committed stale
  `state/` once; it now says `scan --base HEAD`. `ssm target` and `ssm data` accept a hex size.
- **Not acted on**: workers share one scratchpad directory and one overwrote another's script;
  `ssm diff NAME --at` with an ambiguous name compares every candidate at that address; the "N of
  M" problems already listed under open work 3.

## How to run a round

Changed on 2026-11-17 after reading the traces of the first 24 workers (about 6,000 tool calls).
What they showed: 11 of 24 workers wrote their own variant-testing harness and 60 scratch scripts
re-implemented a layout-blind diff; 908 source edits went through inline scripts against 64
through the Edit tool, which caused most of the 87 harness refusals; a first scan cost 4.5 to 9
minutes per worker; there was one full scan per commit (290 in all); seven reports presented the
same lesson as new; every worker stopped at 30 to 60 of its 90 minutes with "register allocation
left", and nothing went back to those functions. What exists now, in answer:

- **Tool**: `ssm try` (variants, combinations, statement orders, scored from copies), `ssm diff
  --layout / --arms / --arm N / --summary / --hunks N`, `ssm scan --quick` (the changed files only,
  2 s), a content-keyed object cache that a new worktree seeds from the main checkout (first scan
  26 s), `ssm lesson` (an inbox all checkouts on the machine share). The source is LF throughout.
- **Brief**: `AGENTS.md` (the loop and the ten rules that pay most), `lessons/` (everything else,
  by topic, keyed by what the diff shows), `rounds/brief.md` (the task note; fill in FILE or JOB).

**The check round (7), two workers, against the mean of the earlier 24**: tool calls 103 and 200
(257); inline-script edits of source 4 and 10 (40); harness refusals 1 and 2 (3.6); full scans 2
and 2 (12); minutes to the first compile 0.8 and 0.0 (5.8); tool output read 186k and 190k
characters (403k); `ssm try` used 16 and 74 times, own scripts
run 0 and 2 (40). The file worker matched all 5 open functions in 9 minutes. The second pass
matched 5 of 8 functions that had been given up as "register allocation only"; in each the cause
was a source shape. Two workers are not a measurement, and the file may have been an easy one.
What the round showed is still wrong: both workers used the session's scratch directory, not a
directory in the checkout (the brief now says so); neither used `ssm scan --quick` (they committed
source and ran one full scan at the end, which is the saving that mattered); every `ssm diff` was
still piped through `head` or `sed`; the second pass still copied source files aside 21 times to
generate variants by script, so `ssm try` wants a way to generate variants from alternatives per
position (a grid), not only pairs and permutations.

Changed after the check round: `ssm try` has a grid (`--alt`, or `||||` in a variants file) and
`--within`; `ssm diff` prints six hunks unless asked for more; `ssm scan --quick` is out of the
worker brief (it stays for merges and header changes); the brief makes "register allocation" a
claim that needs a `ssm try` run behind it; second passes go from every third assignment to every
other. **Not yet measured**: whether the process or the file made the check round fast. The next
round should give the file slot something of known difficulty (a file whose functions an earlier
worker left far from matching, such as `ssBeam` after the helper fold, or `ssVehicleShipped`), and
its trace should be compared on the same measures as above.

**Round 8, the second check.** The file slot got `ssBeam`, picked for difficulty (7 DIFF at a mean
of 66% reproduced, one at 290 of 511): all 7 matched, plus 2 in `ssBeamRenderImage`, in 15
minutes. The second pass matched 6 of 9 listed functions and 2 more elsewhere from
the same causes; for 5 of the 9 the earlier "register" conclusion was wrong. Over both check
rounds that is 11 of 17 functions recovered. Traces: the grid was used (`--alt` 9 and 37 times,
`--within` 29); piped diffs fell from 82% of calls to 17% and 58%; the file worker made no
inline-script edit, no copy of a source file and no refused command. Not fixed: the second-pass
worker prefixed 210 commands with `cd <worktree>;` (the cause of its 2 refusals), ran 13 scripts of
its own and 7 full scans. The task note now puts the no-`cd` rule in its first step.
A technique worth keeping from that worker: the **probe**. When two registers are swapped, add
`(void) x;` for one of the variables; if that matches, the original uses `x` once more, and the job
is to find the natural use (it found a member function that way).

**After round 8** the tool gained `ssm sweep` (one rewrite, from `lessons/rules.tsv` or given as
REGEX REPL, tried at every site in every function that does not match yet), `ssm try --each` (the
same within one function) and `ssm try --probe` (`(void) x;` per variable). Workers now commit
`src/` only; `state/` is written at the merge. `scripts/trace.py ID ...` prints the
trace comparison; run it after every round. A PreToolUse hook (`.claude/settings.json`, which git
ignores, calling `rounds/no_cd_hook.py`) refuses a command that starts by `cd`-ing into a worktree.

The first sweep of the five starting rules: 720 sites tried in about 16 minutes, 19 rewrites kept,
13 DIFF functions better by 280 instructions in all (`Tank::unpackUpdate` 298 to 413 of 657,
`SimStarField::render` 381 to 448 of 675), none worse, no address regressed, none reached MATCH.
**The first version of `--apply` was wrong**: it wrote every site that helped alone, by the
layout-blind score, and 93 rewrites together left 8 functions worse by 654 instructions against
215 gained (73 "gains" sat in one 47 KB function). It was caught by re-scoring every DIFF function
and reverted. `--apply` now adds rewrites one at a time, best first, on top of those kept, and
keeps one only if its function scores no lower both ways. Keep the re-score as the check on any
bulk change: the address gate does not see a DIFF function getting worse (open work 3).
A sweep rule is worth adding whenever a worker reports a rewrite that is mechanical; the rule set
is small because regexes over C++ are crude, and that is the limit of this approach.

**Round 9.** File slot `ssVehicleShipped`: 6 of 11 open functions matched in 38 minutes, two more in
other files, persistence split into `ssVehiclePersist.cpp`; 3 DIFF left, each better. Second pass:
6 of 10 matched, 3 improved, in 32 minutes; the earlier conclusion was wrong for 6. Over three
second passes, 17 of 27 given-up functions matched. Every DIFF function was re-scored: 6 better by
196 instructions, none worse. Traces: no `cd` prefix in either (210 the round before; the hook
never had to fire), 6 and 2 scans, `--each` 8 and 1, `--probe` 4 and 1, `ssm sweep` unused by
workers (it is the coordinator's). Still there: the file worker edited source by inline script 28
times and never used the Edit tool; the second-pass worker ran 26 scripts of its own and copied
source aside 15 times, all for structural rewrites of a function that no substitution expresses
(vertex blocks to `v.set(...)`, moved declarations). Wanted next: `ssm try --with ALTFILE`, scoring
a whole alternative version of the file. A lesson recorded as fact was wrong (unused locals and
stack slots; corrected in `lessons/registers.md`): lessons are workers' conclusions, and a later
function can overturn one. Two rules from the round were swept (25 sites): no site helped.
Second passes need not be a separate kind of assignment any more: assign files by open bytes
whether or not they were worked before; the `// OPEN:` lines carry the notes.

**From round 10 the workers are Sonnet** (the maintainer's choice) and the loop is: merge, evaluate
(`rounds/merge.sh` re-scores every DIFF function and prints the trace column), make an improvement
only if the evaluation shows it is needed, close the round (`rounds/close.sh`), launch the next.
Sonnet workers so far: 14 to 33 minutes a file, about half the open
functions of a file matched, no function elsewhere made worse; they split and merge files to the
original's modules unprompted. Reviewed and not acted on: they still edit source by inline script
(the harm, refusals, is gone); three "rule candidates" that are not mechanical. Acted on:
`ssm data FILE` (workers were loading the tool's modules to dump their own object's data).
Open observations: workers skip the probe/permutation rule about one time in two; a probe that
hits (`(void) x;` gives MATCH) without a natural form has now happened three times
(`applyDamageMaterialOverride`, `ssAiComputeBearingToTarget`, `isVehicleDefAvailable`) and the
natural form is not known. For review: `updateVehicleStatsDisplay` matches with an assignment
inside a `min()` argument, which reads as a contortion.

**Rounds 12 and 13 (Sonnet).** ssCameraFly + ssTankLoco: +2, with large functions much closer
(`SimCameraFly` constructor 447 to 582 of 584). ssTriggerCommand again: +1. simGuiPersTags: see
below. Two findings changed the procedure. First, Sonnet workers stop on budget, not on ideas
(one said so: 35 minutes, untried ideas listed), so an assignment is now about five
functions, largest first, and a 9-function file is two assignments. Second, the "dead use"
signature keeps coming back: a function that matches only with a throwaway `(void) x;` at some
point, or with a declaration order that changes what the code does (`ssPostLoadoutActionEvents`,
`Vehicle::inspectWrite`, `colCollisionImpulse`, and the three listed earlier). **It is not the
compiler flags**: `scripts/flags.py` compiled `ssTriggerCommand.cpp` under 29 variants (-O1, -Od,
-Ox, -Oa, -Oi, -Z, -r-, -rd, -Os, -Ot, -3/-4/-6, -K, -b-, -d, -k, ...) and none matched one more
function or reproduced one more instruction than the flags in `ssm.json`; several are no-ops and
the rest are far worse. It is not asserts either (`AssertFatal` expands to `{}` in this build).
The best remaining guess is a call to an inline that is empty in the release build (a debug print
or trace taking the variable), which would count as a use and emit nothing; untested.

**Assignment by function size (from round 14).** At 79.94% the unmatched 583 KB is: DIFF 518 KB
in about 800 functions, LOST 91 KB, no source 72 KB under 1,362 starts (194 of them next to
`ssShellControls`, 96 next to `simGuiPersTags`, 59 next to `ssGuiCtrlSmall`), REF 56 KB. The 50
largest DIFF functions hold 209 KB (7.2% of the image) and the 150 largest 326 KB. File rounds had
drifted to small leftovers, at one to three addresses and under 0.1% each, so a worker now gets
two or three of the largest DIFF functions, whichever files they are in (list them with
`awk -F'\t' '$2=="DIFF"' state/functions.tsv | sort -t$'\t' -k3 -rn`). A structural lead waiting:
the four `GuiVehCustController` members at the end of `simGuiPersTags.cpp` (0x004f2978 to
0x004f3234) belong in `ssShellControls.cpp` between `updateVehicleStatsDisplay` and `onPreRender`;
moving them should turn `onMessage` (944 instructions, all equal) from REF to MATCH.

**Rounds 14 to 17 (Sonnet).** Assigning the largest DIFF functions paid at once where the function
had a plain error (`SimGuiConsolePlugin::handleInput`, `MissionPlugin::consoleCallback`,
`HudMtrWeapDisplay::onRender` and `GuiVehCustController::onMessage` matched: 80.37%), and then
ran into file layout: `Vehicle::explode` had 918 of 919 instructions and was REF because its
strings sat 0x400 bytes early. The cause is that our files are not the original's modules, so the
scan now writes `state/data.tsv` (where each file's data sits in the original), `ssm data FILE`
names the other files claiming the same data, and `scripts/modules.py` lists the groups (23 when
written). Done since: the Vehicle module (`ssVehicleModule.cpp`, code 0x004685a4 to 0x0047b758,
data from 0x006d9284, all 51 references on one base), `PlayerManager.cpp` with two files merged in
(252 references on one base; the 8 EXTRA helpers moved to the excluded harness or deleted),
`ssVehCustController.cpp`. A module's text also holds functions from other files of ours whose
strings sit in its pool; they have to come too. Module work fixes layout and gains few addresses
at once (1 or 2 a run); it is what lets the functions in it reach MATCH afterwards. One matcher
change came out of it: in the data check a string item ends at its NUL (three or more printable
bytes), since what follows in the pool is another literal; it changed one verdict in the tree.
For review, forms committed to make a pool come out right: `"\0"` for an empty string where the
original has two NULs, an unused `const char *unusedEmpty = "";`, and never-read locals in
`isVehicleDefAvailable` (`campaignOnlyCopy`), `ssAiComputeBearingToTarget`,
`ssAiComputeDistanceToContainerBounds`, `Vehicle::unpackUpdate` and `WaitRoomDelegate::load`.

**Rounds 18 to 24 (Sonnet), 80.79% to 81.48%.** What moved things:
- `PlayerManager::processEvent` (6.8 KB) matched once a `volatile` local was removed: one
  `volatile` in a function reverses the argument load order of every call in it. The old project
  used it to force spills; `bin/ssm sweep no-volatile` finds the uses left. Where the spill is
  needed, `(void) &x;` on the locals reproduces it without the side effect (two uses, for review).
- Files brought to the original's modules: `ssHercPlugin.cpp` split from `ssSquadOrder.cpp`,
  `ssServerCommands.cpp` reduced to the `ESBasePlugin` module (two files merged in, seven
  functions moved out), four shell-delegate modules. `scripts/modules.py` also lists the files
  that have another module's pool start (`.sae .dtb .dtf`) inside their data; its count is an
  upper bound.
- The two big callbacks: `HercPlugin::consoleCallback` at 4182 of 4286 layout-blind, 40 of 46 arms
  equal apart from layout; `ESBasePlugin::consoleCallback` frame now equal to the original's
  (wrong array sizes: 256 for 64, 64 for 12), 10377 of 12765 exact, 7 of 165 arms differ, three of
  them only in a call to the original's 0x0042488c.
- Large functions matched outright: `Flyer::unpackUpdate`, `TSControl::setupCamera`,
  `HostDelegate::buildHostScreenControls` (one declaration moved, found by `--permute`).
- `scripts/near.py` lists DIFF functions that differ in layout only or by at most three
  instructions (34 and 82 functions when written; the list is noisy, a third are not frame
  problems); one pass over it matched 6.
The dead-use form is settled as `(void) x;` with a comment, which the tree handed over already
has in fifteen places; never-read local copies committed before that are listed above for review.
Workers also introduce small static inlines to reproduce a by-value parameter copy (four in
`ssPartDestruction.cpp`, `Flyer::decodeAimPitch`/`Yaw`, `ChatPlugin::postEventTo`): names invented.

**The shipped image was built with debug records (`-v -vi`), found in round 25.** Four functions
of `simVolumetric.cpp` had every instruction right and a frame exactly 100 bytes short. Under
`-v -vi` an inline that yields a `BitSet16` temporary reserves a 100-byte area nothing reads;
Tribes' own makefile (`darkstar/makes/BORLAND.MAK`) has `-v`, and its release object of the same
file has the larger frame. So `-v -vi` is now in `ssm.json`'s flags for every file: the whole tree
gives the same verdicts except +1 in `toolPlugin` and +3 in `simVolumetric`, and nothing regressed.
This is the reason three files' "debug twin" differed from the plain compile all along: the twin
was the right object. With the flags in, an object carries its own function list, so `bcc` no
longer compiles a twin (`_own_procs`): a full rebuild is 40 s instead of 73 s, `ssm tu` 1.1 s.
The earlier flag test (`scripts/flags.py`, 29 variants) had not included `-v`; it does now.
A worker had matched `drawCube` with 25 unused `float` locals standing in for that area; that was
not kept, and the function is now 689 of 696 from the real cause.

**Rounds 25 to 31 (Sonnet), 81.65% to about 82.4%.** The near-miss lists (`scripts/near.py`, from
`scripts/score.py`: layout only, within 3, 4 to 10, 11 to 25 instructions short with layout
ignored) were the most productive assignment so far: three runs matched 28, 13 and 24 functions.
Almost none were register problems. The causes were wrong constants and strings, logic that
differed (a field from the wrong object, an extra store or event arm, a missing early return, a
null check the original lacks), assert line numbers, `switch` bodies out of order, members typed
`float[3]` that are `Point3F`, view structs in place of the real class, and helpers in place of
engine inlines. The 11-to-25 band gave 2 of a dozen tried; its largest entries are functions
already worked two or three times. A second measure then set the order of work: 77 files with open
functions had never been edited (61 KB open), against 352 KB open in files already worked; first
passes match about half of what is open, so those files go first (two batches so far).
Settled by test, so nobody repeats it: no form of `ShapeInstance::getNode` or the vectors'
`operator[]` gives the `shl; add` node address without regressing matched functions (up to 27
addresses); in a `ShapeInstance`-derived member the fix is to index `fNodeInstanceList` directly.
An inline getter that returns by value must be `const` for its temporary's slot to land right.
Waiting: unions pairing a float with its bits in shared headers (`turret.h`, `herc.h`,
`ssVehicleShipped.h`, `ssSubsystemRecords.h`); `ssDynamicDataCollections.cpp` is two original
modules (ScanX at 0x52e..., Encyclopedia at 0x554...) and needs splitting; `//@` markers have no
effect on template or inline members.

**Opus reviews (from round 33).** The maintainer's rule: when a Sonnet worker's output is questionable
(source that is not what a person writes, or repeated failure on one thing), an Opus agent reviews
that work and changes it. First review: about thirty stand-in forms committed to reach a match.
Standard applied: natural form first; keep only a plain idiom with direct evidence (`(void) x;` on
a clean probe hit, a reversed comparison, a local the original really stores to or has an empty
slot for, a small inline the bytes show and no header has); remove the rest and leave the function
DIFF. Outcome: a natural form was found for 8 (among them `Vehicle::unpackUpdate`, 5.7 KB, now
MATCH from `Sfx::Manager::Play` at two sites); 4 never-read locals became `(void) x;`; 3 invented
inlines were replaced by ones the headers already had; `(void) &x;` in `GuiCompList::setSelected`,
the assignment inside `min()` in `updateVehicleStatsDisplay` (MATCH back to DIFF, accepted), two
frame-slot locals and a pointer local were removed. Its findings are in `lessons/registers.md` and
`lessons/inlines.md`, and the task note now forbids the stand-ins. Still unexplained: a used `""`
followed by an unreferenced `""` in the pool before two calls to `ssPostReferencedChatMessage`.
Queue for the next review: `Point3F scratch` in `Flyer::applyMovementForces`; the functions three
workers have failed on (`ESBasePlugin::consoleCallback` arms 19, 62, 105; `HercPlugin::consoleCallback`;
`GuiCompList::setSelected`; `WaitRoomDelegate::load`; `Tank::unpackUpdate`).

**Second Opus review (repeatedly failed functions).** None of six reached MATCH; two real causes
were found (`GuiCompList::setSelected` 989 to 1110 of 1114: four label pointers share one
variable, as the three bars already did; `Tank::unpackUpdate`: one decode inline per width gives
each conversion its slot) and `Flyer::applyMovementForces` went from MATCH back to DIFF with its
never-read `Point3F scratch` removed (the original has 12 unused bytes just above `up`; nothing
natural found). For `ESBasePlugin::consoleCallback` it showed by deleting arms from a copy that
case 19 depends on the temporaries of another arm's `SSSetWalk` loop, an invented iterator struct
that `HercPlugin::consoleCallback` uses too: its real form is the open question for both big
callbacks. That is what led to pointing workers at the Tribes source
(`<tribes>/darkstar` and `program/code`, now in `AGENTS.md`): the same studio's next
game, with the engine and close relatives of most game classes, where the set loop is the plain
`for( SimSet::iterator itr = ...begin(); itr != ...end(); itr++ )`.

**Rounds 35 to 40 (Sonnet), module work, to 83.61%.** Files brought to the original's modules:
`main.cpp` (the whole module, code 0x00401218 to 0x004026b4, all 19 functions MATCH; the first
file that is an original module end to end), `ssScanXFile.cpp`, `ssEncyclopediaFile.cpp`,
`FearDynamicDataPlugin.cpp` (three files merged), `ssCampaignState.cpp` (five files merged and
functions from five more), `ssGuiCompList.cpp` (three files and part of a fourth), and
`ssShellControls.cpp` cut into about twenty module files (`ssPilotSummary`, `ssTextList`,
`ssServerInfo`, `ssPlayerInfoController`, ...). Typical gain 11 to 24 addresses a run, from REF
functions whose bytes were already right. Invented code removed along the way:
`EarthSiegeGame::consoleCallback` (the vtable shows no override), a duplicate resource-type class,
two plugin overrides. Missing code written: `ESMain::startGame`, eight
`GuiPlayerInfoController` members. Waiting: `WaitRoomDelegate::onMessage` is 1,100 bytes in the
original and 71 in ours, its arms hidden in invented helpers whose strings pollute the pool; the
`SSCdRomInfo` constructor's two reset inlines are guessed; `ESBasePlugin::consoleCallback` case
19 and `HercPlugin::consoleCallback` cases 23/24 each keep a temporary in a register that the
original spills (three passes, two by Opus: parked).

**Rounds 41 to 47, to 84.45%.** Module work thinned out (16 to 25 addresses a run fell to 2: four
overlap groups are left, `ssHercObject`/`ssHercPlugin`, `ssHudManager`/`ssHudLayout`, the three
`base.cpp` variants, and one that is only rounding); what pays now is DIFF functions nobody has
tried. `scripts/near.py` marks the ones that already carry an `// OPEN:` line: Sonnet on untried
functions matched 27 of 40, 10 of 20, 12 of 21 and 10 of 23; on already-tried ones 0 of 7, and
those go to Opus (3 of 8, each from a real cause: `postCurrentEvent( id, event )`, a `Point2I`
cursor, a font local). About 445 KB of the unmatched code is in the DIFF functions, most of it in
functions over 95% right; the two console callbacks are 64.5 KB of that, and
`ESBasePlugin::consoleCallback` hangs on case 19 alone (its spilled temporary is the missing frame
slot that puts 157 arms off by layout; five passes, parked). Dead mentions: workers took to keeping
`(void) x;` on a probe hit; an Opus review replaced seven of twelve by the real shape (`&&` against
nested `if`s, a trailing `break;`, a free function that is a member, an engine inline for a cached
local) and AGENTS.md now requires those checks first. A later pass rewrote 33 of the remaining 44,
but mostly as a bare `x;`, which is right for an unused parameter and still a stand-in for a
local: eleven `(void)` lines and those bare locals remain to be explained. Open tool items:
`ssm try --probe` only tries the end of the function (loop bodies and either side of a call are
done by hand), and one worker reported `--variants` blocks scoring +0 without applying (unchecked).
`rounds/usage.py` reads the usage meter (hooks refuse every Bash call and worker launch when the weekly figure is over the threshold, and when it cannot be read).

**Rounds 48 to 64, 84.5% to 89.0%.** What paid, in the order found:
- *Code nobody had written* (about 70 KB uncovered at the start; `state/gaps.tsv` minus the DIFF and
  REF functions gives the ranges): whole modules written from the vtables and Ghidra
  (`GuiEncyEntry`, `GuiScanxEntry`, `GuiAddrList`, `GuiServerInfoList`, `GuiActionList`,
  `GuiActiveArray`, `SimSoundTrigger`, `HudMtrIntDamage`), about 300 functions. What is left
  uncovered is small and mostly generated: 5 KB of import thunks (314 `jmp [IAT]` stubs after the
  runtime library: linker output, not source: how they count toward 100% is undecided), template
  instances, static constructors.
- *The header-static series*: four headers (`ssSubsystemQueries.h`, `ssControlAxisQueries.h`,
  `ssSensorQueries.h`, `ssRunTimer.h`, some modules add `ssChatFlood.h`) define `static` functions,
  so every original module that included them opens with the same ten functions (armor-first or
  axis-first include order). About 116 sites; adding the includes matched some 300 functions, and
  a series address is a reliable module start: files were cut and merged on it (`ssVehicleNet`,
  `ssSquadCommand`, `ssWeapon`, `ssPlayerList`/`ssServerList`/`ssPhoneList`, `ssHudElementTable`,
  ...). A series stayed LOST while the function after it was DIFF (then: `HudMtrRadar`'s
  constructor, `ssChooseUnoccupiedDropPoint`, `Tank::processCollisionImpacts`, and the tank and
  `ssVehicleModule` files, which still mix modules); since 2026-12-01 (night) a module's leading run is
  placed from a DIFF function after it when every function of the run has the original's bytes there.
- *REF functions* (bytes right, reference wrong): all data and structure: a static in the wrong
  module, initialised against uninitialised, a wrong initial value or literal text, include order.
- *Opus on what Sonnet had failed on twice* (the maintainer's rule): about 60 functions matched in six
  passes, each from a source shape, never from "register allocation". The shapes are in AGENTS.md
  "Lessons". The mechanism behind the stubborn rest: Borland gives ebx/esi/edi to about the 30
  heaviest candidates of the whole function, so one arm's spill is decided by another arm's
  weights; in `ESBasePlugin::consoleCallback` (49 KB) arms 19, 62 and 105 are one such cut-off,
  held by the GetLeader, fadeEvent, isGroupDestroyed and objectsWithinRadius arms (six passes;
  parked with that written above the function).
- Sonnet on DIFF functions is used up: untried ones matched about half, once-tried ones 3 of 22
  and then 0 of 16. Sonnet still pays on structure, references, missing code and clean-up.
- *Invented code removed*: EXTRA 41 to 1, LOST 543 to 311 (fixtures moved to `ssTest_model_*.cpp`
  and `src/harness/`, forwarders replaced by the real callee, `ss_probe` diagnostics deleted).
  Left LOST: helpers `PlayerManager.cpp` still calls, series waiting on a neighbour, and engine
  tool-side files that are studio code but not in the exe (`Interior/itrportal`, `Dgfx/gSGLFn`,
  `Window/gw*Proxy`, ...: not deleted on a guess).
Tool changes in these rounds (all under "fix ssm when a bug is found"): a template's copies count
as one witness when a symbol is placed; a reference landing on another copy of the same template
or type information is accepted (mutation test: 111 of 111 broken functions still caught);
`ssm try --probe` also tries after a variable's first and last mention; `ssm try` looks for its
text inside the named function; variants-file markers tolerate stray blanks; `ssm diff --arms`
ends the last arm at its last `ret`; `ssm diff` names the overloads it does not show; `ssm sweep
--apply` refuses a rewrite that moves the function's size away from the original's (it can still
be fooled inside a large switch: check `--arms` by hand; the `zero-then-find` rule made stand-ins
there and was removed). `rounds/merge.sh` exits 2 on a source conflict: chain the commit with `&&`.

**Rounds 65 to 71, 89.0% to 90.0%: the original's translation units.** A header-static series
address is a unit start, and a unit without one ends at its `_STCON0_`/`_STDES0_`; each unit has
one data block and one BSS block, and its static constructor builds exactly the globals defined
in it, in order. The game code was regrouped on that: Tank (five units), Vehicle
(`ssVehicleModule.cpp`: 168 functions from 35 files), sensor/AI, Herc (seven), Flyer (five),
Damage, shield, the AI task unit, seven small subsystem-record units, cloak, sensor net, weapon,
turret, dat plugin, team relation, and the GUI grab-bag `simGuiPersTags.cpp` (420 functions cut
into some thirty class files; it now holds only the registrations). 836 source files became about
600. The method that works is one source file folded at a time, `ssm tu` on both files, and
`bin/ssm scan --check --base HEAD` after any fold that moves a literal, a static, a global with a
constructor or a registration macro (`ssm tu` does not show a series or `_STCON0_` going wrong).
What bit, each a lesson now: a registration macro emits `getClass` where it stands; pool order is
include order (`<grdFile.h>` first for `.dtb .dtf .sae`); a header `const long double` or
`static const` object lands in every includer's `_DATA`; a foreign function between a series and
its unit shifts everything after; late inline virtuals are emitted after `_STCON0_`; implicit
destructors match only when the file's first users are the original's.
The regrouping matters most for what follows it: a function in its real unit sees the inlines
and declarations its original saw, and Opus passes over freshly regrouped units matched 9 (Tank
and Vehicle), 5 (Herc and Flyer), 15 (AI task and sensor) and 4 (Vehicle) functions. Still to
regroup: the stray single functions the interleaving listing names (`ssWeapon`, `ssSquadCommand`,
`ssShapeObject`, `ssDustPool`, ...), and the nine LOST helpers at the end of `PlayerManager.cpp`.
Open DIFF bytes: about 250 KB, of which the two console callbacks are 64.5 KB (parked: the
register cut-off), the Vehicle unit about 20 KB in 18 functions, `ssParseSquadOrder` 8 KB.
Rulings made: never-read locals are accepted only where the original's frame has the dead slots
and a twin shows what they were (`Herc::advanceMovementForElapsedTime`); a `(void) x;` does not
stay in a function that still does not match. Waiting on the user: the dead `"none"` default in
`Damage::printArmorAndShieldStatus` and `ESDamage::buildPartContainsDescription` (an edit a
worker was refused; both functions sit outside the Damage unit file until it is decided).
Gate change: an address counts as matched when a matched function covers it.

**After round 71: the process itself (2026-11-24).** A read-only analysis of the 32 workers of
rounds 52 to 71 (its report was kept in the session's scratch directory, not here; the findings
that changed something are in this section's rules) led to: `rounds/merge.sh` doing the
evaluation at every merge; `scripts/trace.py` counting each call once and reporting tokens by
model; the task note split by kind of job (`rounds/brief.md` plus `diff.md`, `write.md`, `ref.md`,
`structure.md`) with a call budget and a fixed report format; the lesson inbox (146 KB) and the
brief's long lesson list sorted into nine symptom-keyed topic files, `AGENTS.md` back to ten
items; and five tool changes: `ssm outline`, `ssm map`, `ssm move` (`ssm/units.py`,
`scripts/test_units.py`), `ssm data FILE --why` (`ssm/why.py`: each data item's source line and
include chain, from the compiler's own preprocessor), `ssm scan --check --out DIR`, and a fix to
one file checked alone (`ssm/xref.py`, `scripts/test_single.py`): `ssm tu` and `scan --quick` used
to trust the last scan's addresses for the checked file's own functions and so could not see a
header-static series or a static constructor that no longer places; a seed is now kept only for
a function another object refers to, and `tu` prints `GONE 0xVA NAME` for an address the file no
longer matches. Not yet measured: whether workers use the new commands in place of their own
scripts, and what a worker costs by model (`scripts/trace.py ID` after the next merges).

The coordinator's part (rewritten 2026-11-24 after an analysis of the 32 workers of rounds 52 to
71: about 9,600 tool calls; `scripts/trace.py` gives the same measures for any worker):

1. **Two workers at a time** (the maintainer's setting); refill a slot when a worker reports. The
   usage limit, not the two slots, is what limits a day. `rounds/usage.py` reads the meter and a
   launch hook refuses a worker over the weekly threshold.
2. **Route by kind of work.** Sonnet: code nobody has written (about 3 tool calls per matched
   address), REF and data work (10), regrouping files into the original's units, removing invented
   code. Opus: every DIFF function (Sonnet matched 10 of 24 untried ones, then 3 of 22 and 0 of 16
   once a pass had been made; Opus matched about half of what Sonnet had failed on). Do not give
   Sonnet a DIFF function that carries an `// OPEN:` line.
3. **Parked: no further pass without a new idea** (each has absorbed three to six passes): the
   two console callbacks (`ESBasePlugin::consoleCallback`, `HercPlugin::consoleCallback`),
   `Tank::processCollisionImpacts`, `Herc::processCollision`, `HudMtrRadar::HudMtrRadar`. They are
   whole-function register cut-offs; the notes above each say what was established.
   **Two Opus passes park a function** (rounds 73 to 77: first passes matched 17 of 37, second
   passes 0 of 4): the `// OPEN (pass N, model):` line carries the count, and a third pass needs a
   named new input (a lesson added since, a sweep hit, a newly matched twin, a regrouped unit).
   Build Opus lists from functions with no pass yet, 12 to 15 per worker, grouped by file.
4. **Regroup first, review after; never both in one unit at once.** All three merge conflicts of
   rounds 52 to 71 came from an Opus DIFF pass and a Sonnet structural pass in the same file, and
   the best Opus passes were the ones over freshly regrouped units.
5. **Short assignments.** A worker ends when its context is full (200 to 500 calls), not when its
   time is up, and every call re-reads the whole context: give five to eight functions or one unit
   and a budget of about 200 calls. The task notes are `rounds/brief.md` (common) plus one of
   `rounds/diff.md`, `rounds/write.md`, `rounds/ref.md`, `rounds/structure.md`; the prompt adds
   only the list and what is known about it. Check every path and address in a prompt against
   `state/functions.tsv` before sending it.
6. **Merge** with `rounds/merge.sh BRANCH [ASSIGNED-PATH-PATTERN...] && git add -A src state &&
   git commit ...` after the worker has reported. It gates, lists the DIFF functions that got
   worse, shows added lines that look like stand-ins and test files changed, and prints the
   worker's trace column and the usage meter: read all of it, and open the diff of anything it
   flags. It exits 2 on a conflict and 1 on a regression, so the chained commit does not run.
   Read a "regression" before refusing it: it has been a correction more than once.
7. **A send-back states the requirement and the fallback, nothing else**: "regression-free; if
   you cannot, reset to your last clean commit and say so". A diagnosis from the coordinator has
   cost more than it saved (round 67).
8. **At every merge**: sort the worker's lines from `lessons/inbox.md` into the topic files (`python3 rounds/triage_inbox.py` moves them; then read them)
   (one symptom-keyed line each, duplicates merged, contradicted ones deleted) and empty the
   inbox; add a mechanical rewrite to `lessons/rules.tsv` and try `bin/ssm sweep NAME` (check
   `--arms` by hand before applying anything inside a large `switch`). `AGENTS.md` keeps ten
   short lessons; everything else lives in the topic files, where `grep` finds it.
9. **Clean up only what has reported**: `rounds/close.sh ID` (it also stops shells the worker
   left running). Never by "branch is an ancestor of main": a worker that has not committed yet
   looks merged.
10. If the usage limit stops a worker, resume it with SendMessage when the limit resets; its work
   is intact.
11. **An edit a worker was refused is not made for it.** Surface it to the maintainer.

## Worker rounds after the pilots

The goal set on 2026-11-17 is to keep running rounds until the image is matched. Rounds use three
Opus workers (the maintainer's choice after a round of six), one file each, 90 minutes, Ghidra up
(read only, through the old repository's `tools/ghidra_live.py`; restarted 2026-11-17 under 12.1.4
after a backup, per the old `docs/agents/ghidra.md`). The brief is `AGENTS.md` plus a short task
note; each branch is merged on main with `state/` regenerated and gated against the commit before.

| round | files | addresses matched | .text after |
|---|---|---|---|
| 3 (six workers) | ssCameraEvents, aiManeuverFiring, ssShapeObject, ssMapViewSave, ssShellControls, ssTriggerCommand | +76, 1 correction | 72.67% |
| 4 | simGuiPersTags, ssDebriefDelegate, ssSquadOrder | +109 | 75.10% |
| 5 (rolling from here: a slot is refilled as a worker reports) | ssDatPlugin, PlayerManager, ssAiManeuver | +48 | 75.51% |
| 5-6 | ssServerCommands (47 KB callback: 149 of 165 arms now agree apart from frame layout; still DIFF), header statics, ssVehicleGhost | +602 | 76.16% |
| 6 | ssNavigation, template members (tagged-class registrations), ssHudMtrAimReticle + ssHudMtrRadar | +526 | 77.59% |
| 7 (check of the new process) | fearGuiShapeView; a second pass on 8 functions earlier workers stopped on | +10 | 77.99% |
| 8 (second check, after the grid mode) | ssBeam (chosen as a hard file); a second pass on 9 more functions | +16 | 78.62% |
| 9 (after sweep, probe, source-only commits, the cd hook) | ssVehicleShipped; a second pass on 10 functions of ssHudMtrRadar and one of ssHudMtrAimReticle | +14 | 78.87% |
| 10 (first on Sonnet; `ssm try --with`) | ssInputConfigDelegate (split: ssInputBindList), ssShippedCSDelegate (FearCSDelegate merged in) | +12 | 79.17% |
| 11 (Sonnet; `ssm data FILE` added after it started) | simPlanet + ssHudMtrDamage, ssShellControls again | +9 | 79.76% |

**Paused here on 2026-11-17 at the maintainer's request** (no worker running). To resume, see "How
to run a round" above. Waiting work, in the order I would take it:
- 9 EXTRA functions: eight `PlayerManager.cpp` helpers and `ssCreateActionCoordinator`. `main.cpp`
  or the excluded harness calls them, so fold them into their callers; do not just delete.
- `ESBasePlugin::consoleCallback` (47 KB, the largest open function): 149 of 165 arms agree apart
  from frame layout; our locals area is 0x10c bytes larger from about the 34th arm on.
- File boundaries. The header statics are unmatched in 59 modules and several static
  initialisers cannot be placed because our files are not the original's modules
  (`ssShellControls` spans 16; the Herc, Flyer, Tank and Vehicle modules are split into
  fragments; 17 global `Vector`s defined in `ssDatPlugin.cpp` each belong to a small unit of their
  own). Splitting and merging files to the original's module ranges is now the largest single
  lever, and it is also what open work 5 needs.
- `ssServerCommands.cpp` still lacks its header-statics includes and reordering (merge conflict).
- Three LOST codec helpers in `ssVehicleGhost.cpp` that only excluded test files call.

Round 6 notes: the 180 unmatched `TaggedClass<T>::dump` copies needed no template change. A
tagged class's `dump`/`initFields` are placed only through its vtable and that only through the
file's static initialiser, so the unit must hold the original's `IMPLEMENT_PERSISTENT_TAG` lines
exactly, in order, with the original tags; 14 units were rearranged.

Round 3 notes: `ssCameraEvents` matched everything by moving `SimCameraEasy` into its own file
(`simCameraEasy.cpp`), which the data layout required. A worker's uncommitted
`GuiActiveArray::onKeyDown` was applied although it "regresses" 0x004c7b1c: that stub is
`GuiTabCtrl::getClass` (its vtable at 0x6ed1c8 points there) and had been attributed to
`GuiFireChainController`. Workers found a debug twin can fail on a loaded machine and leave a file
with inferred boundaries; `bcc` now retries, and drops the cache record if the retry fails.

**Header statics.** About 127 original modules open with the same small functions: Borland emits
a `static` function defined in a header into every file that includes it. They are four headers
(`ssSubsystemQueries.h`, `ssControlAxisQueries.h`, `ssSensorQueries.h`, `ssRunTimer.h`) plus the
chat wrappers in `ssChatFlood.h`, matched in 68 modules so far (+594 addresses in one merge). The
other 59 need file-boundary work: one of our files spans several original modules
(`ssShellControls` spans 16) or is a fragment of one, and a copy is placed only next to a matched
first function. The worker's module list is in its report in the session log; `ssServerCommands`
was left out of that merge by a conflict and still needs its includes and reordering.

**Of the image with no source**, 314 starts (5 KB) are import thunks the linker generates and 21
(2.4 KB) are Borland runtime that `cw32mt.lib` did not match (exception handling, TLS); the rest
is ordinary code.

**What is left, by kind** (2026-11-17, at 72.67%): 876 DIFF functions hold 655 KB, 343 REF 96 KB,
682 LOST 111 KB of our code without an address, and about 128 KB of the image under 2,597 mostly
small original function starts has no source at all. The DIFF bytes have a long tail: two console
callbacks are 47 KB and 32 KB (`ESBasePlugin` in `ssServerCommands`, `DatPlugin` in `ssDatPlugin`).
Files are assigned by open bytes, not by function count.


### Rounds 72 to 77 (2026-11-24): the routing in use

Six rounds under the rules of "The coordinator's part": one Opus worker on DIFF functions and one
Sonnet worker on unwritten code, REF, structure and clean-up, in different units, about 200 calls
each. 90.03% to 90.61% over rounds 73 to 77 (MATCH 16209 to 16265, DIFF 471 to 448, REF 113 to
102), no regression at any merge.

| round | Opus on DIFF (matched of assigned) | Sonnet |
|---|---|---|
| 73 | 0 of 3 large Vehicle functions (three closer) | +6: five files put in address order, three functions written |
| 74 | 4 of 9 (Flyer, camera, AI) | +22: the unwritten ranges of 80 bytes and more |
| 75 | 4 of 9 (GUI, the two file loaders) | +14: second Tank unit split off (`ssTankImpacts.cpp`), thunks, REF, LOST helpers |
| 76 | 6 of 11 (loco twins, AI, player) | +8: the ranges of 40 to 79 bytes, a wrong vector element type |
| 77 | 2 of 13 (GUI, delegates, orders) | +4: two missing functions, eight files with no counterpart deleted |

What the rounds showed:

- **Template instances.** A round-74 worker claimed `Vector<T>::resize` addresses with hand-copied
  explicit specializations (two older files did the same). The cause was the resolver: every
  instance with generic bytes was placed on the first address holding those bytes (fourteen
  `resize`s on 0x00402830). Fixed in `ssm/match.py` (`_shared_bytes`, `_instances`): one instance
  per address, an unreferenced instance placed in the tail of the file that instantiates it, and
  the rest listed honestly as LOST "template instance" rows (68; `ssm next` groups them). All nine
  hand copies are gone. Never write a specialization to claim an address.
- **Stale `OPEN:` lines.** At least four matches in rounds 76 and 77 were forms an earlier `tried:`
  list named. A `tried:` entry is a hint, not a proof: the cheapest ones are worth one retry.
- **Twins in the tree.** A matched sibling (`HudMtrRadar::renderPercentBar` for the shields gauge,
  the Flyer for the Herc and Tank snapshot functions) settled functions at once; name the twin in
  the assignment when there is one.
- **Uncovered ranges are mostly not missing code.** Of 77 ranges handed out, about 25 held a
  missing function; the rest were type information in `.text`, template instances, thunks, or a
  function of ours that is DIFF there.
- **`bin/ssm lesson "..."` with backticks runs them in the shell.** Workers are told to use single
  quotes; the brief does not say so yet.
- **Excluded files rot.** Deleting stand-ins broke callers in `ssTest_*.cpp` and `src/harness`
  (`ssEventDynamicCastHud`, `ssConsumeInboundEvent`, `ssAllocEntryByteArray`, `ssRegionArmorCur`,
  `ssHercRegionViews`); the gate does not build them, the merge script only lists the changed ones.
- **Forms matched but left for review:** `Point3F bounced = velocity;` in `SimCameraFly::integrate`;
  six dead floats in `HudMtrShields::renderPercentGauge` (its matched radar twin has them); the
  parameter order of `GuiSlider::bindSliderToPreference`; a dead `selected = "";` in
  `IRCDelegate::preRender`; the inlines `HudBitmapCtrl::setDrawEnabled` and `StaticShape::getTeam`
  (names invented); `volatile int n` in `PlayerManager::buildScoreboardColumns` (still DIFF).
- **Engine files with nothing matched** (`itrSheetManager`, `terrData`, the `gw*Proxy` files,
  `itrbsp`, `itrlight`, `itrbasiclighting`, `itrmatrix`, `gOGLTCache`, `quat_test`, `m_reduce`,
  `c_draw`): a worker found no trace of any in the image (strings, names, bytes).

**The maintainer's rulings of 2026-11-25:**

- The engine files above are deleted (thirteen `.cpp` files; their headers stay while built files
  include them). LOST fell from 301 to 162; no address changed.
- `ssTest*.cpp`, `ssTestHarness.h`, `ssTestViews.h` and `src/harness/` are deleted: about 246 names
  they used had already gone, across 35 of 52 files. `ssm.json` still excludes `ssTest` because
  `scripts/test_units.py` writes temporary sources under that name.
- Routing: rounds run mostly on Opus now (two Opus workers in different units); a Sonnet worker
  only when clean-up, audit or unit-split work is waiting.
- 100% means the built and linked PE: the 5 KB of import thunks (0x006c5c47 on) and the dust
  unit's 34 KB of zeros between `sDustShapeByMaterial` (0x006ce908) and the dust `_DATA`
  (0x006d7018) must both be present in it. The thunks come from the link against the import
  libraries, so they are a link-step item, not source to write. The zeros have to come from a
  real object in some unit's data (not yet identified: nothing refers into the range).
- Later the same day: (1) one worker on the strongest model (Fable) is tried on the `SimCameraOrbit`
  constructor and the functions behind it, which had resisted three or four Opus passes; (2) bytes
  of the original's data that nothing refers to and no evidence explains (the dust unit's 34,424
  zeros, the 4-byte tails of five units, `RVecAlloc`'s float block) are added as plainly named
  initialised statics with a comment that their original form is unknown; (3) the unproven
  `extern Vector<const char *>` in `console.h` is to be tried and judged by its result; (4) the
  final PE is to be literally identical: the linker's noise fields and the output name are patched
  after the link, not masked; (5) comment-only scaffolding (dead `ss_probe` declarations,
  `layout-gate` markers, write-ups of deleted tests, references to old tooling and dated notes) is
  deleted; (6) `//@WRITTEN` and `// OPEN:` lines stay.
- A literal in the original's pool that no instruction refers to is reproduced by the natural
  dead statement: `const char *name = "none";` in `Damage::printArmorAndShieldStatus` and
  `ESDamage::buildPartContainsDescription` (both now MATCH inside `ssDamageCtor.cpp`), and
  `selected = "";` in `IRCDelegate::preRender`, kept with a comment that its exact form is unknown.

### Rounds 78 to 89 (2026-11-25): first passes exhausted, then the linked image

**Per function** (91.54%: 16341 MATCH, 90 REF, 184 DIFF, 27 LOST; 192 more rows are `COPY`, a
library member at an address our source matches, not counted):

- Rounds 78 to 81 gave every DIFF function in game and GUI source its first Opus pass: about 55
  matched. Second passes then matched 0 of 16 (round 82). More passes over the same functions do
  not pay; a third pass needs a named new input (the image's exact length for the function, a real
  type name from a descriptor, a new lesson).
- Layout assertions (`typedef char X[ .. ? 1 : -1 ]`, 944 of them), their helper macros, the test
  and harness files and seventeen engine files with no trace in the image were deleted: they are
  not code a person writes.
- Tool: `COPY` status; `ssm try --show N`; pass counts in `scripts/near.py`; thread-local fixups
  (the runtime's exception code now matches); no resemblance guesses for library members; `ssm
  move` across namespaces; the object cache now resolves a dependency's case on disk (a header
  spelled `simterrain.h` in an include was never seen to change: a cold rescan found no hidden
  regression).
- Open in the matcher: one mutant survives (`Glide::AddVertexV`, two stores swapped): a function
  whose three data references each imply a different base passes when the file's data is not yet on
  one base.

**The linked image** (the maintainer's ruling: 100% is the linked PE). `bin/ssm link` (4 s) links the
cached objects with ilink32 in `link.order`'s order; `bin/ssm image` compares the PE with the
original; `ssm image MODULE --why` itemises one module's size difference; `ssm outline FILE
--emitted` lists the instances an object emits; `--state DIR` measures uncommitted work. Not gated
yet. As of round 89: 0 unresolved, 0 duplicates, imports and the 314 thunks equal, 6 of 715 modules
at the original's address, `.text` -440 bytes, `.data` -34552, resources 5 of 31.

2026-12-09 (the image-functions round): `ssm image` compares every module at its ORIGINAL address
(operands taken back by their target's distance), so the measurement needs no stand-ins:

- `.text` 48432 bytes differ with the open functions at their room. They are the 69 functions and virtual
  segments that sit at another point inside their module than in the original.
- `ssm image --functions` lists them with cause and fix; `tu` and `outline` give one line per file.
- The rule and the evidence are in reference/LINK.md and `reference/image/README.md`.
- `.data` 6751 bytes differ: 6212 are bytes no record writes in three asm modules. The original holds
  ilink32's buffer there: a candidate for the stamp.
- Open:
  - the 14 bytes of three vtables' onMessage/onKeyDown slots;
  - why ssMissionBriefState's `Vector<CampaignDefinitionCount>` comes first;
  - the 9 modules whose no-link check lists items the link does not (they are left out of the one-line check).

- A module's size is its functions plus the template instances and `$vsn` thunks it emits.
  `lessons/link.md` has the rule (established by about 70 test compilations) for which unit emits
  an instance, and the header cuts that fixed `main.cpp`, the turbine/DatPlugin pair, the Tank
  pair, the HUD pairs. Type-descriptor strings in the image give the original's class names
  (`FormationDefinition`, `ComponentDefinition`, `Reactor`, `MountPoint`, ...).
- The layout first parts at `simCameraEasy.cpp`: the `SimCameraOrbit` constructor before it is 40
  bytes long (the original recomputes `&distanceAxis` for each configuration call).
- Open: `Vector<const char *>` (`editCamera.cpp` +228, `PlayerManager.cpp` -228: every unit before
  PlayerManager must complete the type; an `extern` in `console.h` fixes five units, nine subsystem
  units reach it only through `ts_shape.h`); the dust unit's 34,424 zero bytes (inside
  `ssDustPool.cpp`'s `_DATA` after `sDustShapeByMaterial`; the declaration is unknown);
  `ssServerCommands.cpp` +1024 in `_BSS`; five runtime members whose pad bytes no
  library here has; whether linker noise (232 bytes) and the output name are masked or patched.
- Resources (after round 91): all 31 from source, `.rsrc` the original's byte for byte. The scripts
  are the studio's from `darkstar` (`LSDlg.rc`, `ted.rc` with `Toolbar.bmp`, `toolPlugin.RC`,
  `BayWatch.rc` less Tribes' later `3 ICON "BayWatch.ico"`: the original has no third icon group)
  and `src/game/res/starsiege.rc` (two icons from the studio's `starsiege.ico`, as the autorun's
  `.rc` has them). `LSDlg.rc` includes a DevStudio `resource.h` that is lost; a stub stands in (the
  ids are in `ls_defs.h`). The prebuilt `LSDlg.res` is gone: the compiled one is identical.


### Rounds 90 to 96 and the Fable passes (2026-11-25)

State: 92.03% per function (16373 MATCH, 88 REF, 162 DIFF, 25 LOST). The linked PE has the
original's size (3,545,600 bytes), links clean, is named `xrBStarsiege.exe` and is stamped
(`ssm/stamp.py`: 276 time-stamp and uninitialised fields set to the original's; `ssm image` masks
nothing and ends with a `file:` line that reads "identical" when it is). `.data` and `_BSS` are the
original's size, `.rsrc` is equal byte for byte (31 resources from `.rc` sources), `.text` is 184
bytes short in 54 modules, 19 of 721 modules sit at the original's address. `rounds/merge.sh` links
and prints the image lines at every merge.

- **Data.** `ssm image MODULE --why` accounts for `_DATA` and `_BSS` too. A unit's initialised
  statics come before its string pool, so unreferenced bytes after a pool are the head of the next
  unit; the pool lead `.dtb .dtf .sae` comes from `grdFile.h`/`simAction.h` and its place from
  include order; several files were more than one unit (each unit restarts the pool). By the
  maintainer's ruling, bytes nothing refers to and no evidence explains are `sUnknownData_<unit>`
  statics with a comment (the dust unit's 34,424 zeros and four 4-byte heads).
- **`Vector<const char *>`**: the unproven `extern` in `console.h` plus `console.h` in
  `ssVehicleShipped.h` holds (editCamera and PlayerManager exact, nothing else moved).
- **The strongest model on multi-pass DIFF functions.** Two Fable workers matched 12 functions that
  had resisted three to five passes each (the `SimCameraOrbit` constructor among them). The causes
  were mostly outside the function's own text: a member's type in a shared header (`BitSet32` for an
  `Int32` flags word, `EulerF` for `Point3F` aim angles: an inline's temporaries count as register
  candidates and tip a tie), a free function that is a member (one candidate too many), compiler-made
  walking pointers written as locals. Use Fable, not more Opus passes, for functions with two or
  more passes behind them.
- **First parting of the layout**: `ssTeamRelation.cpp` (-4), caused by `registerOrReplaceEntry`
  0x0041a52c in `ssMountableTypes.cpp` (five passes; its `OPEN` line has the weight ordering). It
  decides every later address and deserves a session of its own.
- Open besides the 54 modules: `gdmanag.cpp`'s 204-byte table of graphics function pointers (the
  one `_DATA` row left); three unreferenced `xor eax,eax; ret` stubs in `ssShippedCSDelegate.cpp`;
  about 700 comment lines that still cite the old project's tooling; about a dozen names built from
  addresses without an underscore; the one surviving mutant in the matcher (`Glide::AddVertexV`).

### 2026-12-01: what a DIFF pass costs, and the method since

The rounds had become slow and costly; a better way was needed. Measured from the transcripts (`scripts/trace.py`, and calls attributed per function):

- A Fable DIFF session ran 93 to 226 tool calls, 23 to 47 minutes, and matched 1 to 6 functions (26 in seven
  sessions). Roughly 60% of the calls went to functions that ended DIFF. `ssProjectilePointVisibleToLocalView`
  took about 140 calls over six sessions and is DIFF. A matched function took about 20 calls.
- Opus given `ssm live --against` on sixteen multi-pass register-only functions matched one.
- Every match came from a source-shape fact, none from reasoning about registers.

What replaced it, each measured the same day:

- **`ssm try --shapes [--climb]` and `scripts/shapes_all.py`**: the equivalent source forms of a
  function, generated and compiled by machine. The first sweep (141 DIFF functions, 79 minutes,
  3,548 variants, no model tokens) found 8 matches and raised 40 functions
  (`reference/shapes/sweep-2026-12-01.tsv`). New candidate shapes are added as they arise:
  worker reports carry a "Candidate shapes" heading, and each new form goes into `ssm/shapes.py`
  as a kind, after which the sweep is run again. Run the sweep before assigning model passes and
  hand its matches and climbed bodies to the worker.
- **The rewrite brief with a call limit** (`rounds/diff.md`, top): describe the original from
  `ssm target` first, then rewrite ours; 15 to 20 calls per function, then an `OPEN` line and the
  next. Three Opus sessions matched 4, 4 and 9 functions (four of the nine from the sweep's forms)
  in 20 to 24 minutes each. Every match was a function with at most two earlier passes; functions
  with three or more gave nothing. So: first and second passes go to Opus with this brief; a
  function with three passes gets no further model pass until a tool or a lesson has changed.
- **Order**, by the maintainer: the LOST rows first (they turned out to be two header-static series that
  wait on their unit's first function, `ssChooseUnoccupiedDropPoint` and the `HudMtrRadar`
  constructor, and one template copy our own link drops), then the functions that differ most, then
  the shortest.
- **The address locator.** `(void) &x;` reproduces the original where it keeps a pointer local or
  parameter in a stack slot although it outweighs what is in registers (`MapViewDelegate::onNewContentControl`
  matches with `(void) &newContent;`; the drop-point function goes from 130 to 217 of 233). It is
  a locator, never source. The natural form is not known; candidates are in
  `reference/OTHER-PROJECTS.md` (an assignment inside a condition, which the studio writes and
  workers had avoided; an inline called for nothing). Early returns also put `this` and parameters
  in slots (`GuiCompList::reloadCellFrames`).
- **Other projects' methods** worth building, from `reference/OTHER-PROJECTS.md`: classify a stuck
  function before working on it (calls, then branch counts, then registers, then referents); a
  lookup of matched functions by code similarity; helper recovery as a pass of its own; a graded
  score, several starts and distinct outputs in the machine search; allocation solved in the
  compiler (needs a debugger hook on `bcc32.exe`); the compiler run without wine.
- **Built since, the same day.** The search (`ssm/search.py`: learned kind order, the differing lines
  first, beam of distinct outputs, graded distance, minimal chains, exhausted scopes remembered), the
  classes (`ssm diff --class`, `ssm next --classes`), precompiled headers and lanes. Sweeps c and d
  (`reference/shapes/sweep-2026-12-01c.tsv`, `d.tsv`; 108 functions, about three hours with another
  job beside it) gave 4 matches each and chain files for about 50 improved functions: apply a chain
  with `bin/ssm try FILE 0xVA --variants CHAIN --apply min`, check an `unsafe` one by hand. wibo runs
  bcc32 5.02 but is no faster than wine and lower-cases source paths: not adopted.
- **The compiler's own allocation** (`bin/ssm alloc`, `reference/BCC32-ALLOCATOR.md`): bcc32's
  candidate table read under `winedbg --gdb`. A use weighs 256, times 4 per loop level, half in a
  conditional arm; 31 candidates at most; `register` is ignored. `--solve` reorders the table in
  memory: of the 33 allocation-only functions 1 matches by priorities alone, 3 improve, 29 do not
  move (`reference/alloc/solve-2026-12-01.tsv`), so that class is mostly not an ordering problem.
  The constructs that make a variable a memory variable are listed there; none was found to fit the
  address-locator functions naturally.
- **The record of what closed functions**: `reference/MATCH-LOG.md` (`scripts/matchlog.py`, rerun by
  `rounds/close.sh`): the last 100 matches with the diff of each.
- **One worker at a time** (the maintainer, 2026-12-01); a sweep the coordinator runs is not a worker.
- **Waiting for the maintainer's ruling** (each matches, none committed): `Vehicle *s = self;` in
  `ssRunCallbackOverSetMembers`; `( y = offset.y ) +` inside an argument in `drawLinearGaugeBar`; a
  bare `char text[256];` in `ssApplyEnabledStateChange`.
### 2026-12-01: `--flow`, BSim's data-flow hashes (kuna `bsim-signatures`)

`ssm diff FILE NAME --flow`, `ssm next --flow`, `ssm similar --by flow` (`ssm/flow.py`) ask whether ours
computes what the original computes. kuna (`<kuna>`, branch `bsim-signatures`, since merged into
`borland-const-pools` of https://github.com/leechristensen/kuna; `kuna signatures`)
lifts a function, runs Ghidra's `normalize` action and hashes every value three steps up its expression
tree, every block and every root op; settings `0x09` (constants in). Ours is linked at the original's
address with every operand pointing at the original's address of its symbol (`flow.link`, a strict
`asm.linked`) and written into a scratch copy of the image; functions are batched so that no two patched
ranges overlap and none calls another (4 images for the 105 open functions).

Measured: 1,761 of 1,786 MATCH functions of 40 files link to the image's bytes exactly; the other 25 are the
folded template body at 0x00402800, whose per-type `resize` symbols have other addresses (not open work).
200 functions in one kuna process: 1.4 s. The whole open set (`reference/flow/flow-2026-12-01.tsv`): 59 s
cold (10 s collecting ours, 23 s signing originals, 26 s ours; one function, `ESBasePlugin::consoleCallback`,
has a 49 KB extent and takes 19 s), 10 s warm. Verdicts: same computation 58, same up to call arguments
8, same with other callees 1, differs 38. Of the 33 the effective-match classifier calls allocation-only,
26 are the same computation, 3 the same up to call arguments, 4 differ (a register swap that changes which
value is passed: `setupWaitRoomCallbacks`, `WeaponArray::processQuery`; and call-argument noise).
Of 16 bodies from `reference/MATCH-LOG.md` rebuilt as they were before their match, 14 said same computation
(the fix was a source shape), 2 named a re-read the fix changed (`reloadCellFrames`,
`scrollSelectionIntoView`), none was misleading. Noise found and handled: a local at another stack offset
(`same up to the frame`); Borland register arguments kuna passes to a callee whose prototype it guessed
(`same up to call arguments`); BSim does not hash call targets (callees compared apart). Vectors of matched
functions with different code collide: 46% under 32 bytes, 32% at 32 to 64, 9% at 64 to 128, 2% above 256.
`similar --by flow` indexes the 10,577 matched functions in 64 s (cached).

### 2026-12-01 (later): `--flow` under exact Borland prototypes

A worker's pass over 15 functions found where `--flow` was right (counts of member and array reads, every
time) and where it was noise. The noise is now removed where it starts, mostly in kuna (`bsim-signatures`):

- **Prototypes from Borland names.** `kuna signatures --symbols FILE` (also `decompile-all`, `functions`)
  takes lines of address and linker name, parses each name with borlandunmangler
  (https://github.com/leechristensen/borlandunmangler; calling
  convention and parameter list; `qqr` is EAX, EDX, ECX then the stack pushed first to last), and binds
  the prototype before analysis; ssm states what a name does not encode: the return kind, the implicit
  `this`, and a static's list (`ret=`, `this=`, `conv=`, `args=`), from each object's own -v records
  (`omf.Types.proc`), and the sizes of classes and enumerations passed by value (`type` lines).
  `flow.symbols_file` writes it from state/ and the objects (17,905 lines, 1 s, cached under the objects'
  stamps), and both sides are signed under it. The function itself is lifted under its own prototype (a
  `bool` result is AL, so a `mov al,K` path no longer brings EAX's stale upper bytes in), and a call to a
  declared callee passes exactly its arguments (no dead EAX/EDX/ECX: `CMDConsole::evaluate`, `$bnew( 0x27c )`,
  `__DynamicCast` with its five, `___org_memset` with its three). Found on the way: Borland passes a class
  or structure by value on the stack whatever its size (`FindButton(String)` reads it at `[ebp+8]`; the
  kuna Borland spec now says so), and returns one through a hidden pointer passed after the declared
  parameters (in EDX for a member with no others). The debug records agree with the names' parameter
  counts and conventions for all 53,437 decorated functions of the objects. Of 1,784 direct calls in 400
  sampled MATCH functions, 75.4% passed exactly the declared number of arguments before and at least
  97.4% now (none more).
- **Names of calls** come from each call's target, counted once per call (the callee note counted
  features, so a call paired with two predecessors counted twice).
- **Unresolved referents.** A feature over an operand whose symbol has no original address (ours gets a
  fake one) is set aside with everything that reads it, and so is the original's feature that is the same
  rendering with an address in that place; the line names that address as the symbol's probable one
  (`_g_ssDamageMaterials (the original's is probably 0x007372a8)`). The verdict says `unresolved set
  aside`, the table counts them (`set_aside`).
- **What is left of `call arguments`**: indirect calls only (a call through a vtable has no prototype; kuna
  passes the registers it finds, the vtable pointer among them), and only when the two lists differ as
  kuna's guesses do (a register one side passes and the other not, or a bare EAX/EDX/ECX): 0x7 against
  0x8 in one place is a real argument. Three functions land in `same up to indirect-call arguments`.
- **The frame**, over counts too: two locals' addresses computed 1 and 2 times against 2 and 1 is where
  they sit, not a re-read. A block's root op is shown with the op before it (`[after ..]`), which its hash
  covers.
- **Counts of arithmetic** (`EAX + 0x314`, no memory read) are marked: they say which address the source
  names once. Both re-reads the earlier pass found in the match log's before-bodies are of this kind.

What a worker can trust: counts of member and array reads (`LOAD`), `only` lines and block differences.
Set aside, said as such, not findings: `frame`, `indirect call arguments`, `unresolved referents`.

Measured (`reference/flow/flow-2026-12-01b.tsv` against `flow-2026-12-01.tsv`; 104 open functions, one
matched since): same computation 55 to 63, plus 3 the same once unresolved referents are set aside; same
up to call arguments 8 to 0; same up to indirect-call arguments 3; same up to the frame 3; differs 38 to
24, plus 5 that differ besides unresolved referents; `same computation, other callees` 1 to 0. Changed:
nine became the same computation because the prototypes took the dead registers and stale upper bytes
out (`WeaponArray::processQuery`, `applyWeaponLoadout`, `OrderGuard::execute`, `setOrderTarget`,
`setupWaitRoomCallbacks`, `ESNavMarker::onSimRenderQueryImage`, `loadPlaceholderSlotBitmaps`,
`WaitRoomDelegate::load`, `scheduleChatEvent`); three became the same up to unresolved referents
(`applyDamageMaterialOverride`, the `GuiActiveArray` and `HudMtrRadar` constructors); three became the
frame (`ssAreaRunPartDestructionWalk`, `GuiComboPopUp::onRender`, `loadTeamDisableSettings`); three became
indirect-call arguments (`onNewContentControl`, `drawWrappedText`, `loadVehicleDefWithInventory`). Three
went the other way, two of them right: `updateVehicleStatsDisplay` now differs where its `OPEN:` line says
it does (the original copies `maxMass` to a stack temporary), `ssChooseUnoccupiedDropPoint` passes 0x8
to a virtual call where the original passes 0x7, and `handleTargetedVehicleEvent` calls another function
than the original does (it was `other callees` before; its return now enters the features). The third,
`HudBaseCtrl::onAdd`, is kuna's guess of ECX at a virtual call (a value, not a bare register): noise.
The test set: `onNewContentControl`'s `evaluate` argument and `ssPostLoadoutActionEvents`'
`findRegistryEntryByKey` arguments are gone; `columnAtPoint`'s and `processQuery`'s stale upper bytes are
gone (`processQuery` is the same computation); `ssFormatChatEventLogLine` keeps real differences (a block
more in ours, and the original widening the byte mask to the word where ours narrows the word to its low
byte: a type in the source); `applyDamageMaterialOverride` is the
same computation once `_g_ssDamageMaterials` is set aside. Of the `spills` class 9 are the same
computation, 2 the frame and 3 indirect-call arguments, 14 still differ: in the four read
(`drawRoundedFrame`, `compareServerListEntries`, `Vehicle::colCollisionImpulse`,
`Navigation::buildNavigationGrid`) the first was the frame over counts (now set aside), the next is a
real re-read of a field through stack-passed `qsort` arguments, the last two count address arithmetic
(the source names an address once or not). `ssPostLoadoutActionEvents` and `drawMultiBitmapPanel`
differ where a value lives in a stack slot (`inRun` at `[ebp-0xd]`): kuna's view, suspected to be
upstream's alias rule for slots above an escaped local (kuna `docs/borland.md`, gap 8), not computation.
The 17 before-bodies of the match log: 15 the same computation (one with unresolved referents set aside),
2 naming the re-read the fix changed. 11 of 12 byte-identical pairs give one vector; the twelfth is a
constructor and an `operator=` our source declares `void`. The whole open set: 49 s cold (7 s collecting
ours, 20 s signing originals, 21 s ours; each kuna process loads in 0.33 to 0.40 s with the prototypes
against 0.2 s), 8.5 s warm.

Not done: kuna's rule that a register holding the vtable pointer of an indirect call (and any after it)
is not an argument (gap 7 there); x87 widths, struct copies as one copy, `movsx; cmp 1; sbb; neg` as one
comparison (gaps 3, 4, 6).

### 2026-12-01 (evening): open callees in `--flow`, three shape kinds from the round

- **`--flow` and open callees.** state/symbols.tsv lists only what matched code agrees on, so a call to a DIFF
  or REF function of another file (`ssVehicleStatsFitCaps`, DIFF at 0x00479eb4, from
  `handleTargetedVehicleEvent`) got a fake address and the features over its arguments were set aside on our
  side only (`only original: CALL loadPersistentFromMemory( .. )` lines). `flow.state_functions` gives every
  name state/functions.tsv places at exactly one address (MATCH, REF or DIFF); `flow.link` falls back to it,
  and the callee names in the report use it. Data symbols are unchanged. Over the open set
  (`reference/flow/flow-2026-12-01c.tsv`): three callees found this way (`ssVehicleStatsFitCaps`,
  `ssParseSquadOrder`, `PlayerManager::buildScoreboardColumns`); `handleTargetedVehicleEvent` is now the same
  computation. Not changed: `ssm diff`'s instruction listing still shows such a call as `call 0x479eb4`
  against `call <name>` (one instruction of the score; `ssm try` scores the same way, so the two agree).
- **Shape kinds** `boollocal` (an int read only as a truth value against `bool`; colCollisionImpulse with
  `earlyret`), `shadowdecl` (`x = e;` in a loop as a fresh `T x = e;`; buildDamageRegionNodeTables) and
  `guardpullunsafe` (in UNSAFE: the statements after `if( c ) x = k;` pulled into its arm; SimPlanet::load).
  On the pre-merge text (`--text 0f99618`): SimPlanet::load MATCH from guardpullunsafe alone;
  colCollisionImpulse MATCH from boollocal + earlyret at depth 2 (boollocal alone lowers it, 132 of 345);
  buildDamageRegionNodeTables 339/349 layout, the round's result. Over every function of src/ (no compile):
  292 boollocal, 93 shadowdecl, 487 guardpullunsafe variants, every one parses back.
- **Sweep f** (`reference/shapes/sweep-2026-12-01f.tsv`, only the three kinds, `--all`, 102 DIFF functions,
  381 s): 0 MATCH, 4 improved, all four from guardpullunsafe and none applied (each needs a person's
  reading): `WaitRoomDelegate::load` 631 to 694 exact (layout unchanged), `ESDamage::buildShapeNodeAndSequenceLists`
  78 to 80 layout (the pulled statements dereference `rec` after its null test: suspect),
  `HercPlugin::consoleCallback` 4182 to 4193, `ESBasePlugin::consoleCallback` 12522 to 12528; chains in
  `sweep-2026-12-01f.chains/`.

### 2026-12-01 (night): the series before a DIFF function, a data-base tie, four shape kinds, pool strings in `--flow`

- **A leading series placed from a DIFF function** (`Resolver._series_before_diff`, after `_callers_say` and
  `_lookalikes`, in `scan` and `tu` alike).  `_propagate` places a function only from a placed neighbour, so the
  ten header statics that open `ssHudMtrRadar.cpp` waited on the constructor after them (DIFF, 0x00516be4).  Now:
  for a module's leading functions that nothing matched, the last DIFF one among them (a DIFF from the usual
  evidence) is tried as the function after the run; the run is walked back from its address in our object's
  spacing, and placed only when every function of it passes `check` there (bytes outside relocated operands,
  relocation sites), its fixed bytes are UNIQUE_MIN or more together, no marker of the run disagrees, and no
  other module's MATCH/REF code (nor another run placed in the same step) overlaps the range.  Each is then judged
  by the ordinary rules (`Resolver._judge`, the loop `_settle` ran, factored out); a run function a weaker rule had
  pinned elsewhere (`_lookalikes` had put both `ssEcmEnabledAndPositive` and `ssThermalEnabledAndPositive` at
  0x00516b20) takes the walked address instead.  Full scan against d3556e5, every row that changed: the ten
  (`ssArmorQueryValue` 0x00516af0 .. `SSRunTimer::elapsed` 0x00516bc8) LOST/DIFF -> MATCH, two of them moved
  (`ssThermalEnabledAndPositive` 0x00516b20 -> 0x00516b64); nothing else, symbols.tsv and data.tsv unchanged.
  `scripts/test_series.py`: the radar series placed and MATCH, one byte changed in the first, a middle and the
  last function each leaves the whole run unplaced, a disagreeing marker too.
- **A tie between data bases** (fixed, found by the mutation test, seed 12): `ssFlushMissionBrief` with two
  `setSize( 0 )` statements swapped stayed MATCH.  The two blocks are byte-identical but for their `_BSS` offsets
  and the folded `Vector<T>::resize`; their operands imply two wrong bases three times each, beside the right one
  three times, and the rule flagged an operand only when its base was outvoted.  A tie is now broken by the bases
  the file's other placed functions imply (`segbase`), and every operand off the chosen base is REF.  Rerun of the
  seed: 215 effective mutants, none stays MATCH.  Rows changed: three prebuilt library members whose `src/` twin
  matches the same address, now COPY (`Glide::plugCallback` 0x00637030 and `_STCON0_` 0x0063a110 of glidesfc.cpp,
  `IRCClient::Channel::Channel` 0x0067a298).
- **Shape kinds** `callargs` (two or more once-used locals inlined together into the one call they are arguments
  of; onRender MATCH from it alone on `--text 1a9b5bd~1`), `condternary` (a flag set by if/else or ?: and read once
  in the next if, as `( c ? A : B )` there; scheduleChatEvent MATCH with `forwhile` at depth 2 on `--text
  823021e~1`), `namedtemp` (a value-class temporary argument against a local named before the statement, the name
  from the callee's parameter, and back; on `--text 2625869~1` the birth-date resize is the best of seven, +2
  layout), `retlocal` (a same-file inline's `return T( a );` against `T r( a ); return r;`: the first kind that
  edits outside the measured function; its reverse on today's esDropPointGroup.cpp drops the MATCH to 151/233, and
  its forward on that text gives the matched file back exactly).  A rewrite above the function moves its lines, so
  the climb now finds the function by its outline name when its first line moved (`Search.fname`).  Over every
  function of src/ (no compile): callargs 6, condternary 5, namedtemp 315, retlocal 5 variants, every one parses
  back.  Found on the way, in src/ (not fixed, src is not the tool's): `GuiPilotSummaryCtrl::load`'s
  `Point2I position( wrap->position.x, y );` (2625869) shadows the member `position`, so the later `resize(
  position, newExtent );` (0x004dc5bd) passes the local where the original passes the control's own position.
- **`--flow` and pool strings.** An operand into the file's own `_DATA` was linked to the base matched code
  implies plus our offset; where our string pool is laid out otherwise (a DIFF function in a file whose data
  differs), that is another literal (`buildMapObjectList`'s "Gui::MapCheat": ours 0x6f1c79, the original
  0x6f1c21), and a call both make read as two different calls.  `flow.link(.., ranges)`: an operand at a string
  literal whose bytes the original does not have there is linked to the one place in the module's data range
  (state/data.tsv) where the original has that string at a string start; none or several: left as it was.
  `reference/flow/flow-2026-12-01d.tsv` against the same table without it: one row changed, buildMapObjectList
  25/17 -> 20/12 features (still `differs`: a data table at 0x6f1bd0 against ours at 0x6f1bfc, not a string).
- Totals of the scan with all of it (`--check --base d3556e5`): 16454 MATCH 88 REF 102 DIFF 1 LOST 0 EXTRA (195
  COPY), +10 addresses, -0 regressed.  The one LOST left is the template instance `Resource<TS::MaterialList>::unlock`.
- Note for anyone measuring an older `ssm` copy: `python3 -m ssm.cli` puts the current directory first on the
  path, so run it from outside the checkout (with `SSM_CONFIG`) or the checkout's `ssm` is what runs.  And
  `scripts/mutate.py` leaves the object cache holding its last mutants: run a scan before anything that reads
  `cfg.obj` directly (`xval_old_pairs.py`).

### 2026-12-01 (late): `--solve` over every DIFF function, three shape kinds from the round

- **`scripts/solve_all.py OUT.tsv`**: `ssm alloc FILE 0xVA --solve --solve-budget 150` for each DIFF function under
  src/, smallest first (a name shared by two rows of one file at one address goes by its signature), one row each,
  appended and flushed: the score as it is, `solvable` (yes / improves / no / timeout / error), the best score,
  table entries, single changes, compiles, seconds, the lead (every change that beats the code as it is, as
  `--solve` prints it) and the candidates the best change names with their counted uses, priority, register and
  the original's.  `--resume`, `--module`, `--only`, `--limit`, `--timeout` (900 s; the run's process group is
  killed and `wineserver -k` run on its lane's prefixes: checked with `ps` after forced 75 s timeouts, nothing
  left), `--parallel N` (each run in its own lane from `--lane-base`, default 20, clear of shapes_all's 1..P: alloc
  already kept prefixes and scratch per SSM_LANE, and winedbg's port is whatever it offers on its own pty).
- **Where `--solve` spent its time** (onRender, populateDisplayModeLists): n live entries give about n^2 single
  changes (1,043 and 293), each a whole-file compile under the debugger, 400 compiles before the first output.
  `ssm alloc --solve-budget N`: the changes about candidates whose register differs from the original's (and
  their neighbours) first, N compiles at most, `best so far` printed as found, and `the candidates named:` after
  the verdict (reference/BCC32-ALLOCATOR.md, end, has the measurements).  On the five test functions: three MATCH
  (`playingAnimationsChanged` and `Damage::repair` in 9 compiles each, `HudDlgChat::onKeyDown` in 97), two leads
  (onRender 196 -> 236 of 390, populateDisplayModeLists 173 -> 198 of 229).  `score` now scores the unit of the
  table's own assembly name.
- **Shape kinds.** `sharedcounter` (loops' own counters as one `Int32 i;` above them, the later loops' renamed; a
  helper `T x = e;` in two loop bodies as one bare declaration above the first loop or after the leading
  declarations; the reverse, a shared counter per loop, is loopvar's, also offered under this name).  loopvar
  joined only counters of one name, and mergevar never sees a for-init's declaration (it is no statement node) and
  refuses `i`/`j` as different names.  `ifchain` also: a run of continue (or a void function's `return;`) tests
  nested one level, `if( !a ) { if( !b ) continue; if( c ) continue; } rest`, as `if( a || ( b && !c ) ) { rest }`
  (flat tests in the run join with `&&`), and back where the if ends the loop body; the truth tables are checked by
  enumeration in test_shapes.py.  `compound` also `x += e` -> `x = e + x` (+ and * only; the forward `x = e + x ->
  x += e` was there, labelled as `x = x + e`).  Over every function of src/ (no compile): sharedcounter 117 counter
  joins, 67 helper declarations, 145 counters split; nest gates 3, reverse 108; commuted compounds 2,294 new (`x += e` ->
  `x = e + x` 1,844, `*` 450: the bulk of the new variants; the forward, already there, 319); every one parses back.  On the pre-merge text of `buildShapeNodeAndSequenceLists`
  (`--text 105b649~1`, 55/78 of 176): sharedcounter alone 124/131, then compound 128/135 (from a seed: the
  function is under 70% layout-blind, so the climb takes single rewrites only); the nest gate is generated
  exactly as the matched source writes it but does not raise the score on its own: the rest of the match was
  `new Damage::Configuration`, which no kind writes.  On columnAtPoint's pre-fix text the two `right`s give the
  committed declaration (after the leading declarations) and one above the first loop.

### 2026-12-01 (after the solve round): alloc's defects, bcc32's arm weights, three forms

- **`ssm alloc` defects** (from the round that matched `populateDisplayModeLists`). Each run's scratch is now
  `alloc[-LANE]/PID/` (`alloc._run_dir`), removed at exit, and a killed run's by the next run in the lane: two
  `--solve` runs started together in one checkout both finish (before: `FileNotFoundError` on the other's `.gdb`,
  reproduced with HEAD's copy). `--sub OLD NEW --solve` compiles the variant in every solve compile (before: the
  table was the variant's, the scores the file's; `Reactor::capacity` with a plain `b` local: as it is 7 of 15 before,
  5 of 15 now, as `ssm try` gives). An address names a file-static function (`ssAddVehicleQuotaAtTier`, 0x004f0c48:
  state/ names it plainly, the listing mangled; `live.select` pairs them by `unit_named`, as the scan's units are).
  `scripts/test_alloc.py` checks all three (two solves at once as two processes).
- **The counting rule, measured** (`reference/BCC32-ALLOCATOR.md`, "Counting"; probe functions appended to a small
  file and `alloc.table` on the text): only the statement an `if` controls is halved. Its `else` (after a `break`
  arm or not), a `?:`'s arms and the right side of `&&`/`||` count at the weight around them; a `switch` arm counts
  `w/k + 1` for k arms (k one more without a `default`). The worker's reading of `Damage::repair` was right and is a
  special case: the model now gives `link` 30.01 as the compiler does, and every named candidate there but `this`
  (the implicit-use estimate) the compiler's count. `live.ELSE_HALVED`, `EXPR_ARMS_HALVED`, `SWITCH_AT_W` give the
  old rule back for measuring. Agreement of the model's order with the compiler's sorted table on the rows of
  `reference/alloc/solve-2026-12-01.tsv` (29 give a table today; pairs of named candidates with a positive priority
  in both): first 20, 79.5% of pairs and 2 of 20 full orders before, 85.1% and 2 of 20 after (else alone 80.6%, ?:/&&
  alone 79.6%, switch alone 83.0%); all 29, 81.2% / 5 to 86.5% / 5. The 89% / 9 of 20 recorded with 5fd79c5 was
  another set and count, not kept; this one is in the scratch of the session that did it, not the repository.
- **Shape kinds.** `casesink` (the work after a switch ending a loop body into the one arm that breaks, `default:
  continue;` dropped or kept, and back), `getterlocal` / `getterlocalunsafe` (a getter a `?:` calls twice as a pointer
  local typed from its declaration; unsafe unless the getter is an inline `return member;`, and the pair form, both
  locals then both uses, is unsafe when the second read moves past calls), and `earlyret` inside the function's last
  arm, before a closing `return;`/`return K;`, and with K&R braces (`body_lines` takes `if (c) {` .. `}` now: the
  onRender site was refused as "not on lines of its own", not for its nesting). On the pre-fix texts: populateDisplayModeLists
  (`--text c2bd8f6`) casesink alone 173 -> 198 of 229, getterlocal alone 175, the pair alone 161 (lower), onceuse
  174; `--shapes casesink,getterlocalunsafe,onceuse --climb --beam 3` MATCH in 3 steps (9 compiles: casesink first,
  after which the pair raises 198 -> 220, then onceuse), and `--shapes all,getterlocalunsafe --climb --beam 3` too
  (247 compiles, 37 s). `--depth 2` does not find it: it pairs only the singles that raise on their own. So the climb
  does compound a kind that loses alone, when another step first makes it pay; depth does not. onRender (`--text
  856b43e^`) earlyret 196 -> 290 of 390 (the worker's 298 adds `+= step`). Over every function of src/ (no compile):
  earlyret 6,970 -> 8,083 variants, casesink 14, getterlocal 0 (its one site is fixed), every one parses back.
- `scripts/test_live.py`'s one-to-one case is skipped since 2427795: `playingAnimationsChanged` keeps `changed` in
  EAX now, as the original, so there is no slot to pair (it failed at HEAD already). `scripts/test_sweep.py scores`
  fails when another `ssm try` runs in the same checkout at the same time; alone it passes.

### 2026-12-01 (after onRender matched): addrtemp, the cut in `--solve`, two batch defects

- **Shape kind `addrtemp`**: a value-class local (`T name( args );` or `T name = T( args );`) whose one later mention
  is `&name`, a whole argument of a call in the next statement -> `&T( args )` there, the declaration gone; and back
  (the local named as namedtemp names it: the callee's parameter, else the type, unique in the function).  It shares
  namedtemp's helpers (`Gen._temp_sites`, `_once_locals`, `_temp_name`; namedtemp's variants over src/ are the same
  316, byte for byte, before and after the refactor) and its refusals (another call in the statement, increments,
  nested assignments).  On the pre-fix text of onRender (`--text 127ce83~1`): addrtemp alone 298/387 layout (+1);
  `--shapes addrtemp,sharedcounter` generates no sharedcounter variant (both counters are `i`: same-named counters
  are loopvar's); `--shapes addrtemp,sharedcounter,loopvar --climb --beam 3` MATCH in 2 steps (7 compiles: loopvar
  381/389, then addrtemp).  Over every function of src/ (no compile): 146 variants (85 forward, 61 back), all parse
  back; refused 17 another call, 2 a call could change the arguments, 2 `&x` not a whole argument.
- **`--solve` at the 31-entry cut** (reference/BCC32-ALLOCATOR.md, "The cut"): when the best single change takes an
  entry above the cut out of a table over 31 entries, the solve compares the object (SHA-256 now kept per compile)
  with those of the other entries above the cut taken out so far, and takes out up to three more (nearest the cut,
  named first; three compiles of the budget kept for it) when fewer than two gave the same.  Two the same: the lead
  reads "the table has N entries and only 31 take part: one candidate fewer gives .. (removing X, Y or Z each does;
  W, #31, then enters at position 31): merge two variables .. or drop a local read once"; `the cut:` lists each.
  On onRender's pre-fix text (127ce83~1, given to `alloc` as one `--sub` of the differing span; `--solve-budget
  150`): 298 -> 351/390 from taking out surface; number, i, orders, last, the other i and pilot, each taken out
  instead, gave the same object (all already among the single changes: no extra compile), this, font, slot,
  title, first and bitmap another; the lead names the cut, `<temp>` #31 entering.  A first version that asked
  "none gives another" did not confirm it (pilot the same, bitmap and first another): entries with a register
  of their own change more than the count, so the rule is two others the same.
  `scripts/solve_all.py`: column `entries_cut` (the entries when over 31).  test_alloc.py: synthetic tables with the
  compile replaced (any one out the same; only one entry's; 31 entries; no budget left).
- **`KeyError: 'SORTED'`** (solve_all row of `ESCSDelegate::onConnectionError`, 10 s): not reproduced (two runs as the
  batch runs it, twelve table reads in three lanes at once: all dump SORTED; a function with no candidates gives an
  empty SORTED, not a missing one).  So the second, dumping, debugged compile returned no table, fast: most likely
  winedbg offering no connection (a lane's wineserver still exiting from the first run).  `table()` now runs it again
  once, then reports "the debugged compile gave no table .. twice: <winedbg/gdb's last lines>" (gdb's stderr is kept
  in the log now); an empty table says "no register candidates: nothing to solve" (solve_all: `no`, that note).
  Reproduced by making the dumping run fail (test_alloc.py, a replaced `alloc.run`): the old code raises KeyError.
- **`scripts/solve_all.py --retry`**: reruns OUT's `error` and `timeout` rows and puts each new row in its old place
  (the file rewritten whole through `OUT.retry` as each finishes; header, other rows and order kept; a file without
  `entries_cut` keeps its columns).  Checked on a copy of two rows of the running batch's file: the KeyError row
  became `no` (budget 10), the `yes` row byte for byte.

### 2026-12-01 (after the scratch round): `alloc --scratch`, readlocal, condassign, chainsplit, the size guard

- **`ssm alloc FILE NAME --scratch`** (reference/BCC32-ALLOCATOR.md, "The scratch registers", has how): the code
  generator's picker (0x412464) logged under winedbg's gdb with `-O-S`, each request with its round before and after,
  who asked, the instruction that uses it, its source line and the original's register there; then the first request
  where ours and the original part and what the round says ("the original's value here is requested as {EAX}: ..
  name it", one request more or fewer since the last restart at <instruction, line>, a restart, or not explained),
  the requests that only carry that shift on (inherited) and up to ten later independent divergences.  `--sub` gives
  a variant's.  `NAME` `*`: every request of the file against the rule (ssHudMtrRadar.cpp: 2,841, none off, as the
  research found).  `live.aligned` / `live.pairs` are `against`'s alignment, factored out for it (test_live.py passes).
  reference/alloc/scratch-probe/ is gone.  test_alloc.py: `section_verdict` (synthetic logs: candidate, one more, one
  fewer, inherited, unknown) and `section_scratch_log` (processEvent on its text before efab1e5, the three lines of
  the fix reversed: the first divergence is line 131, ours EDX, the original EAX, "candidate .. name it"; the matched
  text: none).  The open ones: `HudDlgPrefPopUp::onMessage` parts at the `&&`'s bool (#21, ours ECX, the original
  EAX: a candidate), `WaitRoomDelegate::preRender` at the team byte (#28, ours EAX, the original ECX: one request
  more since fillIdentity's `lea edx,[esp+0x8]`, line 442).  About 30 s a function (two debugged compiles, one plain).
- **Shape kinds `readlocal` and `chainsplit`** (the round's forms).  `readlocal`: a member, element or cast-member read
  (`o->m`, `a[ i ].y`, `static_cast<T *>( e )->m`, a bare member of the class) that is the right side of a store
  through another object, a whole call argument, both arguments of one call, or one side of an `if`'s one comparison
  -> `T v = <read>;` just before the statement, typed from the member's declaration (refused when not in view, or not
  a scalar or pointer), named after the member without `m_` or else its last word (`teamMask` -> `mask`), never a name
  the function uses bare; among case labels `T v; v = <read>;`; a local of that name and type declared earlier and
  not mentioned again is assigned again (onAdd's `size = ..[ 1 ].y;`).  Refused: another call in the statement
  (arguments run right to left), an increment, `&&`/`||`/`?`.  The first 24 sites of a function.  The reverse is
  onceuse's (it also names a read once as an argument or compare, but no element, cast or store; a body both
  generate is kept under the kind that ran first).  `chainsplit`: `X->a( .. )->b` split at `T *a = X->a( .. );`, T
  the callee's declared result (a type declared inside its class written with the class and namespace,
  `TS::ShapeInstance::NodeInstance`; a reference or object result refused), named after the callee without `get`,
  else after the type; and the join, a pointer local initialised from a call chain and used once, in the next
  statement, followed by `->`/`.`.  The inner chain of another chain's object is not split (the outer calls count as
  other calls).  **condassign's reverse already exists**: asgncond's merged form `T x; if( ( x = e ) .. ) -> T x =
  e; if( x )` (108 sites over src/); no new kind.  Over every function of src/ (10,212, no compile): readlocal 7,004
  variants (4,081 call arguments, 1,906 compared operands, 1,011 store right sides, 6 both arguments, 33 assigned
  again; refused 2,985 not a scalar or pointer, 2,249 the name taken, 1,524 type not in view, 1,504 another call,
  726 an increment or decision, 103 not on its own lines, 57 past 24), chainsplit 914 (777 splits, 137 joins; refused
  692 callee not in view, 374 another call, 314 not a pointer, 247 increment/decision, 56+23+3 joins), asgncond 3,315;
  every variant parses back.  Climbs from the pre-fix texts (`--shapes readlocal,chainsplit,asgncond --climb --beam
  3`): processEvent (`--text efab1e5^`) MATCH in 1 step (3 compiles), HudMtrSelectPopUp::onAdd (`d04468f^`) MATCH in 2
  (the pair, then `y` assigned again; 15 compiles), applySelectedResolution (`f6ae74c^`) MATCH in 1.  The turret
  (`3b03de6^`) does not: readlocal's mask is the one step (183 -> 185); after it the getNode split compiles to the
  same function (a neutral step with no lower distance, so not taken) and the declared `shape` alone is 182; the
  three together are MATCH (checked with `--with`), so the climb would need the neutral split as a step.
- **The climb's step rule** (`search.improves`, used by the step selection, the best so far and `--depth`'s raising
  singles): a MATCH, or a higher exact count with the layout-blind count not lower, is a step; a rise of the
  layout-blind count alone needs a lower graded distance and a length no further from the original's; where the
  length moves further away, an exact rise larger than the layout-blind one counts as layout alone (the excess is
  addresses and offsets that happen to agree).  A beam's neutral step (the same counts) needs one of distance and
  length nearer and the other no worse.  `asm.distance` charges a conditional jump paired with the inverse condition
  `DIST_FLIP` (8, two missing instructions) where it charged 3; the scored-diff cache is keyed by `trial.DIFF_VERSION`
  (3) so old distances are not reused.  On the refused chains (today's text, which is the pre-fix one): 
  `GuiPilotSummaryCtrl::load` 0x004dbd40 (splitvar `ctl` -> `controlWithTag`): 519/592, 2244 bytes, dist 78 ->
  542/598, 2258 bytes (the original 2241), dist 55: exact +23 against layout +6 with the length 3 -> 17 bytes off: no
  longer a step (before: a step).  `buildDamageRegionNodeTables` 0x00469ee4 (derefhoist then cacheunsafe): 339/349,
  1216 bytes, dist 282 -> 345/352, 1236 (the original's length), dist 283 -> 348/366, 1267, dist 196: both steps are
  still taken (the first brings the length to the original's; the second raises the exact count by 3, less than the
  layout-blind 14, and lowers the distance), so the rule as specified does not refuse that chain; refusing it would
  need "a length moving away is never a step short of MATCH".  No flipped jump was seen in either chain's hunks.
  test_sweep.py `guard`: the rule on these rows, the flip charge, and stub climbs (beam 1 and 3) that keep the body
  when the only rise moves the length away and take it when the length stays.

### 2026-12-02: `--scratch` follows the buffer, `--probe-accessor`, six shape kinds from the history

- **`alloc --scratch`'s three defects** (reference/BCC32-ALLOCATOR.md, "The scratch registers").  (a) The code buffer
  (0x4a090c: write pointer, +4 limit, +8 base, +0xc size) is a growable array: a write past the limit (0x4223c0 ->
  0x40c704) doubles and reallocates it.  The log kept absolute pointers, so after the first reallocation in a
  function past 0x400 bytes every request sat at a "negative" offset and paired nothing, and the next dump spanned
  another heap block (esNavMarker onSimRenderQueryImage: 5 of 93 requests with a known register, then the vacuous
  all-agree verdict; loadPlaceholderSlotBitmaps "291 of 32177 buffer instructions").  Every position is now an
  offset from the base; where the log still loses the buffer (an offset before the function's start, a jump of more
  than 0x4000 bytes, a smaller buffer, another function started first) it says so at that request and judges
  nothing after it.  After: onSimRenderQueryImage 89 of 93 known, first divergence #78 (line 304, a candidate);
  setSelected 466 of 475, first divergence #168 at line 809 (`stat->m_enabled = !oversize;`, ours ECX, the original
  EAX: a candidate; `--probe-accessor` there: none of 22 sites raises the score).  (b) The picker's breakpoints are
  armed only from the chosen proc's 0x418db3 to its 0x41984d (the body generated, before the prologue goes in
  front), disabled otherwise.  ssGuiEncyEntry 0x00502bac: 14 min 17 s, 37,108 lines before; 8 s, 145 lines after;
  ssHudMtrCommand 0x005293ac: over an hour before (reported), 11 s after (load 7 to 9 on 8 cores, the solve batch
  running).  `'*'` (every function) has its own script: ssHudMtrRadar 2,841 requests, none off, 50 s.  (c) A zero
  (`xor r,r` of a broad request) is read from the store that uses it, paired with the original's store at the same
  offset (the only one within 16 instructions), else no register and the line says why: loadPlaceholderSlotBitmaps'
  largeB/tag1 now give EAX/EDX as the bytes do.  (d) The candidate's advice names `bool v = p->inlinePredicate();
  if( v )` and the class's inline.  test_alloc.py: `section_lost` (synthetic logs: a reallocation followed, the four
  ways to lose the buffer, the verdict and its line), `section_zero_store`.  Also fixed: two runs setting up one wine
  prefix at once (bcc.prefix_up under a file lock; the second failed with FileExistsError on a fresh checkout).
- **`ssm try FILE NAME --probe-accessor`** (trial.accessor_probes): each read `p->m`, store `p->m = e;` and element
  read `p->v[ i ]` of another object's scalar or pointer member (not `this`'s, not a call, not `&p->m`, a compound
  store or an element store; `r.m` only through a reference), the first 30 in source order, through a one-line
  member inline of a class derived from the member's, injected above the function (`struct ssmProbe_m : C { T get()
  const { return m; } };`, `static_cast<const ssmProbe_m *>( p )->get()`).  A member inline, not a free function: a
  free `static inline` setter of two parameters gave addHudElement a stack slot more (419 bytes against 409); the
  member form gives the original's.  Reported as the other probes: the sites that raise the layout-blind (or exact)
  score, by how much, the byte size against the original's, and the class's own one-line accessor when it has one
  ("the class has `setWatchedVehicle()`: use it"), else "a new one is a judgement: look for it in Tribes"; never
  applied.  HudManager::addHudElement on 8c54938^: 3 sites, the m_watchedVehicle store MATCH (+6), first.
  test_shapes.py `section_accessor_probe` (no compile).
- **Shape kinds** (not generated before: commute does `2 * x` <-> `x * 2` only; elsereturn the else before a final
  return; readlocal reads, not calls; indexwalk only a plain start stepped in the increment or `*p++`): `ctorinit`,
  `deadreturn`, `zeroinit`, `pointerwalk`, `shiftmul`, `predlocal` (the shapes.py head says what each does).  Over
  every function of src/ (10,252, no compile): ctorinit 237, deadreturn 3,462, zeroinit 304, pointerwalk 298,
  shiftmul 508, predlocal 102; every variant parses back.  From pre-fix texts: pointerwalk alone takes
  readQuotedField (bc47e7d^) to MATCH; it also gives the indexed form of inspectRead (277ab8b^, the for header's
  pointer), updateAndReapEntries (bccd5f0^, a do loop) and ssAddVehicleQuotaAtTier (b6fec0c^, both header pointers);
  predlocal alone takes HudDlgPrefPopUp::onMessage (2385a68^) to MATCH.  Not generated: a `do { } while( ++p < end )`
  whose test is the pointer.  kinds.tsv does not list the new kinds yet (the climb tries them after the learned ones).

### 2026-12-02 (later): `alloc --frame`, the cut both ways, two `--scratch` verdicts, three shape kinds, destructors

- **`ssm alloc FILE NAME --frame`** (reference/BCC32-ALLOCATOR.md, "The frame (stack slots)", has the breakpoints and
  the rules): the research session's frame.py/framelog.py folded into `alloc.py` (`frame_log`, `parse_frame`,
  `frame_slots`, `frame_pairs`, `frame_verdict`, `render_frame`); reference/alloc/frame-probe/ is gone.  Armed only
  from the chosen proc's counting walk to its body's end.  Every home in allocation order (offset, size, record or
  `<temp>` with the lines of ours that use it, why: a float, an aggregate, address-taken, volatile, over 4 bytes,
  `BELOW THE CUT (#k of N)` from the sorted table dumped before the cut, an evicted candidate, a parameter homed), the
  expression temporaries by offset (depth, trees, lines), homes + high-water mark = total, each beside the
  original's offset through `live.aligned` (each paired instruction's stack operands; "not safe" under two thirds
  agreement).  The verdict: the first home that parts ("the original has a 4-byte home before X", with the
  original's first instruction on the missing bytes and ours paired with it; "ours has one record more before Y: Z
  has no counterpart", Z marked when below the cut; "Y is an expression temporary in the original and a home in
  ours"), then the temporaries, else "the frames agree slot by slot" or the totals differ.  On the three open ones:
  ssVehicleStatsFitCaps "the original has a 4-byte home before `have`"; GuiComboPopUp::onRender "ours has one record
  more before `r`: `<temp>` (line 234, the last drawBitmap2d) .. BELOW THE CUT (#31 of 65)"; WaitRoomDelegate::load
  "the original has a 4-byte home between `<temp>` (line 613) and `<temp>` (line 616) .. the original's first use of
  [esp+0x14]: `mov [esp+0x14],ebx`, ours there `mov eax,ebx`".  About a minute each.  test_alloc.py:
  `section_frame_verdict` (synthetic layouts: a home more in the original, one more in ours below the cut, an ESP
  frame, a temporary in the original, all agree, totals differ; parse_frame/frame_slots on a synthetic log),
  `section_frame_open` (FitCaps under the debugger); `section_frame` kept.
- **The cut the other way** (`alloc.say_below_cut`): a best `--solve` change "X must not be a register candidate"
  for X inside the cut of ours, X a `<temp>` or a light named local (under two uses, or #15 on), the one-fewer reading
  not confirmed, adds `the cut, the other way: X is #k of N in ours and may fall below the cut in the original: ..
  at least 31 - k more candidates ranked above it .., or X weighs less there; ranked just below it ..`.
  test_alloc.py `section_cut` (synthetic: a `<temp>` at #28, a light local, a heavy one not said, below the cut or not
  a removal not said, an optimizer temporary not said).  Manual check: `bin/ssm alloc src/game/code/
  ssWaitRoomDelegate.cpp 0x0053f410 --solve --solve-budget 80` gave no change better than the code as it is (77
  compiles of 2,786 singles; 631/1012), so the line did not fire there; with a bigger budget, look for a `<temp>` of
  the chassis loop's `(*defs)[ i ]` (the index copy at the original's [esp+0x14]) taken out.
- **`--scratch`'s verdict, two refinements** (from the worker round's misleading verdicts).  (a) A "candidate" where
  one request fewer since the restart also gives the original's register adds "or the value requested just before it,
  #N at line L (`text`, `instruction`), is the candidate: a call's object or argument named as a local".
  applyWeaponLoadout on d6e22d9^ (the fix reversed with `--sub`): before, "#81, line 818 .. candidate .. name it";
  now the same plus "or the value requested just before it, #80 at line 810 (`( (Vehicle *) o2 )->clientRenderImage->
  clearMaterialOverrideActive();`, `mov eax,DWORD PTR [eax+0x598]`), is the candidate".  (b) A divergent `setcc` or
  `movzx/movsx` of a byte whose original register is EAX, which the round cannot give: "candidate" with "a
  comparison's result named as a local of the field's type (`UInt8 v = ( a == b ); obj->field = v;`)".
  OrderGuard::execute on ece5a97^: before "not explained by the round: ours EDX from the round {} .. the original
  EAX"; now that.  test_alloc.py `section_verdict` (synthetic logs for both, and the plain-load and byte-widened cases).
- **Shape kinds**: `readlocal` also names a call's object (`X->member->f( .. );`, X a member chain or `( (T *) e )`,
  in a block or an unbraced arm, then braced); new `resultlocal` (`p = (T *) f( p );` -> `T *r = ..; p = r;`) and
  `fieldlocal` (`obj->field = ( a == b );`, `!x`, `a && b`, `c ? 1 : 0` -> a local of the field's type; a byte field
  both `UInt8` and `bool`).  `ssm try FILE 0xVA --shapes KIND --text REV` on the pre-fix texts: applyWeaponLoadout
  (d6e22d9^, readlocal) MATCH (265 -> 277), setTrackedTarget (1cdddd8^, resultlocal) MATCH (351 -> 355),
  OrderGuard::execute (ece5a97^, fieldlocal) MATCH with `UInt8` (218 -> 232; `bool` 223).  For them the type lookup
  learned three things (shapes.Types): an anonymous union's or struct's members are the class's (`union { void *raw;
  VehicleRenderImage *clientRenderImage; }`), a class defined outside its outer class (`class Vehicle::OrderGuard :
  public Vehicle::Order`) is indexed by both names, and a comment between a class's name and its `{` no longer hides
  it (`_CLASS`, `_nested`).  Those widen what every typed kind sees.  test_shapes.py `section_match_round_kinds`
  (positives, refusals, the three pre-fix texts).  kinds.tsv does not list resultlocal/fieldlocal yet.
- **The destructor check** (`ssm outline FILE --emitted`, last section; `units.destructor_check`): each constructor
  or destructor the object emits as generated or header-inline code its own code reaches, placed (in this unit's
  range or another module's place) or not (then the unit's unclaimed original function starts, from state/ and
  ghidra_functions.txt); each destructor the source defines explicitly and empty, its verdict and the room its matched
  neighbours leave ("no room for its N bytes: the original has no explicit destructor here").  It says what it
  cannot tell (an explicit empty destructor and the generated one compile alike; which module lays out a generated
  one).  test_units.py `test_destructors` (FearGuiBitmapCtrl.cpp, and a synthetic unit with and without room).

### 2026-12-02 (night): import thunks named, overloads told apart, stepping pointers, induction in the model, folding kinds

- **Import thunks** (`pe.Image.import_thunks`, `thunk_names`; `omf.impdefs`).  Reproduced: `ssm diff
  ssServerCommands.cpp 0x004b16a4 --class` said "the original calls more: A x3; ours calls more: <SearchPathA>,
  <GetDiskFreeSpaceA>, <CreateMutexA>": the original's calls went to 0x006c5e28/0x006c5d2c/0x006c5ca2, the
  `jmp dword ptr [IAT slot]` thunks of those very APIs, which state/symbols.tsv did not name (no matched code
  calls them).  Now the image's import directory names its 314 thunks (each `FF 25` at a relocation site holding
  an IAT slot), by the names import32.lib's IMPDEF records give our objects (`SearchPathA`; `_wsprintfA` for
  USER32's cdecl wsprintfA) and the entry's own name: `load_symbols` adds them (and drops a name the matched code
  had put on another entry's thunk), so every `rev`, the instruction diffs, `--class` and `--flow`'s symbols file
  (flow.VERSION 3) name them; the resolver settles each thunk's names by the image (no vote), takes a thunk's
  address out of every other name's votes, and calls a reference landing on a thunk that is not its own symbol's
  REF.  Before, a file judged alone that called the wrong import was MATCH (the call voted the name onto the
  thunk): scripts/test_imports.py (the GetTickCount call of TheTeamDelegate::onNewContentControl renamed to
  GetVersion, then to a name no import has: REF, and MATCH with the old code).  `scan --check --base 9a8f119
  --out`: +0 / -0; four rows changed, MATCH -> COPY: cw32mt's WMKDIR.C `__wmkdir` (0x006bef90), _WACCESS.C
  `__waccess` (0x006bf08c), __WOPEN.C `___wopen` (0x006bf1f8), WUNLINK.C `__wunlink` (0x006bf3f8): the wide
  variants, byte for byte the narrow ones, had matched at the narrow ones' addresses with their CreateDirectoryW /
  GetFileAttributesW / CreateFileW / DeleteFileW calls voted onto the A thunks; the narrow members keep MATCH there.
  No REF row became MATCH: in a full scan the matched callers' votes had named every thunk some matched code calls.
  mutate.py 12 3: 214 valid mutants, none MATCH (string 55 REF; constant 66 DIFF; callee 25 DIFF 8 REF; reorder 59
  DIFF 1 REF).
- **Overloads in the diffs.**  `strstr` in that function: the runtime's `_strstr` is placed (STRSTR.C matched at
  0x006b9050) and so are the two C++ overloads (__strstr.ASM, `@strstr$qpxct1` 0x006b8efc, `@strstr$qpcpxc`
  0x006b8f01); ours calls the `char *` one, the original the `const char *` one, and both printed `<strstr>`, so
  the diff hid it (the bytes differ, the text did not).  `asm._sides` now prints two addresses that print alike
  with their address (`<strstr@0x6b8efc>`), and `asm.demangle` reads Borland's `t1` back-reference (`strstr(const
  char*,const char*)`).  For the source: `csd` there wants `const char *`.
- **Stepping pointers in `--class`** (`classify.stepping`, `stepping_report`; the lessons/control-flow.md
  checklist): each loop's loop-carried register or stack dword stepped and dereferenced, classified; ours listed
  when its classification differs.  On the research's functions: readQuotedField, WeaponArray::inspectRead
  (`[esp+0x10]` and ESI beside the memory counter `[esp+0x8]`), updateAndReapEntries, ssAddVehicleQuotaAtTier
  (constant counts: no guard), drawHeaderCell (`[ebp-0x20]`, step -1) the compiler's; ProfileDelegate::onMessage,
  GuiPilotSummaryCtrl::load, HudDlgChat::onKeyDown the programmer's (no counter).  test_sweep.py classify.
- **The induction model** (`live.induction`, behind `live.INDUCTION`, left **off**): in a for/while loop (no do)
  whose counter is a local stepped by a constant, `a[ i ]` / `a[ i + k ]` (a not assigned in the loop, not
  `&a[ i ]`, `o->ptr[ i ]` only with no call in the loop) is no use of a or i; one unnamed pointer per base,
  `init + accesses` at their block weights, priority doubled (rows `<ptr a[ i ]>`, kind temp).  It reproduces the
  probes (pointer 10 / i 9; `g2( p[ i ], i )` i 13; three fields 26: test_live.py `test_induction`).  Agreement with
  the compiler's sorted table (pairs of named candidates with a positive priority in both, the HANDOFF entry of
  "after the solve round"'s measure; scratch scripts, not kept) over the 93 rows of
  reference/alloc/solve-all-2026-12-01.tsv, all of which give a table today: off 7,804 of 9,966 pairs (78.3%), 23
  full orders of 92; on 7,795 of 9,949 (78.3%), 23.  The 28 of those that are rows of solve-2026-12-01.tsv: 84.3%
  / 5 full against 84.4% / 6.  26 functions' models change; no gain, so the flag stays off.  The named pairs barely
  move because the pointer is unnamed and the counter's lost uses rarely cross another named candidate.
- **Shape kinds.**  calllocal (new; drawHeaderCell on d242bcc^ MATCH only with the declaration taken into the for,
  which the kind also generates; drawWrappedText on ce664d0^ MATCH, through `Resource<GFXFont>`), floatrecip,
  floatassoc, decrcmpunsafe (UNSAFE), structcopy's corners and set() stores (GuiComboPopUp::onRender on 1836004^:
  `q3 = r.lowerR` 225 -> 283/285, `p1.set( .. )` alone 221; together MATCH, checked with `--variants --combine`).
  The climb does not find that pair: lowerR's rise is +58 exact against +11 layout-blind with the length 2 bytes
  further from the original's, which `search.improves` counts as layout alone and refuses.  INERT now: compoundint
  (compound on an integer destination) and mulfold (`x * 2` / `x << 1` / `2 * x`, a product's constant factors).
  Over every function of src/ (10,218, no compile): compound 6,499 -> 4,635 (1,864 now compoundint), shiftmul 508
  -> 144 (364 now mulfold): 2,228 variants fewer per sweep; calllocal 424, floatrecip 20, floatassoc 10,
  decrcmpunsafe 332, structcopy 1,553; every variant parses back.  No kind generated float-literal suffix variants.
- **rounds/diff.md** steps 5 and 6 rewritten in the order the week's tools have worked (bytes first, `--flow`,
  `--class`, the climb, the signs; then live, `--solve`, `--scratch`, `--frame`, the cut both ways with the
  locator method, the catalogue in lessons/registers.md and lessons/frames.md): 130 lines.

### 2026-12-02 (late): files compiled after a predecessor (`after`), two shape items

- **The finding.**  bcc32's scheduler never clears its decoded-instruction records; a window that does not end in
  a barrier reads the record one past its end, left by a longer window in an earlier function or an earlier FILE of
  the same bcc32 run (reference/BCC32-ALLOCATOR.md, "The state across windows, functions and files").
  `SimGui::GuiActiveArray::GuiActiveArray` (0x004f8490, ssActiveArray.cpp) is DIFF 33/36 compiled alone and MATCH
  compiled after ssGuiChatController.cpp (its link.order predecessor) in one run; no source form gives it.
- **The setting** (maintainer's decision): `ssm.json` `"after": {FILE: PRED}` (paths under src; chains allowed, cycles and
  two files of one name in a run refused).  `bcc.chain`/`bcc.command` build the one command line every compile of a
  listed file uses: the scan's object (`compile_one`), `tu`, `diff`, `data`, `try` (a variant after the unmodified
  predecessor, by absolute path; no precompiled header for a listed file), `live -S`, `alloc` (the predecessors'
  procs and allocator runs come first in the run's counts: `alloc._proc_offset`; table, `--solve`, `--frame`,
  `--scratch` checked on the constructor).  The run goes to a scratch directory and only FILE's object is kept.  The
  predecessor's directory is appended to the include path after FILE's own (first match wins, so FILE's headers
  resolve as alone).  Cache record: `"after": [[pred, its headers]]`, in the stamp; `fresh` also compares the chain;
  `seed` rewrites the paths; `after_key` goes into `ssm try`'s cache key.  `tu`/`try` of a predecessor print "N.cpp
  is compiled after this file: its verdicts are not re-judged by ..."; `scan --quick` gates the dependent because
  its stamp changed (it is recompiled, so it is in the pending set).  `ssm link` links the cache: test_link passes.
- **What else differs** between a file compiled alone and after another (scripts/test_after.py, OMF record by
  record): for the proven pair one LEDATA record of `_TEXT` (the constructor's tail, 8 bytes) and the LINNUM record
  placing it, nothing else; for engine/SimGui/code/ssGuiActiveTextEdit.cpp after game/code/ssInterp.cpp (another
  directory) and game/code/ssCameraOrbit.cpp after game/code/main.cpp, the object is byte for byte the one alone.
- **The evidence rule**: `bin/ssm after FILE PRED [--write]` (ssm/after.py) judges every function both ways as `tu`
  does; "accept" when at least one is better (verdict, then instructions agreeing) and none worse or unpaired.
  `ssm scan` (full) notes a listed pair that no longer changes anything, or no longer only improves.
- **Tree-wide** (scripts/after_all.py, 7 workers, ~10 minutes; `reference/alloc/sched-probe/after-all.tsv`): all 559
  `.cpp` modules of link.order with a `.cpp` above them, against that one (19 have library members or `.asm`
  between): **only the constructor changes**, in either direction; no MATCH function depends on being compiled
  alone; the rule accepts only the proven pair, which is the one listed.
- `scan --check --base 7d9f2db`: +2 / -0; rows changed: 0x004f8490 the constructor DIFF -> MATCH, and a new row
  0x004f908c `@SimGui@GuiActiveArray@3$vsn` MATCH (8 bytes, module `-`), placed now that the constructor is.
- **Shapes.**  readlocal copies a bare member's constness, looked up through the bases (setSelected's
  `const HardPointDefinition *m_hardPoint` gave a non-const local that did not compile).  elsereturn also: at a loop
  body's end `if( c ) break; S;` <-> `if( !c ) S; else break;` (both negation spellings); on 8fc2e96^
  sendScoreboardColumns goes DIFF 57/73 -> MATCH with either loop rewritten.
- Tests: test_after (new), mutate.py 12 3 (208 valid mutants, none MATCH: string 56 REF; constant 63 DIFF 1 LOST;
  callee 17 DIFF 7 REF; reorder 61 DIFF 3 REF), xval_old_pairs, test_units, test_series, test_imports, test_link,
  test_sweep, test_live, test_flow, test_shapes pass; test_alloc fails two checks on registerOrReplaceEntry, which
  has been DIFF since its `(void) manager;` was removed (a6fec27), not touched by this work: the test's premise
  ("a matched function") is stale.

### 2026-12-02 (night, later): `--frame`'s pairing guards, two stale tests, `--sub` spans, frame facts, namedtemp groups

- **`alloc --frame` mispairings** (four of eighteen verdicts a worker round checked by hand).  Reproduced from the
  debugged frames: HercPlugin::consoleCallback's `target` pairs with [ebp-0x228] x4 and [ebp-0x214] x3 and the verdict
  took the most common as one 540-byte home; ssPostLoadoutActionEvents' `run` had a tie ([ebp-0xd] x1, [ebp-0x4] x1:
  "a 9-byte home before run"); drawSensorRangeRings a `<temp>` tie ([ebp-0x10] x1, [ebp-0xc] x1); ESBasePlugin's `pm`
  and `reps` have each other's offsets and the first was read as a 12-byte home.  Now (`frame_verdict`,
  `frame_blocks`, `frame_pairs` returns each pairing's source lines): an unsafe home anchors nothing; several offsets
  each with two uses or more in separate line blocks -> "X pairs with 2 offsets in the original (.. in lines A-B, ..
  in lines C-D): one variable per block there" (with the others that do so); a stray pairing is set aside; homes whose
  original offsets are their own in another order -> "X and Y have each other's slots" / "N homes sit in another
  order"; a home on the original slot of a home that agreed (not the one just before it) -> "X pairs with Y's slot in
  the original: the original builds that value straight into Y"; a gap across unpaired slots -> "N bytes not accounted
  for between X and Y: K slots of ours pair with nothing there"; under half the homes paired safely -> "not judged".
  The original's first use is looked for past the last home that agrees (ssPostLoadoutActionEvents now names `mov
  BYTE PTR [ebp-0xd],0x0`, the original's inRun).  test_alloc.py `section_frame_pairing` (synthetic: per block,
  interleaved lines, a stray use, a swap, a rotation, built in place, the adjacent extra record, a gap across unpaired
  slots, not judged).
- **The table rerun** (`reference/alloc/frame-all-2026-12-02b.tsv`, the 70 DIFF functions of a `.cpp` under src/,
  4 lanes, about 25 minutes; old table 64 rows, 63 in both): frames agree 31 -> 36, the original has a home more 14
  -> 7, ours has records more 9 -> 10, nothing paired 9 -> 10, totals differ 1 -> 1; new kinds: two homes exchanged 2
  (ESBasePlugin, onConnectionAccepted: `teams`/`sb`, the record order an earlier pass had read by hand), one variable
  per block 1 (HercPlugin), built in place 1 (GuiPilotSummaryCtrl::load: the bio's `newExtent = Point2I( .. )`
  temporary on newExtent's slot, what pass 8 found), gap across unpaired slots 1 (Flyer::updateGroundNavigationState),
  not judged 1 (ssAiComputeDistanceToContainerBounds, 3 of 13).  Of the 18 functions the round checked by hand
  (OPEN lines `pass N, opus` of 2026-12-02), 18 now agree with the worker's reading: the four mispairings are fixed,
  buildScopeAndCameraInfo and PilotSummary changed with their source, the other twelve are unchanged and were
  confirmed by hand.
- **Stale tests.**  test_alloc.py's matched function is ssDescribeSingleMountedType (0x0041a5a4, MATCH: i EDX, slot
  EAX, matchingBitCount and descriptionTag EBX; the variant that breaks it declares descriptionTag at the top, DIFF
  9/46).  test_live.py failed seven cases at the start commit for the same reason (registerOrReplaceEntry lost its
  stand-in; simConnect's `transportAddress` is homed since its source changed) plus collisions when two `live` runs
  share lane 0: its registerOrReplaceEntry cases now compile a fixture copy with the mention put back where the OPEN
  line says it stood (`live --with`, `try --text`); simConnect's check reads `this`'s register.
- **`--sub` in `live`/`alloc`** looks for an OLD that occurs more than once in the file in the function's lines the way
  `try` does (`cli.function_span`, the first line record of the scan's compile), not from the listing's `?debug L`
  lines.  The exact failure was not reproduced (every multi-line OLD tried was accepted by both before the change);
  the message now says when the whole multi-line text is what was counted.  test_live.py `test_sub_multiline`.
- **Measured** (reference/BCC32-ALLOCATOR.md, lessons/frames.md): a one-member struct's member is homed but
  copy-propagated within a statement (`mov [n],ebx; mov [t],ebx; fild [t]`); `(void) &n;` gives `fild [n]`: the stat-cap
  family's memory `Int32` is address-taken, not an aggregate; an unused `Point2I` or two-int struct gets an 8-byte
  home with no code, an unused `Int32` none.
- **Shapes.**  namedtemp also names every constructor temporary of one call together (all pure, no other call), and
  the reverse for a call whose arguments the statements before it build (`T name( .. );` used once there, or `name =
  T( .. );` of a local whose next mention is a whole assignment), when in place (bcc32 evaluates right to left) no read
  moves across a call: on 0ebea6c^ GuiPilotSummaryCtrl::load 519/592 -> 575/598 (the worker's fix, less the +1 of the
  formatControlString arguments).  test_shapes.py `section_namedtemp_group`.  `defaultargs` not added: a probe
  (`formatControlString( .., ctl->extent.x )` against `.., false, TRUE )` and `.., false, true )`) compiles the three
  alike; the worker's +1 came from `true, false` -> the defaults, a change of values (the original passes the defaults).

### 2026-12-02 (structure of the linked image): the five pairs, gdmanag's 204 bytes, ilink32's unwritten bytes

- **ilink32 writes only LEDATA.**  A byte of a segment that no enumerated-data record gives (the runtime's `xchg
  bx,bx` pad after a function in a 16-bit LIDATA record; an assembled module's iterated tables and `dd ?`) is not
  the object's: the linked image holds whatever ilink32's buffer held (00 00 after `_srand`, 17 8b after
  `__setargv`, "Noise" inside g_timer.asm's `_DATA` in the original).  `omf.Section.unwritten` lists those bytes;
  `match._gaps` and `_data_same` leave them out.  Every byte of bcc32's own objects is LEDATA (test_link checks
  it), so only library members changed: 14 rows (5 runtime DIFF, 9 assembly REF) to MATCH.
- **Placement**: a library member's REF row places it (its bytes agree); where two members match one address
  (rn_nontx's `_GFXRenderSpanC/S` are rn_filln's first two; `__splitpath` is in four members) the run it
  continues has it.  rn_filln.asm, FNMERGE.C, _WACCESS.C are not in the original and are gone from link.order.
- **link.order by hand**: ts_template.cpp after ts_partInstance (its one reached instance, `Vector<TS::Face>::resize`,
  is 0x006336e0); fn_table.cpp after gdmanag (no code; `rclip_table` is the original's 204 bytes at 0x00719124);
  CVTFAK.C/CVTFAKW.C at 0x006c0d8c/0x006c0da4 (12-byte functions the search cannot place).  `_DATA` now has all 427
  placed modules at their address; `.text`'s list has only game functions' sizes.
- **The object cache**: `compile_one` does not stamp an object when a file it read changed while bcc32 ran.
  `scripts/mutate.py` beside an `ssm map` once left 328 objects built from mutants stamped as the restored files'.
- **`ssm image`**: the data account (each placed `_DATA` module against the original at its own address: pointers
  whose target moved, pointers elsewhere, relocation sites in one image, content); `--why` and `outline --emitted`
  pair an instance with no row in state/ (a `$vsn` thunk set, an out-of-line inline) with the one unclaimed start
  of the range that has its bytes (BYTES, a report only), and count a function-list start inside a DIFF function's
  constant pool with the function.
- Open: the content runs the data account lists (string order in simInputPlugin, ssSaveLoadDelegate,
  ssDebriefDelegate, simTerrain, ssMapViewSave; `.sae .dtb .dtf` order in ssHudDlgChat, ssSPMainDelegate,
  ssVehLabDelegate; virtual-table order in ssInitializeServer and ssHudCtrls); `Resource<TS::MaterialList>::unlock`
  (LOST: the original has no copy, our link lays none out); the three `xor eax,eax; ret` functions at 0x00461a34..3c
  (no name from any evidence); runtime members the original has differently (no perror or `__umask` code there).

### 2026-12-02 (the prototypes folded in): `alloc --table/--rewrite/--propose/--ranges`, `--frame` on giants, five shape kinds

- **"The debugged compile does not describe the judged object" (buildNavigationGrid, pass 9): not reproduced.**
  `ssm try .. --alt "y < 256" "256 > y" --show 1` (also with SSM_NO_PCH=1, compiled, not cached) and `ssm alloc ..
  --sub "y < 256" "256 > y" --against` agree: the variant changes the loop's test (`cmp edi,0x100; jge` at the top,
  8 bytes, the original's 1896), not the allocation; the table is the same in both, and in both objects the cell
  pointer `c` is in ESI and the counter `i` in [esp+0x14] (ours `xor edx,edx; mov [esp+0x14],edx; mov esi,[esp+0x14]`
  where the original has `xor esi,esi`).  The +55 exact is the labels lining up after the 8 bytes.  `alloc --sub`'s
  `against` line moves (488 -> 537 paired), so the text reaches the debugged compile.  What did not take a variant:
  reference/alloc/cut-probe/trial.py (it read `alloc.table` with no text at all).  Every `alloc` mode compiles with
  `bcc.command` (the scan's flags, `after` chains, the variant's copy by `trial.layout`), `--scratch` adding `-O-S` by
  design; `--against`/`--frame`/`--propose` pair with the object `live.aligned` compiles as the scan does.  Guards now:
  `--rewrite` says when a run's own sorted table is not the one the table run read (record addresses differ from run to
  run: compared by weight and name); test_alloc.py: a variant whose registers differ shows them, the model reads the
  variant's text.
- **`ssm alloc FILE NAME --table`** (`alloc.creation`, `render_creation`): every entry by creation index `cN` (loop
  pass / list / counting, order.py's rule), counted and sorted weight, rank, register, the original's, and the live
  model's weight chain per mention group (`2 x 0.08 (case arm of 46 /46+1, if /2+1, loop x4)`; a name several entries
  share gets every mention); the cut; the tie group the cut falls in, in creation order; "table full: N of M records
  have no entry" past 127.  **`--rewrite SPEC`** (several, each scored; `cN`/NAME head, `cN@P`, `-x` just below the cut,
  `pad@P` an address-taken entry from below the cut; `--show N`, `--layout`, `--hunks`): exact, layout-blind, bytes,
  distance, hunks.  HercPlugin::consoleCallback `--rewrite 'c13@25,c40@30,-c56,-con'`: **3986 of 4286** (the recorded
  trial; `c13,c40,..` as a head is 3426).  ssParseSquadOrder on 498a2ca^ (`--text 498a2ca^`): as it is distance
  **1619** (the recorded base); the research's exact SPEC was not written down: Speed's four at #27..#30 guessed as
  c36..c39 gives 1063, c41..c44 1063, c47..c50 1111 (the record: 1091).  **`--propose`**: homes of ours below the cut
  none of whose uses pairs with a stack operand of the original (in), registers of ours where the original's slot pairs
  with no home of ours (out, named occupants only) -> a SPEC, run once; on ssParseSquadOrder 498a2ca^ it proposes
  `c84@28,c15@29,c20@30` (1619 -> 1507).  **`--ranges`** (colour.py's breakpoints armed for the chosen run only,
  `_RANGES_GDB`; `colour_model` with the reason of each pick): buildNavigationGrid: the model gives 31 of 31; "the first
  whose register differs: #11 x, ours EDI, the original ESI; pick 8 (the largest demand left, 7): free
  EAX,EDX,ECX,EDI,EBP, refuses EAX,EDX,ECX: EDI; ESI is held by @temp2" (a name several entries share is not judged).
  `--text REV|ALTFILE` and `--with` for every alloc mode.  reference/alloc/cut-probe/ and colour-probe/ deleted.
- **The live model**: `IF_NESTED_FULL` (a plain if whose statement holds an if/else or switch, not inside a loop of
  it, not halved unless it ends in break/continue) and `TIE_CREATION` (ties: loop-assigned first, then declaration
  order); both on, the old rules behind them.  Agreement with the compiler's sorted table (pairs of named candidates,
  each name one entry, positive in both) over the 93 rows of solve-all-2026-12-01.tsv (scratch scripts, not kept; this measure leaves out names several
  entries share, so it is not the 78.3% one above): both off 4,335 of 4,800 pairs (90.3%), 31 full orders of 93; ties
  only 4,336 (90.3%), 31; nested-if only 4,353 of 4,804 (90.6%), 32; both on 4,354 of 4,804 (90.6%), 32.  A small gain
  both ways, so both stay on.
- **`--frame` on the giants**: the original's frame past a page (the probing loop `push eax; mov eax,N; add
  esp,-0xffc; push eax; dec eax; jne; .. add esp,-Y`: 4 + N pages + Y) and `enter` read: ESBasePlugin "0 bytes" ->
  10820.  Pairs across switch arms (`live.arm_of`: the cases that reach each instruction, by the jump tables) are left
  out of the pairing; over 40 homes, any home on several offsets (not one per block) withholds the verdict ("verdict
  withheld: N homes pair unsafely").  HercPlugin now: "ours has one record more before `v`: `<temp>` (line 408, `(
  *j )->getId()`) .. BELOW THE CUT (#44 of 127)": c13, the entry the table trial moves in.  ssParseSquadOrder on
  498a2ca^: withheld (4 homes).
- **Shapes.**  (a) the ProfileDelegate::onMessage site IS generated by sharedcounter (`const char *` counters); alone it
  is exact -1, layout +0, distance 31 -> 27, so neither the climb nor `--depth` took it.  The other half of the fix,
  `GuiComboBox *combo = static_cast<..>( .. ); combo->getContentTextList()->getSelectedText()`, was no kind:
  chainsplit now also moves a split back to a cast.  `--depth` also combines variants that lower the graded distance
  only: on 31b5628^ `--shapes chainsplit,sharedcounter --depth 2` is MATCH.  (b) **gatenest** (new: the last test of an
  && nested; ifchain split at the first only, so the site was not generated): f48454b^ ssAreaRunPartDestructionWalk
  856 -> 899 of 901.  (c) **earlyblock** (new: `if( c ) J; rest` with the rest ending in a jump -> `if( !c ) { rest }
  J`, where earlyret refused "the jump does not equal falling off the block's end"; and back): 498a2ca^ ssParseSquadOrder
  L287 + L349 together 798 -> 1708 of 1863, distance 1619 -> 50.  (d) **ctorargs**, (e) **declswap** (decl swaps the
  top run only, both pure), (f) **accessortemp**: new, with positives and refusals (test_shapes `section_week_kinds`);
  no pre-fix text was named for them.  kinds.tsv does not list the new kinds yet.
- **The data account** (`image.data_account`): a module is compared over its room in the original only (to the next
  placed module; listed as `compared to its extent`); pointers into one module that all differ by one displacement are
  `target moved` (`into a module that sits off as a whole`), not `points elsewhere`.  Today's link has 0 of either (the
  source was fixed), so test_link.py checks both on synthetic images.  **`ssm data FILE --why`** takes the module's
  placed address from state/data.tsv and does not align before it; a first difference that is an item of ours further
  on says "the same items in another order": ssHudDlgChat.cpp and ssVehLabDelegate.cpp on 8a4fe77^1 (test_link.py
  `test_why_base`).

### 2026-12-02 (after the cut round): an honest pad, `--propose` single uses, splitcounter, locators

- **`--rewrite -c41,-c42`** works as written (cli.join_dash_values joins a dash-leading value to `--rewrite`).
- **`pad@P`** is now one entry more at P and nothing else (alloc.pad_script, at 0x411bd4 after the cut: an entry of
  weight -1 on a synthetic record no statement mentions and no home pass sees; the real entries re-indexed, those
  pushed past 31 at the cut's index, the count, 0x4a0174 and EDI as the compiler leaves them; reference/
  BCC32-ALLOCATOR.md "One entry more").  Proof (test_alloc `section_pad`): GuiPilotSummaryCtrl::load on 172f013 with
  `.set( .. )`, `pad@20,pad@21`: 599/605 (603), 2241 bytes, the same diff as a9ffbe3's two named pointers.  The old
  borrowing gave the same numbers where it could borrow: Vehicle::updateArtilleryState `pad@20,pad@20` 505/642 (623),
  2396 bytes both ways (the 20 bytes are the two entries pushed out, homed), so that report was no side effect;
  loadVehicleDefWithInventory `pad@20,pad@20` now runs: 89/155 (134), 503 bytes, worse than as it is (112/136, 493).
  A full table (127) says it cannot simulate the last-made record losing its entry.
- **`--propose`** follows a slot the original writes once through each load to the instruction that uses the value
  (alloc.written_once, _counterpart_reg): read twice or more is strong, once is a single use (weaker); an occupant
  the listing does not name is found by --ranges' live lines (one more debugged compile, only then).  Two SPECs, both
  scored: the strong evidence, and with the single uses (when they add anything); outs that are exactly the last
  above the cut come as pads.
  buildMapObjectList: before "no record ..."; now three single-use temporaries #28..#30 -> `pad@28 x3`: 599/879
  distance 165 -> 620/911 distance 15 (3880 bytes against 3864).  ssAiUpdateMaintainRangeTask: before `c23@29,c37@30`
  (381/413, 1780 bytes, worse: the ins without the out); now `-c14,c23@29,c37@30` (ev out, followed through its two
  loads; 415/443, 1776 bytes, distance 153 -> 18; `-c14` alone 384/425).
- **Shapes**: splitcounter (new; from 172f013 with onceuse's `width` it gives WaitRoomDelegate::load's HEAD text,
  1011/1012); indexwalk and pointerwalk write `( *p )->` before a postfix operator (the WaitRoomDelegate variant
  compiles now: 930/1001); readlocal keeps `const` for an element of a const array (buildMapObjectList's failed
  compile).  structcopy's `newExtent = Point2I( a, ( (T *) c )->getHeight() )` -> `.set( .. )` was NOT reproduced: it
  is generated at 172f013 (`ssm try .. --text 172f013 --shapes structcopy`: L255, 573/594), and for Point2F, Point3F
  and RectI's four arguments; test_shapes keeps the case.
- **Locators in the search**: asm.diff's `ins` (our instructions in an inserted run or a replaced run's excess),
  trial rows' field 14 (their source lines), search.locator: a rise whose rewrite adds instructions at its own lines
  is labelled `locator: ..` in `ssm try`'s ranking, in the climb (chain step `[locator +N]`, a `locator:` line, the
  chain file's `#` header) and shapes_all's note; at an equal score a variant that is not one ranks first.  Flyer::
  updateGroundNavigationState `float z; z = delta.z;` (627 -> 774) and buildMapObjectList `float sensorRange`
  (599 -> 745) are labelled.

### 2026-12-02 (compiler research): phantom entries, argument order, scope labels; `forscope`

- **Phantom entries** (reference/BCC32-ALLOCATOR.md, "Phantom entries"): what a `pad@P` is in source.  Every definition
  is counted before the sort; a dead one is dropped only by the liveness walk after the cut (0x4115a3..0x4115e5, the
  node becomes opcode 0x87; bcc32's `-waus` warning comes from there).  So a local assigned and never read, a `const`
  integral local with a constant initialiser, an inline's local folded to a constant keep an entry with weight and
  leave no code, no live range, no home.  `ssm alloc --table` marks ours `PHANTOM` (alloc.phantoms: inside the cut,
  weight above 0, a register, no bit of its own in its conflict set).  `bcc32 -waus` over the tree: 113 dead stores
  (game and engine; darkstar's own `const int size = objectList.size();` read only by an `AssertFatal`).  Confirmed on
  matched ssNavHeapSiftDown (the dead `Int32 best = i;`: 29/46 without it), setClientConnectToFromSelection,
  applyDefaultServerRules, ESCSDelegate::simDisconnect.  Locators that reach the pads' scores: three `const Int32` in
  buildMapObjectList's contacts loop 911/914; two at Flyer::updateGroundNavigationState's top 784/785.
- **The order of register arguments** (0x41c450, insertion 0x41c3b4): sorted by the argument's demand key (node `+6`),
  equal keys last first (ECX, EDX, EAX) unless the later one's register is held.  Key 0: a variable, a constant,
  `p->m`, `p->a[ i ]`; 0x40: `p->q->m`, `&p->m`, arithmetic, a narrow member, `!`, a compare, `?:`, a member read
  through a reference local, an optimizer CSE temporary.  Explains ssAreaRunPartDestructionWalk's and
  GuiPilotSummaryCtrl::load's orders; no source found for either.
- **Scope labels** (0x40847c / 0x4084cc, IR opcode 0xa6): a declaring block (a `for( int i ..)` header too) puts labels
  at its start and end; the scheduler never crosses one.  WaitRoomDelegate::load: `int j; for( j = 0; j < 9; j++ )`
  MATCH; PlayerManager::destroyObjectArrayOfArrays matches only with the for-init declaration; 23 of 150 matched loops
  change when it is hoisted.  Shape kind `forscope` (both ways; a fresh name when the counter's is declared again).
- Not reached: onNewContentControl's `human` below the cut (by the code a named bool with uses is refused only by an
  address, volatile, the cut, demand or eviction: `-human,c16@30` means human ranks below the help temporary there);
  `point` (a rank question: ownerId must outrank point); the stat-cap `n` (an address taken, still no form).

### 2026-12-02 (scope labels): unwrapblock, wrapblock, bodydecl; `live --scope`; `diff --unscheduled`

- **Shape kinds** (ssm/shapes.py, after `forscope`): `unwrapblock` (a bare declaring block's contents in the enclosing
  scope, per block and all at once; a name declared earlier, by a block unwrapped before, or used after it for something
  else renames the block's, a later declaration of the name is renamed instead: `name2`, the label says the name is the
  tool's; refused for a class with a destructor (Gen._dtor: `~Name(` in the body, a base's or a data member's: a
  Vector), a type the headers do not show, a goto, label or enclosing case label inside, a block directly in a switch);
  `wrapblock` (a run of declarations and the statements to their last use as a bare block, nothing after using the
  names; scopeblock keeps moving declarations into existing blocks); `bodydecl` (every declaration of a braced if/else,
  loop body or case arm at the function's top, uninitialised, the initialisers as assignments; scalars and pointers
  only, Gen._ptr_like; one variant per body and one for every body) and its reverse (`T x;` used only in one body,
  assigned first at its top level -> `T x = e;` there), written by bodydecl and by movetouse.  `forscope`: also `for(
  T *p = a, *q = b; ..)` and pointer iterators (`X::iterator` followed through the class's typedefs and bases: Vector's
  `T*`, SimSet's through SimObjectList/VectorPtr), and now refuses a class type (MHashMap's nested `class iterator`):
  `T x; x = e;` is a default construction and an assignment, not a copy.  From 25d7316f `ssm try .. --text 25d7316f
  --shapes unwrapblock` gives MATCH for Herc::locoTestImage (294/294) and drawControlBorderBox (88/88; unwrapping the
  first block alone is enough); test_shapes `section_scope_label_kinds` checks the generated text of both against the
  commits that matched them (no compile).
- **`ssm live FILE NAME --scope`** (and the section `scope labels:` at the end of every `live` listing; set beside the
  original with --against or --scope): each label of our listing that no jump or table names, grouped by position, with
  its construct (the scope starts at a block's first DECLARATION, not its brace; a for header's end label precedes the
  loop's test); `!` where the original's order crosses the label; `*` where a window the label bounds is in another
  order than the original's (a candidate: WeaponArray::processQuery's is one, and every form without its labels
  compiles to the same code: emission) (live._order_pairs: an alignment, then each left-over instruction paired with the nearest of the
  same text); `?` (weak) where our scheduler swapped two instructions the original has in the emitted order (the `-O-S`
  listing).  On the three pre-match texts it flags exactly the cause (test_live `test_scope_labels`).  Why `live` and not
  `diff --class`: `live` already has the `-S` listing (the labels) and the per-instruction pairing with the original.
  On the nine open order functions: `*` for WeaponArray::processQuery (the window 32-43 ends at the for body's end
  label: `slot`; without that label and the for's the code is the same: emission), HudBaseCtrl::onAdd (the window after
  the second if body's start: `group`), DebriefDelegate::resolveVehicleDefsForLoadout (the window before `for( int j
  ..)`); `?` for GuiIRCListBox::onRender (L102); nothing for the other five.  No `!` (crossing) on any of them.
- **Sweep m** (`reference/shapes/sweep-2026-12-02m.tsv`, `.chains/`; kinds unwrapblock, wrapblock, bodydecl, forscope,
  movetouse; `--all`, budget 300, patience 150; 2506 s): 59 functions, 0 MATCH, 10 improved, 4185 variants.  The
  rises are small (1 to 7 layout instructions) and three are labelled locators; the largest,
  GuiCompList::loadPlaceholderSlotBitmaps 443 -> 489 layout (433 -> 436 exact), is two movetouse moves of plain field
  copies, not a scope label.  So no open function is held by a declaring block's label alone.
- **`ssm diff --unscheduled`**: ours with `#pragma option -O-S` above the function, diffed, and each hunk of the normal
  diff called emission / scheduler.  It cannot see a cut window: BCC32-ALLOCATOR's table had read both locoTestImage's
  and drawControlBorderBox's hunks as emission (corrected there).  `ssm try/live --sub` read `\n` in NEW (outside
  quotes) as a newline; `ssm live --text REV` exists now (the parser lacked it).

### 2026-12-02 (after loadPlaceholderSlotBitmaps matched): declmove, several --variants files, OLD hints, alloc stops

- **`declmove`** (shapes.py `declmoves`): one declaration of a run of consecutive local declarations (the top block's,
  two or more; any other block's, three or more; static/extern, a comment line or a statement ends a run) moved to
  each other place of the run, initialisers kept; a list `T a, b;` split into its declarators, those of one statement
  that stay together written as before (its comment goes with its last declarator).  Over 8: moves by up to 4 places,
  to the run's two ends, and beside a declaration of the same type.  Per crossing, declswap's refusals: an
  initialiser (or array bound) reading the other's name, both calling something, an object with a constructor.
  From ac5d9d09^ the three moves smallA to the start, largeA after smallB, tag2 after tag1 give the matched
  declarations (test_shapes `section_declmove`, generated text).  Compiled: smallA alone is the base's object (459/509),
  +largeA 472/515, +tag2 515/518 (distance 72 -> 35); with the two statement moves MATCH.  The climb does not get
  there: `--shapes declmove,swapstmt --climb --beam 3` 459 -> 480/518 (distance 40), with movetouse 479/518, beam 1
  (8 steps) 479/518: the first move toward the order compiles to the base's bytes, so neither the layout score nor
  the distance takes it, and the best single moves (a float moved down) lead elsewhere.  From the AB text the climb
  takes tag2 (515/518) and three swapstmt steps (519/520) and stops at the beam's 4-step limit: the two statement moves
  are 6 and 4 adjacent swaps.  kinds.tsv has the row.
- **`ssm try --variants A --variants B`** used only B (argparse `store`).  Now every block of every file
  (trial.read_variant_files); a label blocks of two files share is prefixed `file.txt:label`, and `--apply`/`live
  --pick` of the bare label says which names to give.  test_sweep `variantfiles`.
- **OLD "occurs 0 times"** across a line with a trailing `// 0x..` (ssPostLoadoutActionEvents L11795-6): reproduced
  three ways: `\n` written in --alt's OLD (never read as a newline: only --sub's NEW was), the comment left out
  (the text is not there), one blank where the file has 25.  Now --sub/--alt OLD reads `\n` as a line break when the
  file has no backslash-n there (cli.old_newlines), --alt's alternatives as NEW does; a missing OLD's message names the
  nearest text (the longest start of OLD the function has, line and column, the first differing characters, and why:
  a comment OLD leaves out, N blanks against M, `\n` in a variants file), and where OLD matches with blanks and `//`
  comments ignored; `--each` says where its pattern stops matching (trial.each_hint).  A zero-count OLD is looked for
  in the function's lines again (the hint then names the function's text).  test_sweep `oldtext`.
- **`alloc` stops**: each stop under winedbg's gdb stub costs about 4 ms and ssShippedProjectile.cpp runs the
  allocator 553 times; every debugged compile stopped three or four times per function.  Now the counting run stops
  at the proc writer and the sort only, a target run counts at the sort and arms the later breakpoints at the target's
  sort (`enable $b_..`), disarming all of them once it is coloured; `--rewrite`'s base and SPECs compile at once (4
  prefixes).  ssProjectilePointVisibleToLocalView: `--table` 24.9 -> 10.2 s, `--rewrite c1@13` 43.0 -> 13.5 s (the
  reported 3 minutes was not reproduced idle).  Objects compared byte for byte before and after: c1@13, pad@2,
  c1@13,pad@0 there; c2@0, c0@4,c5@0, pad@1 on ssDescribeSingleMountedType.  test_alloc `section_armed`.
  `--rewrite c1@13` gives MATCH for 0x0044d9ac (c1 `point` #3 -> #13): a lead for its source.  Not done: the
  --ranges/--scratch/--frame scripts still stop at every function.
- **Sweep n** (`reference/shapes/sweep-2026-12-02n.tsv`, `.chains/`; kinds declmove, declswap, swapstmt; `--all`,
  budget 300, patience 150; 1392 s): 58 functions, 0 MATCH, 2 improved, 1947 variants, neither a locator.
  ssPostLoadoutActionEvents 69/110 -> 71/112 (distance 62 -> 46): `inRun` declared first (declmove), what `--frame`'s
  "a 9-byte home before run" pointed at; ESBasePlugin::consoleCallback exact 11045 -> 11048, layout unchanged (one
  swapstmt).  loadPlaceholderSlotBitmaps is MATCH since ac5d9d09, so not in the sweep.

### 2026-12-02 (compiler research): the float store's request, a common subexpression's liveness, three tool items

- **Reactor::capacity: MATCH from the compiler** (reference/BCC32-ALLOCATOR.md, "What keeps a value live without code").
  A member read again where the optimizer reuses an earlier load emits nothing but keeps its base live there: `if(
  type ) { const SSBatteryTypeRow * const &b = battery.row; return type->baseCapacity + ( b ? b->capacity : 0.0f ); }`
  15/15 (`ssm try src/game/code/ssSubsystemState.cpp 0x0054f380 --variants ..`); `( b ? .. ) + type->baseCapacity`
  re-reads (the read past the `?:`'s join).  Not applied here (src/ is the workers'); lessons/registers.md has it.
- **HudMtrRadar's constructor: no ordinary source.**  0x41ba78 (IR opcode 0x1d through 0x48e958) asks the picker for
  any register whenever one is free for every constant floating store, before it looks at the value; 30 spellings
  probed (`reference/alloc/probes-2026-12-02/fstore1.cpp`..`3`, `fstore.py`): each asks or loads.  The only other way the
  original's picks differ there is a register held by a live value, which nothing in its bytes defines.  The OPEN line
  stands; nobody needs to try float spellings of the five stores again.
- **`ssm diff --class`**: an immediate is no referent; constants count as referents when a value is missing from the
  other side, immediates and non-stack displacements together (capacity's `add eax,0x1c` against `lea edx,[eax+0x1c]`
  is `order` now; test_sweep `classify`).  **`ssm alloc --variants F --pick LABEL`** (and `--within`) in every mode, as
  `live` has them (test_alloc `section_variants_pick`).  **bodydecl** also writes every body's declarations with a name
  of one type declared once (shared) and each body's adjacent independent assignments swapped: from f573dd8d^ the
  climb `--shapes bodydecl,swapstmt --climb --beam 3` is MATCH in one step (it stalled before: neither half alone
  changes the object); test_shapes `section_scope_label_kinds`.

### 2026-12-02 (after Reactor::capacity): `reread`, `--flow`'s reread line, sweep o

- **Shape kind `reread`** (shapes.py `rereads`): a scalar or pointer local defined once from a plain member read (`T x =
  p->m;`, `T x; x = m;`, `T x; if( ( x = this->a.b ) != 0 )`, `o->list[ K ]`), read twice or more (the test counts),
  never assigned again, of the member's own type -> the member read again at each use, the local gone; a condition
  keeps its test both ways (`if( type )`, `if( type != 0 )`); with the read put first in a `+`/`*` where a use was the
  right operand (before a `?:`'s join the read is still the dominating load); one variant per local, one for all.  A
  call between (other than a plain inline getter), a store through memory or to a member, an assignment to the base,
  a use passed bare to a call -> `rereadunsafe` (UNSAFE), its label naming what lies between.  From e96896eb^, `ssm try
  src/game/code/ssSubsystemState.cpp 0x0054f380 --text e96896eb^ --shapes reread` is MATCH (15/15, the combined
  variant; the plain reread alone 10 layout, dist 52 -> 15, and commute then gives MATCH: both paths exist);
  `--shapes reread,commute --climb --beam 3` MATCH in one step.  test_shapes `section_reread` (generated text).
- **`--flow`**: below a count where the original LOADs a member more often than ours, a `reread:` line names the local
  of ours defined on one of the lines of our loads (the `reread` sites), its other uses and `bin/ssm try FILE 0xVA
  --shapes reread[,rereadunsafe]`.  `next --flow` has columns `reread` (such members) and `reread_locals` (those a
  local holds) and prints the ranking last.  Today: 2 functions (buildDamageRegionNodeTables 1/2, `regions`, unsafe:
  `regions->increment()` between; compareServerListEntries 0/1).  Caveat: a reread that costs no code (capacity's
  kind) has ONE load on both sides, so `--flow` calls it "same computation" and cannot see it; the count finds only
  rereads that emit a load.  test_flow (offline part with a synthetic row, and the live check).
- **Sweep o** (`reference/shapes/sweep-2026-12-02o.tsv`, `.chains/`; kinds reread, rereadunsafe, commute, onceuse;
  `--all`, 56 functions, 39 min): 0 MATCH, 4 improved, all by commute/onceuse and three of them locators (+2/+1
  instructions at their own site): ssProjectilePointVisibleToLocalView 86 -> 87 (`ownerId == view->getId()` ->
  `view->getId() == ownerId`, not a locator), buildMapObjectList 883 -> 885, buildNavigationGrid 532 (exact 474 ->
  529), HercPlugin::consoleCallback 4201 (exact 2653 -> 3059).  No safe `reread` site exists in the open functions
  (16 in their files' matched functions); rereadunsafe 26 compiled, none raised (sites in HudMtrRadar::onRender,
  ESBasePlugin::consoleCallback, buildDamageRegionNodeTables, VehicleRenderImage::updateGroundMaterial).

### 2026-12-02 (after the two in-depth matches): reread of addresses, calllocal's compared calls, `--within`, sweep p

- **reread** also takes `T *x = &p->m;` (`&m`, `&p->a.b`; `x->f` -> `p->m.f`, `*x` -> `p->m`, bare `x` -> `&p->m`)
  and `T &x = p->m;`; a member's address does not move, so only the base assigned (or its address taken) between
  makes it `rereadunsafe`; the typedefs are followed in the type check (`SSVehicleESDamage` is `ESDamage`).  With it,
  two consecutive tests that read the local, `if( !A ) continue; if( B ) S;` (the jump equal to what follows) or
  `if( A ) { if( B ) S; }`, are also generated joined, `if( A && B ) S;`.  From 15af4de3^, `ssm try
  src/game/code/ssVehicleModule.cpp 0x004756b8 --text 15af4de3^ --shapes reread`: the joined variant MATCH (901/901),
  the plain reread 825/895: the address is shared only within one condition.  `--flow`'s reread line skips these
  forms (they load nothing themselves).
- **calllocal** also names a call compared in an if's first operand (in place; at the top and assigned before the
  if; ONE top local for every if comparing the same call) and a call statement's one calling argument (`{ T *m =
  g(); f( m, .. ); }` in braces of its own in a case arm).  Names are the tool's: a constant argument's
  (`SimGame::SERVER` -> `server`), else the callee's last word numbered past the class's members (`manager2`);
  `const` kept on a pointer result; `X::f()` static calls typed (`_call_result`).  From 15af4de3 it generates the
  `server` form for cases 8 and 21 and case 7's braced manager (with `manager2`), but updateArtilleryState's MATCH
  (dad9c1ad) needs five edits at once: those two, plain Play in cases 9 and 10, and the then unused `SimManager
  *mgr;` deleted (with it left: 469/621); each alone or in pairs lowers the score (622..618), so `--shapes
  calllocal,namedtemp,readlocal --climb --beam 3` stops at step 0 (39 compiled).  No kind deletes an unused local.
- **`ssm try --shapes --within FIRST-LAST`** keeps only the rewrites whose changed lines lie in the range (it was
  ignored); `--climb` follows the range through each step's moved lines (`shapes.within`, `map_span`).
- **Sweep p** (`reference/shapes/sweep-2026-12-02p.tsv`, `.chains/`; reread, rereadunsafe, calllocal, ifchain,
  namedtemp; `--all`, 54 functions, 1713 compiled): 0 MATCH, 1 rise: ssProjectilePointVisibleToLocalView 75/86 ->
  76/87 by `SimObjectId id = view->getId(); if( ownerId == id ..`, the rise its OPEN line already records (a new
  local, not kept).  The first run had 81 calllocal compile failures (getString's `const` dropped by `norm`, a
  `T *` from Vector<T>): fixed and run again.

### 2026-12-03: the fold (what bcc32 halves), alloc on file-static functions, zeroinit's hoist, sweep q

- **Which ifs bcc32 halves is decided by a pass, not by the source's shape** (reference/BCC32-ALLOCATOR.md, "Which
  ifs are halved: the fold"; probes `reference/alloc/probes-2026-12-02/jump1.cpp`..`jump6.cpp`).  The front end lowers
  every if to a conditional jump and labels; 0x407854 folds `if( c ) goto L; S..; L:` back into an if node (opcode
  0x8a, the only thing the counting walk halves) when no other label lies between, threads a jump whose label is
  followed by a jump (0x4077f4) when the fold fails, drops unused labels, and repeats each list while it changed.
  Consequences: the statements after `if( c ) continue;` in a `for`/`do` body are halved (playingAnimationsChanged's
  `playing` 5.01), `if( c ) continue; else { rest }` keeps them whole (8); `break` and `return` never fold what follows;
  a plain if or then-arm holding an if/else or switch not directly followed by a jump is not halved (the old
  "ends in break/continue" rule, made exact); nested ifs fold or not by the order of the pass (jF4, jF5).
  `ssm/live.py` `fold_analysis` lowers the function and runs the pass (FOLD; replaces IF_NESTED_FULL's
  approximation); `block_weights` halves what folded.  The listing's truncated long lines no longer swallow the
  following block (a header's paren match stops at a brace).  Over the 48 open DIFF functions under src/, the model
  now gives the compiler's weight for 317 of 715 named entries (287 without the fold), better in 10 functions and
  worse in none; `scripts/test_live.py` `test_fold` holds 79 probe functions.  **Not fixed** (measured on the way): a
  `do` body is counted at the weight around the loop, not x4 (jB1); the model still says x4.
- **`ssm alloc --solve` / `--rewrite` on a file-static function** scored nothing ("the debugged compile failed"): the
  table's proc name is `@name$q..`, the object's unit plain `name`; `alloc.unit_hit` tries the plain name.  On
  ssRunCallbackOverSetMembers: `--rewrite 'c11@7'` (self just above n) MATCH, `self@0` 91/105; `--solve` finds it in 17
  compiles ("n must rank below self: it is 1/256 too heavy": gaps under 0.01 print as /256 now).
- **zeroinit** spells pointers `NULL` where the file writes NULL, bools and byte flags `false`; and hoists a body's
  `T x = e;` to `T x = 0;` before an enclosing loop or at the function's top with `x = e;` in place (const dropped),
  also with the loop body's last `if( a ) { .. }` written `if( !a ) continue; else { .. }`: from 0abcc791^ that one
  variant is playingAnimationsChanged's MATCH; from 6ba53ff3^ `slot = NULL` is readObjectFields'.  **elsereturn**
  also does `if( c ) continue; rest` <-> `.. else { rest }` in a loop body and `if( a ) { body }` ending one <->
  `if( !a ) continue; else { body }`.  With zeroinit or bodydecl in `--climb`'s kinds, `alloc.near_misses` (one
  debugged compile) names the locals within one definition's weight of the entry holding their original register,
  and the variants naming them go first (`order:` line).
- **Sweep q** (`reference/shapes/sweep-2026-12-03q.tsv`, `.chains/`; zeroinit, elsereturn, earlyblock, bodydecl;
  `--all`, 48 functions, 2718 compiled): 0 MATCH, 4 layout-blind rises, none a locator, none applied:
  HercPlugin::consoleCallback 4201 -> 4210 (`SimObject *orbitCamera = NULL;` at the function's top, exact 2653 -> 3077,
  dist 370 -> 273), updateGroundMaterial 200 -> 203 (`Int32 materialIndex = 0;` at the top; dist 46 -> 51),
  buildMapObjectList 883 -> 885 (bodydecl `elapsed`; exact 601 -> 498), updateVehicleStatsDisplay 503 -> 504
  (bodydecl `shown, maximum`; exact 451 -> 448).  `bin/ssm try FILE 0xVA --variants
  reference/shapes/sweep-2026-12-03q.chains/0xVA.txt` reproduces each.

### 2026-12-03 (after three worker rounds): loop forms, variable identity, incuse, else-if; alloc by marker, propose, the model

- **forwhile** (extended rather than loopform: it already split a header into init, test and step and held the continue and
  scope refusals; loopform is about break placement in arbitrary bodies): every loop is read into its parts (shapes.py
  `_loop_canon`: the header's init or the declaration/assignment before the loop that sets a variable the test, the step
  or B uses; the header's step or B's last statement stepping a variable of the test) and written in each of nine forms,
  one variant per form: `for( init; c; step )`, `init; while( c ) { B step; }`, `init; do { B step; } while( c );`,
  `for( init; ; ) { B step; if( !c ) break; }`, `for( init; ; step ) { if( !c ) break; B }` and the `init; for( ;; )` /
  `init; while( true )` spellings of the last two, from any of them.  Between a first-tested and a last-tested form only
  when the first test is provably true (an integer init and a constant bound: literals, `#define`s and `const` integers
  of the file), else as **forwhileunsafe** (UNSAFE, label "assumes the loop runs at least once").  A `continue` in B: only
  forms whose continue does the same (the step then the test, the test only, or neither) are written.  A declaring init
  moved into a header stays `T x;` before it when x is read after the loop or declared again.  **The brace-less bug**:
  `for( gy ..) for( Int32 gx ..) s;` gave `for( gy ..) Int32 gx = 0; while( .. )` (buildNavigationGrid's "Undefined
  symbol 'gx'", and silently a different loop where the init was an assignment); a loop that is a brace-less body is now
  braced when its form is more than one statement.  **Combined**: every loop of one form in another at once, and, when
  each declares its own counter of one name and type before it, that counter declared once after the leading
  declarations: from ecb75233^ `ssm try src/game/code/PlayerManager.cpp 0x0041d32c --text ecb75233^ --shapes
  forwhile,mergevar,bodydecl --climb --beam 3` is MATCH in one step (before the combined variant: 0 steps; each loop's
  form alone scores below the text, and the climb takes no step that keeps the score).  From 694e7707^ the table loop's
  `for( i = 0; ; ) { ..; i++; if( i >= SS_HUD_MAP_RING_POINTS ) break; }` is generated in the safe kind (the bound is
  the file's `#define 31`); the climb with splitcounter reaches 360/372 (the commit's 380 also needs the loop's own
  function-level `k` beside i: `Int32 i, k;`, which no kind writes; `for( Int32 k ..)`, splitcounter's, is 365/379).
- **mergevar** also merges two locals of one type whose scopes do not hold each other's declaration (a loop body's and a
  later statement's, two sibling blocks'): ONE `T x;` after the leading declarations, uninitialised, each declaration an
  assignment (a bare `T x;` goes), the second renamed; names of one stem or two pointers to one class.  From fd99152e^ it
  writes ssPostLoadoutActionEvents' `MountPoint *slot;` (same object as the text alone); with the commit's `DWORD descTag =
  ssDescribeSingleMountedType( slot ); if( !descTag )` (no kind writes that local: calllocal generates nothing there) it
  is MATCH.  **sharedcounter** also joins a loop with a counter of its own to the function's counter that other loops
  assign in their headers (`T a;` moved above it when it stands below), and that join with every loop nested in another
  that counts with `a` given a counter of its own (a free name: i, j, k, n, m); **splitcounter** gives a nested loop a
  counter under a free name, and every nested loop at once.  From 221bc2d8^ `ssm try src/game/code/ssNavigation.cpp
  0x00488224 --text 221bc2d8^ --shapes splitcounter,sharedcounter --climb --beam 3` is MATCH in one step (the join alone
  525 layout, the two splits 513, against 532: the climb stalled at 0 steps before).
- **incuse** (new): `a * ( n + 1 )` (any single `n + 1` / `n - 1`: in parentheses, a call's argument, an index, a whole
  right side), n a local scalar or pointer not read after it nor around a loop -> `n++;` before the statement and `n` in
  place; and back.  From 80094779^ it writes the commit's text (177/181 -> 183/183 exact/layout, as the commit).
- **elsereturn** also writes `if( a ) { ..; return; } if( b ) {..}` -> `.. else if( b ) {..}` anywhere (return, break or
  continue ending the arm), and drops an else after a then-arm ending in `break`.  Inside an arm of an if/else it is also
  composed (shapes.py `_composed`) with that if/else's arms swapped (reversecond) and every top declaration moved to where
  it is first assigned (movetouse's new "every" variant; declare_in_body also moves a declaration to its first assignment
  in its own block): that one variant is ed941907's text, and `ssm try src/game/code/ssDamageCtor.cpp 0x00463ee8 --text
  ed941907^ --shapes elsereturn,reversecond,movetouse --climb --beam 3` is MATCH in one step (each of the three alone:
  139, 140, 155 against 155 layout; 0 steps before).
- **`ssm alloc FILE 0xVA` on an edited file**: `live.select` takes the function the source's `//@ 0xVA` / `//@WRITTEN 0xVA`
  marker stands above when state/ has no name for the address among the listing's procs (the text compiled: the
  variant's or the file's); test_alloc checks it offline.
- **`--propose` and orbitCamera** (HercPlugin::consoleCallback, c80): reproduced (the SPEC was `-c56,c13@29,c40@30`).
  Cause: neither the EBP frame nor a jump table: the register-blind alignment slid the original's `mov [ebp-0x1b8],eax;
  mov edx,[ebp-0x1b8]` onto ours' next arm's `mov [ebp-0x1c0],eax ..` (ours has `mov esi,eax; test esi,esi` there), so
  the slot counted as paired with a home of ours and was skipped, and its reads followed the slid pairs.  Now an original
  slot counts as paired only through a home of ours that pairs with no other original slot, and a slot written once whose
  reads give no occupant is traced from its definition: the instruction before the store found by a unique anchor (a text
  that occurs once on each side, `mov edx,<_DATA+0x6ef>`), ours' `mov esi,eax` after it, the listing's occupant of ESI.
  Now: `out: orbitCamera (c80, #8): the original stores it to a slot once and loads it 2 times`, SPEC
  `-c80,-c56,c13@29,c40@30` (3084/4159, as the OPEN line measured by hand).
- **The live model** (ssm/live.py), from HudMtrRadar::onRender (model/table before: target 5.54/7.52, teamColor 4.03/2.34,
  distance 1.51/3.00, azimuth 2.52/4.01): (1) bcc32 -S cuts long source lines in the listing; the cut `getString(
  manager, .. ? IDSTR_RADAR_ACTI` left a parenthesis open, so `if( target ) {..}` folded and its switches lost their arms:
  each cut line is now the source's line it starts (`untruncate`, UNTRUNCATE); (2) a scalar's or pointer's declaration
  without an initialiser counts nothing (`bare_declarator`, BARE_DECL_FREE: teamColor's 1.0; an object's declaration
  still counts, ssAiComputeBearingToTarget's `Point3F fwd;`); (3) a do body at the weight around it (DO_FLAT, jB1, jA17).
  All four onRender entries now equal the table (test_live `test_model_2026_12_03`, offline).  scripts/model_vs_table.py
  (new; the last pass's comparison was not kept) runs the comparison over the open DIFF functions:
  `reference/alloc/model-vs-table-2026-12-03b.tsv`: 45 functions, 734 named entries (a name one entry has, a positive
  count; within 1/128 of a use); the model as before (the three switches off) agrees on 288, as now on 390; better in 24
  functions, worse in none (HudMtrRadar::onRender 5 -> 18 of 41, ESBasePlugin::consoleCallback 0 -> 12 of 25,
  GuiCompList::setSelected 13 -> 21).  The last file (`model-vs-table-2026-12-03.tsv`, 317 of 715) was another script's
  measure on the text then; it is not comparable entry for entry.
- **Sweep r** (`reference/shapes/sweep-2026-12-03r.tsv`, `.chains/`; forwhile, forwhileunsafe, mergevar, splitcounter,
  sharedcounter, incuse, elsereturn; `--all`, budget 300, patience 150; 1626 s): 44 functions, 0 MATCH, 4 improved,
  1852 compiled, none a locator, none applied: HercPlugin::consoleCallback 3077/4210 -> 3365/4224 (dist 273 -> 233:
  mergevar, the setHercOwner and setTurretOwner arms' `slaveSet` as one function-top `SimSet *slaveSet;`),
  Flyer::updateGroundNavigationState 627/777 -> 630/780 (`else if( groundClearance > ..` after a returning arm),
  handleTargetedVehicleEvent 381/404 -> 372/409 (exact down; a head-break for and an UNSAFE do loop over
  `playerReps.size()`: assumes a non-empty list), drawSensorRangeRings 367/380 -> 373/381 (the ring loop over
  `m_icons.size()` as `for( i = 0; ; ) { ..; i++; if( i >= .. ) break; }`: UNSAFE, assumes an icon).  `bin/ssm try FILE
  0xVA --variants reference/shapes/sweep-2026-12-03r.chains/0xVA.txt` reproduces each.

### 2026-12-03 (later): `alloc --source --target`, the weight-only rewrites combined by the model

- **The gap**: a `--rewrite SPEC` proves the original's table; the source that gives it was found by hand, because each
  rewrite that changes weights without changing code compiles to the same object alone (no score change: the climb never
  takes it) and matches needed two to five together.  **`ssm/wsolve.py`** (new) searches the COMBINATIONS with the
  model instead of the compiler: `bin/ssm alloc FILE 0xVA --source --target T` (or `--target-from-rewrite SPEC`: every
  ordering the SPEC's table changes, nothing else; or `--solve --source`: --solve's answer as the target; the old
  one-rewrite search is `--source-rewrites`).  Grammar (the module doc, `--help`): `X>Y`, `X<Y`, `X>@P`, `X<@P`, `X@P`,
  `-X`, `+N@P` (N entries more at P: a pad's source), comma = all, `|` = any; X a name with one entry, cN or @tempK.
- **How**: the base is the compiler's table (alloc.table: counts, priorities, creation); a variant's table is the base
  with each named entry moved by the model's DIFFERENCE between the variant's text and the base's (`live.weigh`: the
  model over any text, a few ms; where model and table disagree on a named entry it is said up front), merged-away
  entries dropped, added ones entered at the model's weight in its creation order, temporaries scaled by the block
  weight of a call their creation neighbours bound (`Model.anchor`: a guess, the table does not say which inline made
  a temporary; judged with `TEMP_SLACK` 2, since their uses can multiply too: buildScoreboardColumns' strnew
  temporaries go 2.02 -> 16 where the call's loop says 8.06), sorted as bcc32 sorts (priority, then creation).
  Locals of one name in different scopes are split by the declaration in scope (`live.weigh`: `name`, `name#2`;
  ChatPlugin has 26 such entries: recipient, entry, event x3, channel x4, ..) and paired with the table's entries of
  that name through the record list (the dump's `R` rows, declaration order, records without an entry included: a
  full table's `i` has 17 entries of more records), else in creation order when the counts agree; a rename by a variant
  (bodydecl's `v2`, which renumbers the later instances) is paired back by declaration order, not counted as an entry
  more (HercPlugin's first run took bodydecl renames for the `+1@30` pad).  Each alternative of a target is judged
  with its own freeze (`-c56` asks nothing of c58; HercPlugin's first runs let any entry rise into c56's place).  `live.Fn.weights` (`ssm live`, `--table`'s
  chain column) still merges them.  Each variant of the family (`WEIGHT_KINDS`: elsebreak,
  elsereturn, earlyret, earlyblock, gatenest, ifchain, reversecond, forwhile, zeroinit, mergevar, splitvar,
  sharedcounter, splitcounter, bodydecl, movetouse, casesink) is weighed once; combinations to `--depth` (4) are scored
  by adding the members' changes (`joined`), the best confirmed by weighing the built text; kept while nothing the
  target does not name changes order (`frozen`; `--loose` off).  A combination is also a change when it reorders the
  declarations (the record list lays out the homes: Damage::repair's movetouse is in no weight).  The best `--compile`
  (12) are compiled as `ssm try` compiles (one per answer: a combination containing an earlier one is left to the
  rounds), then up to three ROUNDS add one rewrite of any kind to the four best compiled (near the lines whose code
  still differs first: a branch sense the model cannot see, ChatPlugin's flushChannel), while the score rises.
  `--chain-out F` writes the best as a variants file; "left:" says what no combination gives, in units.
- **elsebreak** (new kind): `if( c ) { ..; J } S..` -> `.. else { S.. }` / `else S` / `else { S.. } J` anywhere (a
  case arm: S.. up to the next label; the edit starts after the if, so a rewrite inside it combines), and `if( c ) { A }
  else { B } J` <-> the jump in both arms.  **earlyblock** also `if( c ) work; J` -> `if( !c ) J work; J`, the
  negation also in De Morgan's spelling (`shapes.demorgan_negation`).
- **The five known answers**, model part in `scripts/test_alloc.py` `section_wsolve_known` (offline: the base tables in
  `reference/alloc/solve-source-tables-2026-12-03.json`): from the text each PROOF ran on, all MATCH.  ChatPlugin
  (ca4a5e7c^ with killChannel's `<=` form, its OPEN pass 7; `this>argc`): the model's pair (Say's `if( !( !m || .. ) )
  break;` + flushChannel's `else { delete event; }`) 859/862, round 1 adds flushChannel's arms swapped: MATCH, 32 s.
  Damage::repair (ed941907^ with the self arm first, its OPEN pass 10; `remaining>link`): the else-if 167/190, round 1
  adds movetouse's every-local: MATCH, 11 s.  playingAnimationsChanged (0abcc791^, `playing>wasChanged`): zeroinit's
  composite, MATCH in the first compile.  buildScoreboardColumns (ecb75233^, `c4<c7,c8<c11`: the target held already):
  forwhile's combined loops, MATCH.  readObjectFields (6ba53ff3^, `slot>text`): `slot = NULL`, MATCH, 6 s.  From the
  commit before the match (no proof form), ChatPlugin's this>argc and Damage's remaining>link hold already in the base
  table and nothing tells the search which code change to make: start from the text the proof ran on.
- **The nine open targets**: `reference/alloc/solve-source-2026-12-03.tsv` (one row each, the five known answers'
  runs first; `.chains/0xVA.txt` the best combination as a variants file, the known ones against the text their run
  started from).  None matched; each "left:" names the units no rewrite of the family gives, and each run lists what
  the family's rewrites do to the target's entries (squad: every rewrite moves self and n alike or n more; projectile:
  the two gates take point to 1.51 against ownerId 1, and change psc against range; enabled: Say-like
  `if( !c ) break;` arms move clientId and message alike).  HercPlugin: no combination keeps every other ordering
  (c56 and c58 are temporaries tied to 1/256 that the model cannot tell apart); the rounds raised 3689/4203 to
  3961/4261 with `set = NULL` and `fov = 0.0f` hoisted to the function's top (zeroinit x2), not applied.
- **Not reached / next**: (1) temporaries: the table does not say which inline made one, `Model.anchor` guesses from
  its creation neighbours; HercPlugin's target is two temporaries tied to 1/256 (c56 cameraLockFocus's `end()` `this`,
  c58 the `new CameraLockFocusEvent`), which the model cannot tell apart; reading the record's first use (the counting
  walk's statement, under the debugger) would place each exactly.  (2) `shapes.overlap` calls two insertions at one
  place overlapping, so `--shapes --depth` and the climb never combine two declarations added at a function's top;
  `wsolve.overlap` lets them.  (3) `live.Fn.weights` (`ssm live`, `--table`'s chain column) still merges locals of one
  name; `live.weigh` splits them.  (4) The model's `this` stays 1 use under the table in Damage::repair (13.29/14.29),
  ChatPlugin (2.09/3.09) and loadTeamDisableSettings (6/7): one implicit use the members' list does not give.

### 2026-12-08: `alloc --cut`, samereg, sharedcounter's prefixes (after the one-local-fewer round)

- **`ssm alloc FILE 0xVA --cut`** (alloc.cut_specs, cmd_cut, merge_candidates): the round's hand method in one batch.
  On the table read once: `-cN` for every positive entry inside the cut, `pad@0/15/30` once and twice (twice at the
  cut's last place is `pad@29,pad@29`), the first six positive entries below the cut at #30 (`cN@30`); all compiled
  by cmd_rewrite (`-j`, up to 8 prefixes of the lane), about a minute for a 1.8 KB function.  Says ONE ENTRY FEWER /
  ONE ENTRY MORE / A TIE AT THE CUT by the groups that give MATCH, else the best three and `verdict: rise GROUP SPEC`
  or `nothing`; "the cut does not bind" when 31 or fewer entries have a positive priority.  Then one ranges log
  (`--ranges`' debugged -S run) for the candidates: samereg's pairs (below; the compiler's conflict bit drops a pair
  it has live together), registers by place, one register first; sibling loops' counter pairs; a first parameter
  (`void *` or an object pointer) cast once into a local used through `->`, as a member function candidate (no
  generator, by design).  The pairs go to `<work>/cut/Class-name.json`; `shapes.cut_hints` reads it, samereg takes
  those pairs first and the climb puts the variants naming them first (search.run, `order:` line).
- **samereg** (new kind, not mergevar extended: mergevar's contract is a natural name, one stem or two pointers to one
  class, and one declaration at the function's top; the round's pairs had unrelated names and needed the innermost
  common block): two one-declarator locals of one type (`norm` of the head; pointee const must agree; a reference
  `T &a = chain;` counts as `T *`), any names, the second declared after the first's statement.  The first's
  declaration stays (own const dropped; a reference becomes `T *a = &e;`), or, when the innermost block holding both
  is above it, `T a;` goes there and the first's declaration becomes an assignment; the second's declaration becomes
  `a = e;` (`a = &e;` for a reference); the uses renamed, a reference's `r.f` -> `a->f`, `&r` -> `a`, a bare `r` ->
  `*a`.  Refused: an address taken (shapes `_locals`), a name declared again where the other is in scope, a
  parameter of either name, a first-local use between the second's definition and its last use (unless in the other
  arm of an if/else, or only in the second's initialiser: `T *b = a->next;` -> `a = a->next;`), a first-local read
  after the second's definition not preceded by a plain re-assignment in a block holding it, a loop around the
  second's definition holding a read of the first but not its declaration.  At most SAMEREG_NEAR (6) first locals per
  second, SAMEREG_CAP (40) pairs a function beyond the hints.
- **sharedcounter**: another declaration of a counter's name no longer refuses the set when its scope holds none of
  the set's loops and it is not a statement of the block the shared counter goes to (another loop's own `for( Int32 i
  ..)` shadows legally); mentions inside such scopes are not "used outside its own loop"; the first three loops of a
  type are a set too (all pairs were already).  buildObjectiveControls' two objective loops, refused at 18a4c3d4^
  ("declared elsewhere": the drop-point loop's own i), are now generated.
- **`--rewrite 'c30@2.6'`** (and `pad@x`) is a usage message, no traceback; `pad@30,pad@30` (a pad below the cut,
  which crashed pad_script) is refused in words.
- **The round's four functions** (test_shapes `section_samereg`: each pre-match text generates the committed merge):
  from the text one merge before the match (the commit with only the merge undone, in scratch), `--cut` says ONE
  ENTRY FEWER and lists the pair (setSelected: name+warning EBX; buildObjectiveControls: the two i EDI, and also the
  two `heading`s and three `text`s, EBX; resolveVehicleDefsForLoadout: after+old EAX; renderAiDebugOverlay with set():
  half+radius EAX), and `try --shapes mergevar,sharedcounter,zeroinit,samereg --climb --beam 3` is MATCH in one step
  each (10..38 compiles).  buildObjectiveControls matched by merging the two `heading` locals, not the counters: with
  several same-register pairs any one gives the bytes, so which merge is the original's is a reading, not a proof.
  From the commits' parents (fa439140^, 18a4c3d4^, 83988617^, 1e9d737d^) nothing matches and the cut is "nothing":
  each also needed a non-merge edit first (setEnabled(), set() twice, and for resolveVehicleDefsForLoadout three of
  four edits are generated by asgncond, zeroinit's hoist and samereg; the `WeaponArray *array` local reused for
  `before` is no kind).
- **scripts/cut_all.py** (new): `--cut` over every DIFF row under src/, sequential in one lane, the giants last with a
  long timeout, then the merge climb (`mergevar,sharedcounter,samereg,zeroinit`) for one fewer or a fewer rise, the
  split climb (`splitcounter,splitvar,zeroinit`) for one more; `reference/alloc/cut-all-2026-12-08.tsv` and
  `.chains/`.  Run (2290 s, -j 6, nice 5): 37 functions; the cut does not bind in 22; nothing in 10 (ESBasePlugin
  included: its table is full, so pads are not honest there); a rise in 4 (buildDamageRegionNodeTables fewer -c17,
  climb no step; SPMainDelegate::onNewContentControl fewer -c4, climb 384/441 -> 427/445 by samereg `button` +
  `squadLogo` (both GuiButton *, both EAX), every instruction the same apart from the frame, which is 8 bytes short of
  the original's (the known `human` home question); Flyer::updateGroundNavigationState more pad@15 twice and
  buildMapObjectList more pad@0, the split climbs no step).  HercPlugin::consoleCallback: `-c56`, every pad and
  `c58@30` are each MATCH (4286/4286, 15560 bytes; checked again with `--rewrite -c56`): c56, the temporary at #30 (the
  last coloured: cameraLockFocus' `end()` `this`, pass 6's note), is not coloured in the original; one fewer, one more
  and a tie say the same thing there, so `--cut` now says so ("ONE AND THE SAME", verdict `#30 out`) instead of
  three verdicts; the merge climb rose 3689/4203 -> 3750/4258 (zeroinit `pm = NULL` hoisted), no MATCH.
- Not done: wsolve's WEIGHT_KINDS do not include samereg; sharedcounter does not read `--cut`'s counter pairs (only
  samereg's pairs are hints).

### 2026-12-08 (compiler research): recycled induction pointers, statement demand, the radar zero; --cut groups

- **Induction temporaries are recycled from the 32nd table entry on** (0x40d424; reference/BCC32-ALLOCATOR.md,
  "Recycling"): below 32 entries a loop's walking pointer is a new record; from 32 on it is the newest pointer record of
  the nearest earlier sibling loop (then their children's), one register for both loops.  `reference/alloc/probes-
  2026-12-02/lsr.py` traces every request (count, made or taken) and `--force N` opens the gate as a locator.
  loadVehicleDefWithInventory: on pass 13's body (the `oldPlanet;` mention, maintainer's ruling), the quota compares written
  `counted.X[ i ] > stash->X[ i ]`, a counter per quota loop and the weapon loop's value assigned in its compare
  (`if( ( have = counted.m_weaponQuota[ i ] ) > stash->m_weaponQuota[ i ] )`): MATCH (`--variants reference/alloc/
  probes-2026-12-02/loadVehicleDefWithInventory.variants.txt`; not applied: src/ is the workers', and the mention is the
  maintainer's ruling; without pass 13's two edits the loops' change alone is 104).
- **Statement demand is 0x40f2dc** (a Sethi-Ullman count, run after the cut; reference, "Where a statement's demand comes
  from").  buildDamageRegionNodeTables: three linking loops' `node = node->fpNextDetail = f()` as a named `next` each
  (three entries more: the first getNode parameter and the row's common subexpression go below the cut, as shipped),
  with no `aux` local in the link loop: 356 -> 372/407 (381 layout); demand 3 forced on two lines + `c12@1`: 404/407.
- **HudMtrRadar's zero**: no scratch value outlives its statement (0x41bbd3); probes `fstore4.cpp`: no ordinary source.
- **Tools**: `alloc --ranges` read the available registers before 0x418d60/0x418dac set them (the previous function's:
  EBP offered in an EBP-frame function; now read at 0x418db3); `alloc --cut` pairs `Int32`/`int`/`long` alike
  (`shapes.int_class`), prints each pair's weights and ranks a merge into the heaviest entry first, and lists GROUPS (three
  or more of one type whose lives are apart, the sum of their weights: loadTeamDisableSettings' four control pointers,
  12.02); samereg writes each group as one variable (test_shapes `section_samereg_groups`, from e562e730^ — the brief's
  176f2b1e~1 already holds the merge); `--rewrite pad@P` and `--cut`'s ONE ENTRY MORE print the hint of what an entry
  more has been (floats and by-value float parameters, a shared counter, a cast apart from its call).
- `alloc --table`'s "made" column called the optimizer's `@temp`s "list" (they join the record list when made, while
  counting): now "counting".  test_live's onRender weights and two test_alloc checks (FitCaps' frame, the file-static
  rewrite) read today's source, which has matched since: pinned to the texts before (feeb119e^, d34b0d56^, 0ea8ee05^).
- Not done: a natural source for the two remaining weights/demands above; `alloc --source` does not model the
  recycling gate.

### 2026-12-09: the scan against the linked image

The link differed from the original only in the five open functions; the scan still said 72 REF, 1 LOST, two
runtime DIFF rows, 16 uncovered ranges and 99.01%.  Each row, in the link:

- **67 `Vector<T>::increment` REF at 0x00402800, and 68 MATCH rows of the same kind** (other `increment`s and
  `push_back`s at 0x00402814, `SortableVector<..>::compare`, `TS::PointStack::~PointStack`, a TriFan `resize`):
  instances nothing reaches.  ilink32 does not lay them out (the map has only `Vector<void*>::increment` there);
  the scan put them on another instance's bytes by content (`_instances` step 3) and judged the call to their
  own `resize` REF.  The scan now applies the link's rule itself (`Resolver._linked_reach`: roots are the
  non-virtual segments of the modules link.order names; only the first definition in link order reaches
  further) and sets such units aside as `UNUSED` before placing anything (README, "Verdicts"): 676 rows,
  module `-`, no address, the reason in the last column.  The scan's own `_reachable` already knew they were
  not linked, but visited every copy and every library member.
- **`@SimGame@3$vsn` and four `@...Plugin@3$vsn` REF**: their thunk sets ARE laid out, each in its own
  module (simGame.cpp at 0x0059dcfc, ..), with the original's bytes.  A thunk set has no 5-byte fixed run, so
  only a referrer places it; SimGame's vtable was first placed on EarthSiegeGame's identical one (0x006c7f5c)
  and testified 0x00403684, then moved to its own (0x00705304) in `_settle` without retracting that vote.
  `Resolver._other_copy`: a virtual code unit judged REF that matched code refers to at another address where
  its bytes are and it MATCHes goes there.  (The stale testimony itself is left: retracting it on a move
  leaves a one-to-one tie between the vote and the unit's own placement.)
- **`Resource<TS::MaterialList>::unlock` LOST**: not laid out (only ts_partInstance's discarded copy of
  `~Resource` calls it, `link.emitted`'s note); UNUSED now.
- **`@_ftol$qv` (FTOL.ASM) and `___org_stricmp` (STRICMP.C) DIFF**: the wrong member of two.  The link takes
  `__ftol` and `_stricmp` from `src/game/code/stdlib.asm`, which the scan never read; their bytes are the
  original's.  The scan now reads what link.order links besides the sources (`link.order_objects`: the
  `.asm` sources, assembled when stale, and the prebuilt objects under src/; `scan.whole`), so stdlib.asm
  MATCHes and the two members are COPY.  The same brought `_MipBlt` (mipBlit.obj, 0x005f8250) and m_trig.obj's
  six functions in.
- **The 16 ranges of `state/gaps.tsv`**: five open functions; four `$vsn` sets (above); stdlib.asm (above);
  mipBlit.obj (above); CVTFAK.C, CVTFAKW.C, TZDATA.C, _tzset.ASM: runtime members of one or two 6- to 12-byte
  functions, too short for the search, which ilink32 lays out in link order
  (`Resolver._order_neighbours`; TZDATA.C and _tzset.ASM were pulled without a link.order line, now added by
  hand); the import thunks and the zeros after them.  Besides the ranges, 21371 bytes were alignment `nop`s of
  1 to 3 bytes between functions.  The `.text` count is now `match.claimed`: functions, padding between
  claimed bytes, thunks (with the two stamped bytes per DLL group), the section fill.  2004 bytes are not
  claimed: the five open functions and the pads beside them.
- **Totals**: `functions: ... (N open)`, an `unused:` line, the `.text` line by kind, and an `image` line:
  the last `ssm image` of the last `ssm link` (`image.json` beside it) when `link.json`'s object SHA-1s are the
  scanned objects'; `state/progress.json` carries `open`, `claimed`, `image`, `image_note`.  `rounds/merge.sh`
  links and runs `ssm image` before its scan.
- Checked by `scripts/test_link.py` (`test_scan_claims`): no UNUSED segment in the link and every segment
  the link lays out judged; the `$vsn` sets, `__ftol` and `_stricmp` MATCH where the link has them; the
  modules placed by link order where the map puts them; every claimed byte besides functions equal in the
  link (139 pad bytes inside the four modules whose open function is short are not compared as linked);
  no byte of an open function claimed.
- Tests: test_units, test_link (0 failed), test_single (0 match less alone), mutate.py 13 3 (217 valid mutants,
  none MATCH: string 51 REF; constant 70 DIFF; callee 27 DIFF 8 REF 1 LOST; reorder 60 DIFF; mutate.py and the
  xval scripts now scan through `scan.whole`).  xval_old_pairs: 11986 old byte-identical rows MATCH, 1 DIFF,
  49 with no ssm row (instances the old table paired that the link does not lay out are UNUSED now: no address).

### 2026-12-09 (f): two loop counters that are one variable

- **samereg** judges two bare counters by their loops (shapes `_counter_spans`): each declared without an initialiser,
  every mention in a loop that sets it on entry (a for-init `x = e`, or `x = e;` right before a while/do), no span of
  one meeting a span of the other -> one variable, `int k;` dropped, k -> i.  Interleaved loops (k, i, k, i, i, i) are
  apart; a nested pair is refused ("the counters' loops nest").  From 3dbcdb3a `try --shapes
  sharedcounter,samereg,mergevar,splitvar` now has 38 variants, 1 MATCH (689/689); the merge climb is MATCH in one step.
- **splitcounter** gives the reverse (`_counter_halves`): `T i;` counting loops apart -> `T i; T k;`, k counting one
  loop after the first, a run to the last, or two loops (at most SPLIT_PAIRS_MAX = 6 loops).  On HEAD's matched text it
  gives 24 variants, none MATCH (k on loops 2, 4 is 527: `int k;` sat two lines lower in 3dbcdb3a, 547).
- **`alloc --cut`**: such pairs are marked `counters of loops apart` and come first when both share a register and the
  verdict is ONE ENTRY FEWER (`merge_candidates(.., fewer=)`); the hint file feeds them to samereg first.
- The five open functions, `--shapes samereg,splitcounter --climb --beam 3`: no step in any (only SPMainDelegate::
  onNewContentControl generates variants, 5 samereg pairs, none a counter pair).

### 2026-12-12: a second build (1.004), and what its first round showed in the tool

The tree that builds 1.003 is being taken to 1.004 from the same sources (`rounds/build-1004.md`).
`ssm.json`'s `builds` names another original: `bin/ssm --build 1004 CMD` (or `SSM_BUILD=1004`) is every command
against `reference/exe/Starsiege_1004_ssp.exe`, compiled with `-DSTARSIEGE_VERSION=1004` (the build's `flags+`),
with its own state (`builds/1004/state/`), link order (`builds/1004/link.order`, a copy of 1.003's so far: nothing
derives or links it yet), scratch (`<checkout tag>-1004`) and address markers (`//@1004 0xVA`; a plain `//@ 0xVA`
is the default build's and is skipped: `match.mark_for`). It has no function-start list (`"functions": ""`):
one derived from call targets and relocated pointers put 1,154 starts inside known functions on 1.003 and was
dropped; a Ghidra analysis of the 1.004 image is the source to use. `scripts/build_changes.py` sorts a build's
DIFF functions into `layout` (only numbers differ: a class changed) and `code`, and lists the number pairs by
source line (`builds/1004/changes.tsv`, `pairs.tsv`). `rounds/merge.sh` gates every build and rewrites those
tables; it fails when ANY build regresses.

State of 1.004 after the layout round: 16428 MATCH, 23 REF, 109 DIFF, 27 LOST (159 open), 91.72% of `.text`
(from 15001 MATCH, 1567 open: nine classes' new members cleared 1,427 addresses). Open: 107 functions whose
code changed, `rbterr.lib` (1.004 links a rebuilt terrain library; ours is 1.003's), then the link order, the
data and the image.

Two defects the round met, fixed and reproduced the same day:

- **A function the whole scan placed had no address when its file was checked alone** (`diff`: "no address
  known"; `tu`: LOST; `try`: no score), unless another module matched there. The scan places some DIFF
  functions by a caller in another file or by resemblance. `state_copies` now also gives `.placed` (this file's
  DIFF and REF rows at an address nobody else matches): `tu` says where the scan had it, `diff` and `try`
  compare it there (`MERadio::onAdd`, `ssEcmEnabledAndPositive` under `--build 1004`).
- **`ssm data FILE` called the majority's base the data's start.** When the original has bytes more after the
  file's first static, every later reference implies a higher base: simTed.cpp against 1.004 read "base
  0x7370e4 by 174" with its head at (-4), "we have 4 bytes the original has not", when the data starts at
  0x7370e0 and a 4-byte static was missing at +0x10. The start is now the first run's base that two references
  share, the majority is named beside it when it differs, shifts are against the start, and the bytes are
  compared run by run, each at its own base.

### 2026-12-15: 1.004 closed

1.004 is 16844 MATCH, 0 open, and its linked file is the original (README.md, "The 1.004 build"). What it took
after the layout round: the functions whose code changed (worker rounds of five), the OpenGL light map manager
and the Interior's two renderers (`itrlightmapmanager.cpp`, `itrrender.cpp`), and the new terrain as source
(`src/engine/Terrain2/code/terrData.cpp`, `gridToTerr.cpp`, `terrRender.cpp`: 1.003's image has none of it, and
`rbterr.lib`'s members are a build close to 1.004's, read for names and types). `builds/1004/link.order` is
derived from the 1.004 state (`bin/ssm --build 1004 link --derive-order`). The last differences, each found by
`ssm --build 1004 image` after the scan read 0 open:

- **One unit where the tree had two.** 1.004's string pool has unpackVehicleState's literals between the header
  literals and `TaggedClass::dump`'s format, after `Vehicle::t`: `ssVehiclePersist.cpp` was part of
  `ssVehicleNet.cpp`'s unit. `image FILE --why` named it (a virtual table and a type descriptor "outside this
  module's range", literals "the original has no room for here"). The merged unit links 1.003 identically too.
- **An empty function the scan had no row for**: `TerrainRender::renderWaterBlock(bool)` is one `ret` at
  0x0060562c (`.text: 2973692 of 2973696 bytes`; `image --functions`: "the original's room 488").
- **A discarded copy's MATCH stood for the linked copy** (`HazeTriCache::emitFan`, `if (hazed == true)` against
  `if (hazed)`: 42 bytes): `rbgfx.lib`'s member of the same inline matched at the address, ours, the one linked,
  did not. A whole scan's row for a virtual segment is now the verdict of the copy the link lays out
  (`Resolver.kept`, `cli.rows`; `scripts/test_link.py`). With the wrong form back the scan reads 1 DIFF.
- `Vehicle::unpackUpdate`: 1.003's never-used `bool unusedFlag;` is not in 1.004 (one record fewer in a table full
  at 127 entries lets one more temporary in).

### 2026-12-16: the volume tools, and a second compiler

`extract.exe`, `vtList.exe` and `vt.exe` (`src/engine/Tools/Vt/code`, with the engine's Core, gfxio, Ts3 and Ml
sources) are each their original byte for byte. No engine function needed another revision, form or flag: what
differed from Tribes' text was the tools' own files (a usage string, `printf` for `cout`, a `FindMatch` size, the
volume opened with the default size). What the tool learned:

- **A build's compiler** (`config.py`): `"compiler": NAME` reads the tree from the key NAME (`SSM_<NAME>` first)
  and puts it in `bc` for that build; `cfg.tree(..)` finds a file under it case-blind (BCB3's names are upper
  case); the prefixes' `C:\BC5` is re-pointed to the build's tree (`bcc._map_tree`), and a tree without
  `BIN/bcc32.cfg` gets `-I`/`-L` on the command line after the build's own `-I` (its `bitset.h` must not hide the
  engine's). The object cache's recipe holds the command, so the trees' objects never mix.
- **`"sources": "order"`**: a build compiles and assembles only the files its `link.order` names.
- **5.3 compiles each function into a virtual segment of its own** (translator COMENT "Borland C++ 5.3":
  `omf.Obj.translator`); `_TEXT` holds only `_STCON0_`/`_STDES0_`. Such a segment is the module's own
  (`link.own_function`: `state_rows`, `tu`, `--derive-order`), and a module with no placed `_TEXT` is placed
  before its first placed segment (`Resolver._text_before_segments`). ilink32 3.0's map starts such a module's
  row unaligned (`image._layout` rounds it up).
- **A prebuilt member's code inside another object's MATCH is unplaced** (`_settle`): rbml.lib's `m_base.asm`
  `m_sqrtf` was found inside `m_matf.asm`'s `m_Point3F_lenf`.
- `registry.cpp` is linked though none of its code is: it is the first to define `Vector<void*>`'s members,
  which the original has after `m_qsort`. The runtime members too short to search for are hand lines.
- The link is the studio's make file's, `-c -w-dup -V4.0 -m -s -v -Tpe -ap` (`-v`, else the COFF header says
  debug stripped; `-m` before `-s`, else the map has publics only). The stamp sets only the fields it always
  did.

`VMerge.exe` was tried next and set aside (nothing of it is in the tree). It is another build: the studio's
debug one with the runtime DLL (`cw3240mt.dll`, so `CW32MTI.LIB`, startup `c0x32.obj`; May 1998), compiled
with `BUILTINS.MAK`'s DYNAMIC and DEBUGNOOPT flags, `-5 -O2 -a4 -f- -ff -k- -x- -pr -Jg -v -V -P -tWE -DBORLAND
-DSTRICT -DEXPORT= -DWIN32 -D_RTLDLL -v -vi- -pc -DDEBUG -x -Od -k` (with `-O2 -vi` after them `main` is
scheduled; without, 208 of its 216 instructions are the original's once stack offsets are set aside, the frame
one 4-byte slot apart). Tribes' `vmerge.cpp` with these
gave a first scan of 231 MATCH, 57 open: the engine of that date under `DEBUG` (its asserts compiled in) is
another revision of Core than the tree's. Two things in the tool stop it before that: `stamp` refuses the
original itself ("hint/name pad KERNEL32.dll CloseHandle: .. belongs to another import structure": the DLL
runtime's import tables are packed otherwise), and its `.rsrc` (one resource) has no source. Next: texTable.exe
(also a debug build, 1999), InfiniteSpawn.exe (a release build, static runtime, January 1999), BaBuild.exe
(release, June 1999), one at a time (`reference/tools/README.md`). (The stamp's refusal is fixed since: the
hint/name pad goes by the entry's length, below.) Since judged, `--build vmerge`, 52 rows open: "2026-12-16
(later): the studio's debug builds".

### 2026-12-16 (later): RemapArt, InfiniteSpawn and BaBuild

`RemapArt.exe` (5.02): the studio's `remapart.cpp` builds it with one change (the pixel loop as one loop, as the
binary has it). The engine it links is older than every game build found: byte searches of 1.000 and 1.002 show
both lack `Base::getClassName` and `GFXFont::isValidChar` and write ` VOL` volumes; RemapArt lacks both functions
too but writes `PVOL` and has the Core destructors' heap check in a local of its own, so it predates 1.000. That is
`-DENGINE_PRE_1000` in the build's flags, `#ifdef`/`#ifndef ENGINE_PRE_1000` in `volstrm.cpp` (`openFile`'s
`AssertISV` line by `#line 115`; `createVolume`, both `openVolume`, `closeVolume`), `stringTable.cpp` (the two
destructors), `PERSIST.CPP` and `g_font.cpp` (the functions left out). Two tool fixes came from it:
- the stamp's hint/name pad: the pad that takes an entry to an even length goes by the entry's length, not its
  address (RemapArt's names start at odd addresses, and the stamp refused the original);
- the stamp's unwritten code runs: the runtime's SETARGV.C (and RAND.C in the game) has LIDATA pads (`87 db`)
  no record writes; ilink32 leaves there what its buffer held, here QSORT.C's code at the same offsets, and the
  studio's link something else. Two links of the same input, also with `-x` or `-v`, give the same bytes there
  (ilink32's buffer is deterministic for one input), so the evidence is the object's records leaving the bytes
  unwritten and our link differing from the original only there. `stamp._code_pairs`: a module of one code
  segment with such runs, each inside the module's row of the map, no relocated operand in it.

`InfiniteSpawn.exe` (5.3): `<tribes>`'s `spawnIt.cpp` is version 1.0; the binary is 1.1, with a port argument and
a GameSpy query over UDP to the server it watches. Written from the binary: `buildQuery`, `readResponses`,
`sendPing`, the socket branch of `checkResponse` and `WinMain`'s set-up; its packet is its own (a 2048-byte body,
8 more than the master server's `mstrsvr.h`). One tool fix: `ssm try` on a build whose flags give the object its
own debug records but whose functions are all virtual segments (5.3) compiled the file, not the variant, for every
row (`bcc.compile_pair`'s fallback and the debug twin dropped `at`); a variant now compiles as itself, the try cache
is version 4, and `try`'s file count counts a 5.3 unit's own segments. The volume tools' builds had the same fault.

`BaBuild.exe` (5.3): `<tribes>`'s `babuild.cpp` as it is, and the engine as it is, at the first scan; the link
order alone took work. Its Core is a subset of vt's (no `m_qsort`, `filstrm`, the LZH and RLE streams, `memstrm`,
`volstrm`), `stringTable.cpp` comes after `filrstrm.cpp`, and `registry.cpp` (a hand line) follows `filrstrm.cpp`:
the original has `Vector<void*>::resize` there.

`texTable.exe` was tried next and set aside (nothing of it is in the tree). It is the studio's plain debug build,
`BORLAND.MAK`'s `dbCPPFLAGS` then `optCPPFLAGS`: `-5 -O2 -a4 -f- -ff -k- -x- -pr -Jg -v -V -P -tWE -DBORLAND
-DSTRICT -DEXPORT= -DWIN32 -v -vi- -pc -DDEBUG -x -Od -k -O2 -vi` (without the trailing `-O2 -vi` nearly nothing
matches). With `<tribes>`'s `TexTable.cpp` and the Core, gfxio and Ts3 modules its asserts name, the first scan
gave 488 MATCH, 16 REF, 22 DIFF; what is left is nearly all `__LINE__`: every `AssertFatal` passes its line, and
the engine files here are not laid out line for line as the studio's. Against `<tribes>`'s text the linked files
carry 65 `//@WRITTEN` marker lines (blkstrm 5, filrstrm 2, filwstrm 5, streamio 10, `PERSIST.CPP` 14, g_font 9,
..) and other line shifts (stringTable, resManager, `PERSIST.CPP`, g_font's 30 added lines), and the tool's own
`TexTable.cpp` is a later revision (13 lines longer before `TexGrid::load`'s assert). Bringing those lines to the
studio's without moving the release builds' `AssertISV` lines is the work it needs; `mpMerger.exe` is a debug build
of the same engine files (and a `vector.cpp` `<tribes>` lacks), so it waits on the same. Both are built byte for
byte since, texTable from a version of its own and `TexTable.cpp` unchanged (most of the shifts above were the
studio's include path, not the text): "2026-12-16 (later): the studio's debug builds".

### 2026-12-16: zedShape, zedBuild, zedLight and Launch

`RemapSkins.exe` (5.02, July 1998, no source) was tried first and set aside (built since: "2026-12-16 (later): the
1998 engine"). Its
own code (0x401108 to about 0x401c54, 2.7 KB: "Starsiege Skin Remaper", `skins.ipl`, a `findfirst` loop over
`*.bmp`, "Remapping: %s", COMCTL32's `InitCommonControls`) is a relative of RemapArt's, but the engine it links
is another revision than any here: `GFXBitmap` has no 16-byte `m_cacheInfo` (the width at +0, not +0x10),
`readMSBitmap` is 1512 bytes against our 444, `Vector`'s constructor and destructor are inlined,
`Phoenix_Assert::process` has a 256-byte buffer (ours 1024), FileWStream's constructors and `open`, g_pal's
constructor, both `load`, `read` and `write` differ, and one of g_bitmap's twelve functions matches. The first
scan with a stub `WinMain` and the `ENGINE_PRE_1000` engine: 444 MATCH, 16 DIFF, 17 LOST. A module between `base`
and `filrstrm` (0x40200b to 0x4022f8, 749 bytes; the strings `.dat`, `.sdt`) is likely an older `stringTable`.
Doing it means writing that older gfxio and Core as a third engine branch.

The three zed tools (5.3, console, static runtime) are `<tribes>`'s sources unchanged, with the engine's Tribes
branch, `-DENGINE_TRIBES` (README.md has the list). It came from zedShape's first scans: `-DENGINE_PRE_1000` gave
`stringTable` and `volstrm` but not `PERSIST.CPP`'s lookups or `writeString`'s `maxLen`, so the new define takes
the pre-1000 forms of those two files (`#if defined( ENGINE_PRE_1000 ) || defined( ENGINE_TRIBES )`, in place,
no line moved) and Tribes' forms elsewhere. The original had a module between `base` and `m_qsort` that no
function of ours claimed: an `_STCON0_` building a static with a bool and two `Vector(5)`, and `@$xt$8StreamIO`.
That is `bitstream.cpp`'s static `HuffmanProcessor`, whose Tribes destructor checks the heap in a local; with
that, a hand line puts the module there. zedLight's `ITRCollision` differed through `TS::Material`'s size (76
against Tribes' 72: no `fnRenderSame`); the 1.004 form of `hitSolidNode` made it worse and was not kept.

What is left in zedBuild (3 bytes) and zedLight (7) is one thing, measured: where a function builds an array of
objects with a destructor, 5.3 pushes `_vector_new_ldtc_` a mode word whose low bits are the mode and whose upper
bits are whatever bcc32's heap held (0x018d0918 in the original's `ITRPortal::buildPVS`, ours 0x01f30918;
`_STCON0_` of itrportal 0x00fa3cf8 against 0x018f3cf8). The runtime reads `& 7` alone. A `-D` of 93 characters
added to the command line moves ours by 0x78, so it follows the compiler's environment (its command line and
memory), not the source; no source form gives the studio's. The stamp sets only bytes the linker leaves
unwritten; these the compiler writes into the object, so it is not extended, and the files are reported as not
identical. Each such function has an `// OPEN:` line. Closing them would need bcc32 run with the studio's heap
state, which is not known. The LOST rows are short `_STCON0_`/`_STDES0_` (12 bytes) and `polyBSPClip.cpp`'s
template instances, which the link places where the original has them (the image shows no other difference).
(Closed the same day: "2026-12-16 (later): compiler operands".)

Hand lines: `bitstream.cpp` and `registry.cpp` in all three (each verified: without it the image moves);
zedLight's `tplane.cpp` (`TPlaneF::intersect` at 0x0040f42c) and `m_euler.cpp` (between `m_dot.asm` and
`m_matf.asm`); zedLight takes `m_euler.cpp` and `m_random.cpp` as sources (the `rbml.lib` members are of other
sizes), adds `RVecAlloc.cpp` (`_rvAlloc`) and `lzhwstrm.cpp` (unresolved without). Set by trial: the link
orders (derived, then the modules with no address removed: `ts_material`, `m_matf.cpp` in zedShape; `filstrm`,
`lzhwstrm`, `rlewstrm` in zedBuild; the console and other Ts3 units in zedLight) and the output names, which are the
export directories' module names (`zedLight.exe` for the file `zedlight.exe`, `launch.exe` for `Launch.exe`).

`launch.exe` (5.3, GUI): its one function, `WinMain`, written from the binary (`<tribes>/darkstar/Tools/autorun`
has no `CreateProcess` and is not it): `STARTUPINFO si = { 0 }` and `PROCESS_INFORMATION pi = { 0 }` (5.3 copies
both from zeroed data), six field stores, `CreateProcess( NULL, lpCmdLine, .., NORMAL_PRIORITY_CLASS, .. )`; it
matched as first written. The runtime's small members are hand lines, as InfiniteSpawn's.

Open then: RemapSkins (above; identical since, "2026-12-16 (later): the 1998 engine"). An engine change must leave
all four identical.

### 2026-12-16 (later): compiler operands

The runtime first: C++Builder 3's `CW32MT.LIB` member `vnewldtc.cpp`, disassembled (nothing run), is
`_vector_new_ldtc_( void *p, unsigned size, unsigned count, unsigned mode, void *ctor, unsigned dtorMode, void
*dtor )`, cdecl. The normal path reads `mode` (`& 0x10`: store the count; `& 7`: how to call `ctor`) and never
`dtorMode`. Its catch-all handler, run only when a constructor throws part-way, loads `dtorMode` (`mov
edi,[ebp+0x1c]; and edi,7`) to choose, by a jump table over 0..5, how to call `dtor` on the elements already
built (0: no call, 4: `__ErrorExit`, else `call [ebp+0x20]`). Where the class has no destructor bcc32 5.3 pushes
`dtor` = 0 and a `dtorMode` it never set: there is nothing for it to choose, and its low bits are garbage as well
(PolyBSPClip: ours 0x0822cf70, the original 0x0822cdd4). With a destructor (the runtime's own Rogue Wave members,
allstl.cpp and rwlocale.cpp, 13 calls) it pushes `offset dtor`, relocated, and `6a 01`, a real mode.

So `omf.garbage_operands` takes, in a Borland C++ 5.3 object only, the `push imm32` after `push 0` and before a
relocated `push offset ctor`, with no fixup on it, followed by pushes, `lea`, `mov` and `add` that make exactly
seven arguments, ending at the call whose fixup is `_vector_new_ldtc_`. `match._gaps` compares it as wild (the
row: `compiler garbage set aside: +0x..`); `stamp._garbage_pairs` finds it from our link (the segment placed by
the map, inside the module's row, `6a 00 68 .... 68` around it, no relocation on it, the constructor's operand
relocated), pairs it at its function's original address from state/ (a virtual segment's name also under `-`:
`emitSurfaceLight`'s parameter holds `%`, so state/ calls it a template instance), and sets the original's four
bytes, counted apart on the `stamp:` line. Sites, in every 5.3 build's linked objects: zedBuild
`ITRPortal::buildPVS` +0x187 (ours 0x01f30918, original 0x018d0918) and itrportal's `_STCON0_` +0x11 (0x01633cf8,
0x00fa3cf8); zedLight `ITRBasicLighting::MapData::set` +0x17e (0x016345b8, 0x00e145b8) and +0x316 (0x01ff0328,
0x01840328), `ITRCollision::ITRCollision` +0xf (0x08294a60, 0x08294968), `PolyBSPClip::PolyBSPClip` +0xf
(0x0822cf70, 0x0822cdd4), `ITRBasicLighting::emitSurfaceLight` +0xf3 and `HuffmanProcessor::buildTables` +0xc4
(0x08004f88 in both). zedShape's and extract's objects have buildTables's too, but their links discard the segment.
No 5.02 object is read.

With them placed, itrportal's `_STCON0_`/`_STDES0_` and polyBSPClip's template instances came out of LOST by
themselves. One more LOST row was a tool bug: `Resolver._text_before_segments` placed a 5.3 unit's `_TEXT` before
the first segment only ONE module defines, and itr3dmimport.cpp's first is `TPolyVertex`'s constructor, which
other units define too; it now also takes the segments the link keeps in that module (`kept`). zedBuild: 976
MATCH, 0 open; zedLight: 1137 MATCH, 0 open; both `file: identical`.

Noticed, not changed: `link.own_function` takes any 5.3 segment whose name holds `%` for a template instance, so a
function with a template parameter (`ITRBSPBuild::buildTree( .., Vector<unsigned long> *, .. )`) gets module `-` in
state/; `ssm image` then starts itrbsp.cpp after it and reports 9564 `.text` bytes "elsewhere" at the modules'
original addresses in zedBuild, though the file is identical. (Fixed: "`ssm versions`, three scan faults" below.)

### 2026-12-16: matilda2, the first Microsoft target

`reference/tools/matilda2.exe` (the material-list editor, MFC, Visual C++ 6.0 debug build: cl 12.00.8168, link
6.00.8168, Feb 23 1999) is `--build matilda2`, `"toolchain": "msvc"`, `"compiler": "vc6"` (`<vc6>`, `scripts/ssm_config.py --vc6`).
It is judged function by function; it is not linked (`ssm link` drives ilink32 only).

    bin/ssm --build matilda2 scan     # functions: 1487 MATCH  41 REF  131 DIFF  13 LOST  1 EXTRA  (186 open)

**Matilda's own sixteen files are all MATCH: 450 functions** (248 functions and 202 exception funclets, each
`__unwindfunclet$..` and `__ehhandler$..` a unit), plus 413 MATCH template instances, inlines, vtables and type
descriptors (module `-`) and 15 of MSVCRTD's static objects (`crtexew.obj`, `chkstk.obj`, ..). The sources are
`<tribes>/darkstar/Tools/Matilda/{Code,inc,Res}` unchanged, in `src/engine/Tools/Matilda/{code,inc,res}`.

**What ssm gained** (`ssm/coff.py`, `ssm/msvc.py`; `scripts/test_coff.py`):
- `coff.py` reads a COFF object or archive into the `omf.Obj` the rest of the tool reads. With /Gy (which /ZI
  implies) each function is a COMDAT section of its own, named by its COMDAT symbol; selection "no duplicates" is
  an ordinary section, any other (inlines, templates, `??_C@` strings, vtables) a virtual one. Associative
  sections take their parent's selection; a function's `.text$x` is one section named by its `__ehhandler$`
  label and split into units at its labels. A weak external (`??_E` to its default `??_G`) is its tag. The C
  runtime's absolute symbols (`__except_list` = 0, from MSVCRTD's `dllsupp.obj`) are written into the bytes, not
  kept as fixups: the linker records no relocation for them. Line numbers come from the COFF line records plus
  each function's `.bf` line. Import libraries are in the short format (MFC42D's entries are ordinals), and
  OLDNAMES.LIB's weak externals make `__imp__stricmp` (the header's `stricmp`) the slot of the entry `_stricmp`.
- `msvc.py` drives `CL.EXE` under wine in the private prefixes: `C:\VC6` is the tree, the studio's drive `D:` a
  scratch directory whose `darkstar` holds a link to each entry of `src/engine` and an `inc` merged from the
  libraries' headers (the studio copied every library's headers into `D:\darkstar\inc`, so the assert strings
  read `d:\darkstar\inc\ts_material.h`). Each file is compiled from the directory and under the name the
  studio's build used (`msvc.names`, `msvc.groups`: `__FILE__` is `d:\darkstar\tools\matilda\code\x.cpp`
  in lower case for seven of Matilda's files and `D:\darkstar\Tools\Matilda\Code\X.cpp` for six, `code\x.cpp`
  for the engine's, whose make files ran in the library's directory), one run directory per compile, into the
  object cache with its own recipe.
- `pe.py`: a Microsoft image (linker 6+) has `.rdata` before `.data`, and its incremental-link table (`ilt`: 288
  `jmp` thunks from 0x401005); `follow(va)` takes a thunk to its function. `match.py` follows it wherever an
  operand's target is read (implied addresses, callers, tables), places a COMDAT by its placed neighbours in
  section order (int3 padding, 16-byte alignment; funclets in a row of their own), and takes 0xCC as padding.
  `asm.py` prints a thunk as the function it jumps to. Nothing of this is reached for a Borland build.

**The flags, measured.** Matilda: `/GB /Zp4 /MDd /W3 /GR /GX /ZI /Od` with the studio's defines and
`/D_AFXDLL /DENGINE_TRIBES`. `matilda2.mak` (an older revision of the project: `/MTd`) has `/Gz`; the binary is
`/Gd`: its free functions return with `ret`, and their callers pop the arguments (`/Gz` gave 437 MATCH, `/Gd` all
of Matilda's). The engine libraries: `makes/MSVC.MAK`'s `CPPFLAGS` with its debug set `/Od /Gd /Zi /DDEBUG
/D_DEBUG /MDd` (`DEBUGNOOPT`; the default `dbopt` set's `/Gr` passes the arguments of static members in registers
where the original pushes them), Dgfx with `/DNODLLAPI /DM_NOFILEIO` and its `glide` include directory, every
engine file with `ENGINE_TRIBES` (`TS::Material` of 72 bytes: Matilda went from 283 to 437 MATCH with it). The
engine is not compiled with /Gy: its functions follow each other unaligned, in source order, and are called
directly, not through the thunk table.

**The engine in the image** (its `code\x.cpp` assert strings, and what matched): Core's `base`, `resManager`,
`volstrm`, `filrstrm`, `PERSIST`, `streamio`, `filwstrm`, `resDictionary`, `stringTable`, `lzhrstrm`, `rlerstrm`,
`blkstrm`, `memstrm`, `lzhwstrm`, `rlewstrm`, `filstrm`, `m_qsort`, `lzhuff` (in that order: the library's pull
order); Ts3's `ts_material`, `ts_PointArray`, `ts_vertex`, `ts_camera`, `ts_light`; Dgfx's `g_cds`, `g_surfac`,
`p_funcs`, `p_edge`, `g_fontrend`, `b_draw`, `r_draw`, `l_draw`, `g_point`, `g_clear`, the assembler modules
(about 0x431b60 to 0x436d90: `gfx_draw_bm`, `gfx_scan_edges`, `GFXasmLine2D`, `RasterizeRect`, ..), `p_txcach`,
`g_clip`, `writfunc`, `m_random`, `g_pal`, `gfxRes`, `g_bitmap`, `g_barray`, `g_font`. No Ml module, no device
(`gOGL*`, `glide*`, `gsdevice`, `g_ddraw`, `gdmanag`), no `g_mem`, `ts_shape` or `ts_shapeInst`: their few
"matches" were other modules' functions of the same bytes. `sources` names the 16 Matilda files and these.
`stringTable.cpp` gained Tribes' `_MSC_VER` form of its two destructors (`_heapchk`, `_HEAPOK || _HEAPEMPTY`,
"Heap error." once each, as the image's strings have it) under `#if defined( ENGINE_TRIBES ) && defined(
_MSC_VER )`; the Borland builds do not see it.

Per module (MATCH/REF/DIFF/LOST/EXTRA): Core: PERSIST 36/0/4, base 12, blkstrm 14/0/7, filrstrm 16/0/1, filstrm
15, filwstrm 14/0/1, lzhrstrm 12/0/1, lzhuff 13, lzhwstrm 13/0/2, m_qsort 1, memstrm 11/0/1, resDictionary 8,
resManager 34/0/5, rlerstrm 11/0/1, rlewstrm 11/0/2, streamio 17/0/2, stringTable 13/0/3, volstrm 66/0/7. Ts3:
ts_material 45/0/8/2, ts_PointArray 8/4/6, ts_vertex 4, ts_camera 1/0/14/9, ts_light 5/0/23/2. Dgfx: b_draw 2/2,
g_barray 9/0/3, g_bitmap 10/2, g_cds 22/0/9, g_clear 1/1, g_clip 10, g_font 32/3/4/0/1, g_fontrend 2, g_pal
20/0/1, g_point 1, g_surfac 13/0/4, gfxRes 26, l_draw 0/1, m_random 5, p_edge 4/10, p_funcs 42/6/5, p_txcach
28/3/6, r_draw 1/1, writfunc 1. Header inlines and templates (module `-`): 413/8/11.

**What differs.** Of the 128 DIFF addresses, **103 differ only in the line numbers an assert passes** (`push
0xbf` against our `0xc0`; the same instructions otherwise): the original's revisions of the engine files are not
ours line for line. By file, the original's line against ours: blkstrm 7 functions (106/107, 49/50, 59/60,
246/248, 170/172, 70/71 74/75, 129/131 145/147), PERSIST 4 (253/318, 435/504, 317/384, 246/311), volstrm 7
(1785/1872, 1232/1288, 1794/1882, 1241/1298, 1343/1404, 668/686, 1809/1899), resManager 3 (453/461, 466/474,
517/525), stringTable 3 (34/35, 111/118, 44/50), streamio 2 (178/197, 149/160), filrstrm 221/223, filwstrm
229/234, lzhrstrm 235/239, lzhwstrm 2 (430/434, 418/421), memstrm 191/192, rlerstrm 148/153, rlewstrm 2 (294/299,
114/118); g_cds 9 (318/319 .. 573/578), g_font 4 (201/202, 598/601, 978/1014, 783/787), g_surfac 4 (94/99,
75/80, 266/267, 162/167), p_funcs 5 (590/605, 672/688, 643/658, 145/147, 139/140), p_txcach 6 (131/134 ..
769/775), g_barray 3 (540/541, 505/506, 439/440), g_pal 699/700, b_draw's `getAddress`/`getStride` (g_surface.h
272/273, 283/284); ts_light 16 (93/94 .. 614/620), ts_PointArray 6 (94/103 .. 587/601), ts_material 5 (224/344,
418/548, 201/226, 329/456, 137/161); in headers: persist.h's `TaggedClass` constructor (218/227, 221/230; three
instances), ts_material.h's `getMaterial` 405/437, `setDetailLevel` 376/408, `getTextureMap` 335/367,
g_surface.h's `unlock` 241/242 (the full list: file, function, both lines, is the measurement's TSV, not kept;
`ssm diff` shows each). The 25 others: `TS::Camera` is 0x2c bytes larger in ours (`[ecx+0x138]` against
`[ecx+0x164]`: 5 functions, plus 9 of ts_camera's placed at a neighbour of another size, and 9 LOST); ts_light's
`SceneLighting` (5, placed off by a neighbour's size); `Material::getElasticity`, `getFriction`, `load` (another
member type: `and edx,0xff`); `ResourceManager::purge` (a local of another type, and its overload placed off);
`GFXSurface::disposeRasterList` (placed off). These are revision differences, left as they are (no line moved, no `#line`).
The REF rows are the Dgfx assembler modules' symbols (not built: `p_edge`, `b_draw`, `l_draw`, `r_draw`,
`g_clear`, `g_bitmap`'s `gfxBitmapInvert`, `p_txcach`), g_font's two statics in another `.bss` order, and Ml's
inlines calling them. The EXTRA is `GFXFont::isValidChar`, which the original lacks (as `ENGINE_PRE_1000` has it).

**The link, read from the image** (nothing stamped; not linked by ssm):
- One incremental link's layout: .text starts with 5 `int3` and the 288-entry thunk table (in no address order:
  149 descents in 287 steps), then Matilda's objects in the project's order (ChangeLighting .. TEXEditDlg; StdAfx
  has no code), each function 16-aligned and followed by `int3` padding that grows with its size (about a quarter
  of it, rounded to 16: 922 bytes leave 224, 515 leave 128, 30 leave 16; the incremental linker's room to grow);
  then the engine libraries' members in pull order (Core as above, then Ts3, then Dgfx), MSVCRTD's static objects,
  and the funclets (`.text$x`) from about 0x450000. No module is out of place and no hole is left, so no relink
  moved a function; but the PDB's age is 4 and its signature Feb 18 1999, and the debug directory's time stamp
  (22:52:59) is 13 minutes older than the header's (23:05:36): the last link was an incremental relink.
- Sections: `.text` 0x74af0, `.rdata` 0x53fa (the debug directory first, then strings, vtables, RTTI, the
  `.xdata$x` tables), `.data` 0x1ec04 (raw 0x13000: `.bss` folded in), `.idata` 0x1783 (5 DLLs: MFC42D 233 by
  ordinal, MSVCRTD 62, KERNEL32 29, GDI32 15, USER32 9; IAT at 0x49b7d0), `.rsrc` 0x3b43 (icons, menus, 10
  dialogs, strings, accelerators, a version, four MFC `DLGINIT`s: `res/matilda2.rc`), `.reloc` 0x5d17 (80 blocks,
  9810 entries, in page order). File alignment 0x1000. The CodeView NB10 record (59 bytes) follows the last
  section, outside every section: `D:\darkstar\Tools\Matilda\Exe\matilda2.pdb`.
- Rich header (key 0xdf6c3c95; ids as the usual tables name them): C++ (id 11) build 8168 66 objects, C (10) 11,
  import entries (1) 348, `cvtres` 5.00.1720 (6) one, linker 6.00 (4) 5, linker 5.12 (19) 6, aliasobj (12) 3,
  MASM 6.13 (14) 2 (the runtime's), and 17 objects with no id (0): `makes/MSVC.MAK` assembles with MASM 6.11
  (`MASM ?= C:\MASM611`, `ml /coff`), older than the Rich ids, so these are likely the Dgfx assembler modules.
- LINK.EXE runs under wine (a trial in scratch: the cached objects, the engine objects as three libraries,
  `matilda2.rc` through RC.EXE): it pulls Core's members in the original's order exactly, but writes no
  incremental link (`LNK4073: cannot create map for .ILK file; linking nonincrementally`) and without the Dgfx
  assembler modules stops at 79 unresolved externals. Building the image would need those modules (MASM 6.11,
  not on this machine) and an incremental link, whose thunk order and padding are the linker's own state.

Open: the line constants (a revision question: each engine file as the studio had it in February 1999, which
the tree does not have), `TS::Camera`'s layout, the Dgfx assembler modules, `ssm link` for a Microsoft build.
The `.text` line counts no `int3` padding as ours (`match.claimed` knows `nop` runs only), hence 33.80%
(fixed below: 56.34%).
`Zed.exe` (the other Visual C++ 6.0 build in `reference/tools/`) is not looked at.

### 2026-12-16 (later): the sources as versions

The first round of the repository's reorganisation (README.md, "Versions"). The maintainer's decision: one text
per version, whole files, no version conditionals, so that what changed between two versions is a `diff`.

- **`ssm` reads versions** (`ssm/versions.py`). `src/` holds version directories `yyyy-mm_version`; each has a
  `version.json` with `parent` (null for the base) and `removed` (paths the parent has and it has not). The parent
  is recorded there and not in `ssm.json` so that a version is self-contained and a new one needs no tool change;
  a build names only its `version` (`ssm.json`'s top level: `1999-06_1.003`, which the default build and every tool
  build inherit; `--build 1004`: `1999-08_1.004`). Each build compiles from a merged view in its scratch,
  `<work>/view`: real directories, one link per file to the nearest version's copy (names compared whatever their
  case, the parent's spelling kept), synced by every `Config()` (about a tenth of a second, under a lock); a regular file found
  there is moved to `<work>/view-stray/` with a warning. `cfg.src`, `include`, `after`, `libs` (and so `resources`,
  `exclude`, msvc's `D:\darkstar`, the link prefix's `c:\src`) are read in the view, so the compilers see one tree
  under the same relative names as before and a quoted include finds the version's header beside the base's file
  (`scripts/test_versions.py` compiles one both ways). Module names are the path under the version directory:
  `state/`, every `link.order`, `ghidra_functions.txt` unchanged.
- **Cache keys**: an object's stamp is the content of the source and the headers it read (now through the links;
  `bcc._content` keys its memo by device and inode too, so a link turned to another version's copy is another
  file); the recipe names include directories as `src/<path>` relative to the versions directory, so it is the
  one it was and one in every checkout; a worktree seeded from the main checkout maps the donor's view to its own.
  The move recompiled everything once (the recorded dependency paths changed); the second scan compiled 0 of 537.
- **Paths a user gives**: a real file (`src/1999-06_1.003/game/code/PlayerManager.cpp`), a path under the version
  (`game/code/PlayerManager.cpp`), or the old `src/game/code/..` (read as the module); `versions.locate` refuses a
  real file the build does not compile and names the one it does. What `ssm` prints and the commands it writes
  (`outline --order`'s `ssm move` lines, `--text REV`'s `git show`) name the real file (`cfg.real`).
- **The split**: the 79 files with `#if STARSIEGE_VERSION` became a base copy in 1.004's form
  (`src/1999-08_1.004/`) and a 1.003 copy (`src/1999-06_1.003/`, the same paths: engine/common 3, Core 1, Dgfx 6,
  inc 2, Interior 8, Landscape 4, Sim 6, SimGui 3, SimObjects 2, Ted 2, Terrain 6, Terrain2 4, Ts3 1, game/code 25,
  game/inc 6). Done by a throwaway resolver (lines outside version frames kept as they are; `grdRender.cpp`'s
  `#elif STARSIEGE_VERSION >= 1004` after `#ifdef DEBUG` became `#else` in 1.004's copy and went with its branch in
  1.003's) and checked per file with bcc32's own `cpp32`: the old text with and without `-DSTARSIEGE_VERSION=1004`
  against the new copies, includes blanked, `AssertISV` defined to give `__LINE__` (and AssertFatal/Warn/Message too
  for the three files matilda2 compiles with `-DDEBUG`: `bitstream.h`, `d_defs.h`, `ts_PointArray.cpp`, 1.003 form):
  0 of 79 differ. `-DSTARSIEGE_VERSION=1004` is gone from the 1004 build and the macro from `match._branch` (its
  `#line` pins follow any -D macro compared with a number; `test_units`' case uses another macro).
- **Line numbers**: where a removal moved a line that `__LINE__` or an `AssertISV` numbers (and, in those three
  files' 1.003 copies, an AssertFatal/Warn), blank lines stand at the removal's place. The sites (version, line of
  the first blank, count): bitstream.h 1.003 33 +2; gOGLFn.cpp 1.003 129 +58, 517 +5, 626 +8, 648 +4, 796 +106,
  1514 +81; 1.004 161 +26, 518 +4, 626 +8, 648 +4, 871 +31, 1585 +10; gOGLSfc.cpp 1.003 338 +27, 744 +4; 1.004
  359 +6, 744 +4; gOGLTx.cpp 1.003 557 +117, 694 +37; 1.004 617 +57, 694 +1, 730 +1; LSMapper.cpp 1.003 83 +1, 1.004
  80 +5; ts_PointArray.cpp 1.003 14 +6; esBasePlugin.cpp 1.003 533 +14, 1.004 541 +6. (gOGL*'s are
  `OGL_ERROR_CHECK(__LINE__)`: kept whether or not the release macro reads its argument.) LSMapper.cpp's 1.003 copy
  keeps its own `#line 83`, which was inside the 1.003 branch; no `#line` was added.
- **Left as they were**: the `//@ 0xVA` and `//@1004 0xVA` markers, in both copies; `STARSIEGE_DYNAMIX`,
  `ENGINE_PRE_1000`, `ENGINE_TRIBES`. `gridToTerr.cpp`, which 1.003 did not have, is in 1.003's copy as its comment
  header alone (an empty unit, as the macro made it; 1.003's `link.order` lists it with no address): a `removed`
  entry would say it better, once the link is checked to take a module the sources lack.
- **Next rounds** (the maintainer's plan): the older versions at the end of the chain (1.002, 1.000, the demo, betas,
  alpha releases, language builds: each a directory whose parent is the next newer one, holding what differs); the
  tools' own directories out of `engine/Tools` into `src/tools/`; a separate engine tree for the Tribes-branch tools
  (ENGINE_TRIBES; today they compile the engine's 1.003 copies with that macro); an `ssm versions` command that
  lists and diffs a version against its parent. `state/` and `link.order` stay at the root until a round says
  otherwise. A later round must know: a file a version changes is copied whole, never conditioned; the view is
  scratch (delete it at will; every `ssm` run remakes it); tools that write sources write through the links, and
  a tool that would rename onto a source must write `cfg.real(path)`.

### 2026-12-16 (later): tools out of the engine

The second round of the reorganisation (README.md, "Versions"; the first is "the sources as versions" above).

- **The tools' own files are in no version.** The ten directories of `engine/Tools` (`BATool`, `InfiniteSpawn`,
  `Launch`, `MasterServer`, `Matilda`, `RemapArt`, `Vt`, `ZedBuild`, `ZedLight`, `ZedShape`) moved with `git mv` to
  `src/tools/<the same name>/`, their `code`/`inc`/`res` kept. `ssm.json`'s top-level `mounts`, `{"tools": {"dir":
  "src/tools", "was": "engine/Tools"}}`, puts that directory in every build's view as `tools/` (`versions.sync`
  links its files beside the version's; `versions.names` lists only directories with a `version.json`, so the
  mount is no version; a mount named like a version's top directory is refused). A tool's file still compiles from
  its library directory (`tools/Vt`) as `code\x.cpp`, so `__FILE__` and the asserts are what they were; its module
  is its view path, `tools/Vt/code/vt`. `cfg.sources()` and `link`'s walk leave a mount out unless the build names
  its sources (`"sources": "order"` or a list), so the game builds compile nothing of it and the eight `Tools/..`
  entries of `exclude` are gone. `--build mstrsvr` lost its `"src": "src/engine/Tools"` and its own `exclude`: it is
  `"sources": "order"` over the view like the other tools, `include` `tools/MasterServer/inc`. matilda2's
  `sources`, `include` and `msvc.names` keys say `tools/Matilda/..`; `msvc.drive.mount`, `{"Tools": "tools"}`, makes
  `D:\darkstar\Tools` the view's `tools/` (msvc.win, `_host_dir`, the drive directory), so cl is given the same
  `D:\darkstar\Tools\Matilda\..` names and include path as before. InfiniteSpawn's resource is
  `tools/InfiniteSpawn/code/spawnit.rc`.
- **Paths a user gives**: `src/tools/Vt/code/vt.cpp` (`versions.locate` maps a mount's real file to the view) or
  `tools/Vt/code/vt.cpp`; the old `src/engine/Tools/..` and `src/<version>/engine/Tools/..` are read as the new
  place with a note (`versions.moved`, from the mount's `was`). `cfg.real` takes a view path under a mount to the
  mount's file.
- **State**: every `builds/*/link.order` and `builds/*/state/*.tsv` renamed mechanically (`engine/Tools/X` ->
  `tools/X`; mstrsvr's `MasterServer/X` -> `tools/MasterServer/X`; the link order's comment column kept), then a
  real `scan` of every build wrote the same files (git saw no change after it).
- **RemapArt's engine as a version** (`src/1999-02_remapart`, parent `1999-06_1.003`): `ENGINE_PRE_1000` is gone.
  `RemapArt.exe` has no compile date (no `__DATE__` string; Borland's PE time stamps are not used); it is on the
  1.000 retail disc (the game compiled Feb 20 1999) and its engine predates 1.000's, so 1999-02 is the latest it
  can be. It belongs BEFORE 1.000 in the chain: when 1.002 and 1.000 become versions, re-parent it to 1.000 (and
  then copy into it whatever 1.000 differs in from 1.003 that RemapArt links, or rather drop what becomes equal).
  Its four files are whole copies resolved as the build compiled them (`ENGINE_PRE_1000` defined, `ENGINE_TRIBES`
  not; other conditionals kept): `engine/Core/code/PERSIST.CPP` (no `Base::getClassName`),
  `engine/Core/code/stringTable.cpp` (the destructors' heap check in a local), `engine/Core/code/volstrm.cpp`
  (`PVOL` only) and `engine/Dgfx/code/g_font.cpp` (no `GFXFont::isValidChar`). They carry no `//@` address
  markers: those name addresses in the game's originals, and no build that compiles these copies has any.
  `volstrm.cpp` has no `#line`: its text above `VolumeStream::openFile` is the studio's own, as `<tribes>` has it
  line for line (one `#define VOL_FILE_ID FOURCC('P','V','O','L')`, no `VOL_FILE_PVOLID`, the comment block's
  `NOTES` lines, no marker), and that puts the `AssertISV` on lines 119-122 as the binary has it. In the base
  (no 1.003 copy has any of the four), `defined( ENGINE_PRE_1000 ) || defined( ENGINE_TRIBES )` became `#ifdef
  ENGINE_TRIBES` (and its negation `#ifndef`), stringTable's `#elif` `defined( ENGINE_TRIBES )`, and the two
  `#ifndef ENGINE_PRE_1000` frames a comment line and a blank line in place of `#ifndef`/`#endif`: no line moved in
  any build (volstrm's `#line 115` stays for `ENGINE_TRIBES`).
- **gridToTerr**: 1.003's empty `gridToTerr.cpp` (kept in round 1 because 1.003's `link.order` named the module) is
  gone: 1.003's `version.json` has `"removed": ["engine/Terrain2/code/gridToTerr.cpp"]`, the line is out of the root
  `link.order`, and the 1.003 link without the empty object is identical (state/ had no row of it). `removed` is
  honoured by `versions.merged` (a file or a whole directory) and `test_versions` checks both.
- **One tool fault found and fixed**: matilda2 has no link order, so its objects were judged in the order of their
  paths, which decides whose copy of an inline or template instance comes first; `tools/` sorts after `engine/Ts3`
  where `engine/Tools` sorted before it, and the first scan after the move lost a MATCH (`Resource<GFXBitmap>`'s
  const `operator`, and `setDetailLevel`'s copy). A build's list of `sources` is now its judging order
  (`cfg.sources()` in the list's order, `scan.whole` and `collect(.., keep_order)`), and matilda2's list is written
  in the old path order (engine Core, Dgfx, Matilda, Ts3): the state is as before. The anonymous-namespace names in
  its state (`?%code\g_cds.cpp<number>`) change at every cold compile (cl numbers them per compile); the move's
  recompile changed three, nothing else. `test_imports` named the master server by its old path (fixed).
- **For round 3** (`src/darkstar`, `ENGINE_TRIBES` out): the zed tools and matilda2 read the engine's Tribes branch
  as `#ifdef ENGINE_TRIBES` frames in the base (PERSIST.CPP, stringTable.cpp, volstrm.cpp with its `#line 115`,
  bitstream, streamio, ts_material, ..); the remapart snapshot already has the pre-1.000 text those frames share
  with Tribes (`PVOL`, the heap check in a local) and may serve as a starting point for those files. The Interior
  units only the zed tools compile (`itrShapeEdit.cpp`, `itr3dmimport.cpp`, `itrbsp.cpp`, `itrportal.cpp`,
  `itrbasiclighting.cpp`, `itrmatrix.cpp`, `zedPersLight.cpp` and two headers) are still in the base's
  `engine/Interior`, kept out of the game builds by `exclude`. A Tribes tree can be a second mount or a version of
  its own; `msvc.drive.root` (`engine`) and `mount` say where `D:\darkstar` and its `Tools` come from.

### 2026-12-16 (later): the Tribes branch as src/darkstar

The third round of the reorganisation. The zed tools (March 2 1999) and matilda2 (Feb 23 1999) link the engine's
Tribes branch: matilda2's assert lines are `<tribes>`'s text's at 31 of 31 sampled places, and 103 of its 128
engine DIFFs differed only in such a line. So they compile a tree of their own and `ENGINE_TRIBES` is gone.

- **The design.** `src/darkstar/` is a version with `"parent": null`, a second base: `<tribes>/darkstar`'s `Core/
  {code,inc}`, `Dgfx/{code,inc,glide}`, `Interior/{code,inc}`, `Ml/{Code,Inc}`, `Ts3/{code,Inc}`,
  `console/{code,inc}` (text only, 341 sources), each library's make file and `makes/BORLAND.MAK`, `makes/MSVC.MAK`,
  under `<tribes>`'s names and spellings, so `diff -r <tribes>/darkstar src/darkstar` is what the bytes changed.
  The three zed tool files of `<tribes>`'s `Interior/code` stay in `src/tools/Zed*` (byte for byte the same) and
  are not copied. The view of a darkstar build has the libraries at its top (`Core/`, `Ts3/`, ..; no `engine/`)
  and `tools/` mounted beside them: modules are `Core/code/base`, `Ts3/code/ts_material` (Starsiege's
  `Ts3/Code` was `<tribes>`'s `code`; the zed tools have no Ts3 assert string and matilda2 names it `code\..` by
  its group's `srcdir`, so nothing moved). `zedshape`, `zedbuild`, `zedlight` and `matilda2` say `"version":
  "darkstar"` and lost `-DENGINE_TRIBES`; their includes are `Core/inc`, .. (the game's `engine/inc` dropped,
  matilda2's merged `D:\darkstar\inc` without `Terrain/Inc`, which nothing read). Their `state/` and `link.order`
  were renamed mechanically (`engine/X/` -> `X/`, `engine/Ts3/Code/` -> `Ts3/code/`) and a real scan agrees.
- **ssm.** `libs` (any path the config gives under `src/`) naming a version directory itself is that file, not a
  path in the view: the zed tools link the game's `src/1999-08_1.004/engine/{Dgfx,Ml}/lib/rb*.lib` members
  (`g_bm.asm`, `m_base.asm`, `m_dot.asm`, `m_matf.asm`) where they are (`config.vx`). `msvc.drive.root` `""` is
  the view itself (`msvc._root`). `scripts/test_versions.py` checks both.
- **What differs from `<tribes>`** (src/darkstar/README.md has each): `__cdecl` off `convertClassName` and
  `m_qsort` (the zed tools are `-pr`; zedShape lost 31 addresses with them); no `hitSolidNode` in
  `ITRCollision` (zedLight, as the 1.003 text had found); `TS::Material::write` the whole `fParams` and
  `MaterialList::version` 4 (zedLight; `<tribes>` has a later "old show tool" change); no `gPointArrayHack` in
  `ts_PointArray.cpp` (matilda2: its lines 3 lower, `drawPoly` without the hack); one blank line fewer in
  `g_surfac.h` (matilda2: 241, 266, 272, 283 for `<tribes>`'s 242, ..; WHERE the original's text had one line
  fewer above 241 is not known, a blank line of the two after `getClientRect` stands for it). Nothing forced two
  texts of one file: no dated child of `darkstar` exists. Everything else is `<tribes>`'s, including what the
  base wrote under `ENGINE_TRIBES` (PVOL volumes, the heap checks in a local, the by-name lookups, `writeString`'s
  `maxLen`, the 72-byte `TS::Material`) and the Interior units the zed tools alone compile.
- **The zed tools** are identical as before (README.md's sha256). Their compile line is 15 characters shorter, so
  bcc32's heap garbage in the `_vector_new_ldtc_` operands moved: the stamp now changes 5 bytes of zedBuild's two
  operands (was 3) and 8 of zedLight's six (was 7); `scripts/test_link.py` counts 5.
- **matilda2**: 1487 MATCH 41 REF 131 DIFF 13 LOST 1 EXTRA (186 open) before; 1644 MATCH 48 REF 0 DIFF 0 LOST
  0 EXTRA (48 open) after, +157, -0. `TS::Camera`, `SceneLighting`, `Material::getElasticity`/`getFriction`/
  `load`, `ResourceManager::purge`, `disposeRasterList` and every line-only DIFF match from `<tribes>`'s text;
  `GFXFont::isValidChar` is not in it (no EXTRA). What is open, all REF with every byte equal: 45 functions that
  call or point at what the build does not make, the Dgfx assembler modules (`p_edge`, `b_draw`, `l_draw`,
  `r_draw`, `g_clear`, `p_funcs`' and `p_txcach`'s rasterisers, `g_bitmap`'s `gfxBitmapInvert`), Ts3's
  `ts_fast.asm` (`clip_intersect`: the three `PointArray` constructors, `drawProjectedPoly`), Ml's assembler
  (`m_sqrt`, `m_mul`, `m_dot`, `len`, `lenf` inlines, `ts_light`'s `directionalIntensityVertexWorld`),
  `ts_material`'s `resolveRender` (the `matrender*` functions of `ts_matRender.cpp`, which the build's `sources`
  do not name), and g_font's 3 (`_$E16`, `_$E25`, `getCharInfo`: two statics in another
  `.bss` order). Matilda's sixteen files are all MATCH.
- **BaBuild** stays on `1999-06_1.003`: on darkstar it lost 4 addresses (`DataChunker`'s and `StringTable`'s
  destructors, `StreamIO::writeString`, `AbstractTaggedClass::create`): it links Starsiege's branch.
- **`ENGINE_TRIBES` out of the base**: every frame resolved as undefined (bitstream.cpp/h, PERSIST.CPP/H,
  streamio.cpp/h, stringTable.cpp with its matilda2-only `_MSC_VER` form, volstrm.cpp with its `#line 115`,
  ts_material.cpp/h; 1.003's bitstream.h); a removed line is a blank line where an assert or `__LINE__` follows it
  in the file, so no build that compiles them moved a line. The seven zed-only Interior units and `itr3dmimport.h`,
  `itrportal.h` left the base (they are `src/darkstar`'s), and with them the seven `exclude` entries.
- **Open**: which line `g_surfac.h` lacked in February; the Dgfx, Ts3 and Ml assembler modules for matilda2
  (MASM 6.11), and g_font's `.bss` order; `ssm link` for a Microsoft build. `src/darkstar` holds `<tribes>`'s
  whole libraries, most of whose files no build compiles (they are the branch's text, not checked).

### 2026-12-16 (later): `ssm versions`, three scan faults, the checks' time

The fourth and last round of the reorganisation: tool work only, no file under `src/` changed.

- **`ssm versions`** (`ssm/vdiff.py`; README.md, "Versions"). With no argument, the versions as a tree: parent,
  files of its own, removals, and the builds that compile it (naming it; through a child). With two, what changed
  from A to B, each side its MERGED tree as a build compiles it (any pair, not only a parent and its child; the
  mounts are in no version): a summary (per file `M`/`A`/`D` and lines added and removed, then totals), then a
  unified diff. Left out unless `--all`: blank lines and the address-marker lines (`//@ 0xVA`, `//@1004 0xVA`,
  `//@WRITTEN 0xVA ..`), both taken out of each side BEFORE the comparison, so a pad (the blank lines that keep an
  assert's line) is no change and the lines it stands for show as added or removed; a file whose differences are
  only such lines is not listed and is counted apart. A hunk's line numbers are the files' own and its counts
  those of the lines compared (a record to read, not a patch). `-w` leaves out whitespace inside a line (shown
  by default), `--stat`, `--names`, `-U N`, paths or globs. `difflib` with `autojunk=False`: deterministic; the
  whole 1.003-to-1.004 diff takes 0.6 s. Names: whole or an unambiguous part (`1.003`, `remapart`).
  1.003 -> 1.004: 79 files differ (78 changed, 1 added: `gridToTerr.cpp`, which 1.003 removes), lines +5562
  -506; with `--all` +6399 -815 (the difference is pads, other blank lines and markers); with `-w` +5520 -464.
- **`reference/versions/`**: `bin/ssm versions --write reference/versions` writes one file per dated version and
  its parent, older first (`1999-02_remapart..1999-06_1.003.diff`, `1999-06_1.003..1999-08_1.004.diff`; darkstar
  has no parent) and removes a `.diff` no pair gives. `scripts/test_versions.py` writes them to scratch and fails
  when the committed ones differ; it also checks the pads, markers, `-w`, `--all`, `--names`, the name rule and
  the tree on a scratch pair of versions. `rounds/merge.sh` rewrites them after a merge (git status shows a
  change), and AGENTS.md tells workers they are rewritten at the merge, not by them.
- **`link.own_function` and `%`**: it read any `%` in a 5.3 segment's name as a template instance, so a function
  whose PARAMETER is a template (`ITRBSPBuild::buildTree( .., Vector<unsigned long> *, .. )`) got module `-`,
  and `ssm image` started itrbsp.cpp after it: 9564 `.text` bytes "elsewhere" in zedBuild with the file
  identical. Borland puts a template's arguments between `%` signs in the QUALIFIER, before `$q`; `link.qualifier`
  gives that part and `own_function` reads `%`, `$x`, `$vsn` there alone. zedBuild's image: 0 items not at their
  place, 0 bytes differ. `scripts/test_link.py`: `test_own_function_synthetic`, and the zedBuild image of the
  test's own link.
- **The zed scans' `.text` lines** (99.18%, 98.86%, 98.95% with 0 open): the runtime's small members ilink32 pulls
  (`del.cpp`, `delarray.cpp`, `new.cpp`, `newarray.cpp`, `xxa.cpp`, `xxv.cpp`, `cvtfak.c`, `cvtfakw.c`,
  `pureerr.cpp`; in zedBuild and zedLight also `vdelldtc.cpp`, `vnewldtc.cpp`) had no line in the three link
  orders, so no scan judged them and their bytes were unclaimed gaps. They are hand lines now, at the map's
  places, as in the volume tools. zedShape 848 MATCH (+18), zedBuild 997 (+21), zedLight 1158 (+21), 0 open,
  each `.text: N of N bytes are ours (100.00%)`; library members pulled that `link.order` does not name went from
  24 to 15. `scripts/test_link.py` checks zedBuild's `.text` line.
- **matilda2's `.text` line**: `match.claimed` counted `nop` runs only, and each DLL's thunks as one span with
  the fill after it, which in an incremental link covers code between thunk groups (5440 bytes for 341 thunks
  in 9 groups). For a Microsoft image (`pe.Image.microsoft`) a run of `int3` of any length between two claimed
  bytes is padding, and each thunk's 6 bytes are claimed alone: `.text: 269277 of 477936 bytes are ours
  (56.34%): functions 194103, padding 73128, import thunks 2046, section fill 0` (was 41.49%; 33.80% before the
  darkstar rounds). `scripts/test_coff.py`'s `test_claimed`: every claimed byte is a MATCH function's, an `int3`
  or a thunk's; and synthetic cases.
- **The tests' time.** `scripts/test_link.py` 713 s -> 177 s, `scripts/test_units.py` 466 s -> 233 s. Where the
  time went: test_link parsed objects 70,971 times (`omf.load`, 1094 s of 1409 s under cProfile: `image`'s
  `_layout` for every object's translator, `lib_members` 912 times, `function_segments`, `member_index`,
  `stamp.all_pairs`, `relocs`); test_units spent 190 s in two `ssm map` calls, which judged each pending file
  alone with a process pool started per file. Now: `omf.load` keeps a pickled copy per file keyed by its stat
  (path, device, inode, size, mtime, ctime; LRU, `SSM_OMF_MEMO_MB`, 1024 by default) and hands out a fresh copy
  each time; `omf.translator` reads the header record alone; `link.lib_members` and `link.function_segments`
  are memoised by the files' stat; `units.current_rows` judges the pending files in a forked pool (the same rows,
  checked on 509 files); a scan of one or two files loads them in-process; the test runs `image` and `image
  --functions` (and the zedBuild scan beside the zed image) at once. Nothing a test checks was dropped; a
  deliberate break of `image --functions`' TSV and of the data account, of `map`'s judging, and of a committed
  diff each still fails. Left: test_units' 45 `move` and 33 `outline` calls (about 2.6 s and 1.6 s each).
- **"image: not measured (1 object changed since the last link (engine/Landscape/code/LS_Fill.cpp))"** after a
  full run: test_link's object-cache check touches `LS_Fill.cpp` and recompiles it, and bcc32 writes each source's
  and header's time into the object (the dependency records, COMENT 0xE9), so the object's SHA-1 no longer was
  the one `link.json` holds. The test now puts the source's times back and checks the object is byte for byte
  the one linked before it.

### 2026-12-16 (later): Zed

`Zed.exe` (`reference/tools/Zed.exe`, 1,933,364 bytes, sha256 `21f3f277...476e`) is the studio's interior editor,
MFC, Visual C++ 6.0 as matilda2, a debug build, incrementally linked (1,966 `jmp` thunks from 0x00401005). It is
`--build zed`, judged and not linked, from `src/tools/Zed` (`<tribes>`'s `darkstar/Tools/zed`) and the engine of
`src/darkstar`:

    functions: 4718 MATCH  56 REF  0 DIFF  0 LOST  0 EXTRA  (56 open)
    .text: 931566 of 1520768 bytes are ours (61.26%): functions 712032, padding 214770, import thunks 4764, section fill 0

What the binary says, and where it was read:
- **What it links.** The image's order: Zed's objects case-insensitively by name (`3DMWorld` .. `VDescDlg`,
  0x00405d20 to 0x004917e9), then the libraries' members, Core, Dgfx, `m_euler`, Ts3, Interior's lighting (the
  `zeditr` set: `itrbasiclighting`, `itrShapeEdit`, `zedPersLight`), the C runtime's static members, then
  `bitstream`, `RVecAlloc`, `itrcollision`, `tplane`, `itrlighting`, `itrbit`, `itrshape`, `polyBSPClip`, `crc16`;
  the funclets from about 0x004f4000. The build's `sources` are those files in that order. Imports: MFC42D 658,
  MSVCRTD 79, KERNEL32 35, USER32 22, GDI32 18, COMCTL32 5, ADVAPI32 3. The engine's names are the studio's
  (`code\persist.cpp`, `code\rvecAlloc.cpp`, `code\itrshapeedit.cpp`: `msvc.names`).
- **The flags.** `Thred.mak`'s debug set (`/Zp4 /MDd /W3 /GX /Od`, `_DEBUG WIN32 _WINDOWS GRIDTOOL DEBUG WIN MSVC
  _AFXDLL COREAPI=__cdecl _MBCS`), with matilda2's `/GB /GR /ZI` (the frame's 0x40 and the saved ebx, esi, edi
  are `/ZI`'s), for the engine's files as well; `/Zi /Gy` in place of `/ZI` matched far fewer.
- **The precompiled header.** Zed's `THIS_FILE` strings are `D:\darkstar\Tools\zed\ChildFrm.cpp`, in the
  case cl was given, where ours were `d:\darkstar\tools\zed\childfrm.cpp`. Under `/ZI`, cl writes `__FILE__`
  in lower case unless the file is compiled with a precompiled header (tried both ways: the bytes otherwise
  equal). So `msvc.pch`: `StdAfx.cpp` compiled `/Yc`, each file of `tools/Zed` that includes `stdafx.h` `/Yu`, the
  header built once per recipe under a lock in the build's scratch (`msvc.pch_dir`), its `vc60.pdb`/`.idb`
  copied beside each use; +185 MATCH.
- **A file's own flags.** `Matcanvs.cpp` and `MaterialProperties.cpp` were compiled without `DEBUG`: their copies
  of `RenderContext::setSurface` and other engine inlines have no `AssertFatal` (`setSurface`: 29 bytes at
  0x004462f0). A header made with `/DDEBUG` defines `DEBUG` in every file that uses it, whatever that file's own
  command line (`/UDEBUG` does not undo it), so the header is made per set of flags (`msvc.file_flags`; +28).
- **Zed's files** differ from `<tribes>`'s in seven, listed with their evidence in `reference/tools/README.md`,
  "Zed" (a `ResetSelectedBrushes` the binary has at 0x004686b0, `m_geometryScale` 0.03125, `VERSION_LOW` 97, the
  property sheet destroyed before a tree is rebuilt, ..). One engine file changed: `itrcollision.cpp` three
  blank lines fewer (`src/darkstar/README.md`); zedLight is identical after it (scan, link, image).

Two placements the resolver lacked for Microsoft objects (`ssm/match.py`; `scripts/test_coff.py`, `test_fill`):
- `Resolver._comdat_fill`: an incremental link keeps every COMDAT (`/OPT:NOREF`), called or not, in the first
  defining object's section order. A run of unplaced sections is laid out from a placed neighbour's end (or
  back from its start), each after the `int3` padding to its alignment, while its bytes are there; the whole
  run when it meets the placed section at its other end, else only the object's own functions (an instance an
  earlier object defined is laid out there, so what follows shifts, and a same-bytes instance may sit where
  this one was expected). Zed's `Map<String,DWORD>` members nothing calls and `GlobalEnvironment.cpp`'s four
  static initialisers (+17).
- `Resolver._split_sections`: a function's `.text$x` funclets are one block. `CBrushGroupDialog`'s constructor's
  first three funclets had been put on its destructor's, the same bytes, by the funclet row's neighbour guess
  before the handler (placed by the constructor's `push offset __ehhandler$..`) was; now the base the
  handler's reference says wins (+14 addresses, four such constructors, and the one COPY gone). COFF only:
  a Borland `_TEXT` is many functions.
- `MFCS42D.LIB` before `MFC42D.LIB` in both Microsoft builds (WinMain and the static MFC members, as link.exe
  searches them for `_AFXDLL`): zed +4, matilda2 +4, 1648 MATCH.

Still open, by cause:
- 51 REF: calls or pointers into the Dgfx, Ts3 and Ml assembler modules the build does not assemble (the Dgfx
  rasteriser's `gfxPDC`, `p_edge`'s and `p_funcs`' tables, `gfx_cache_texture`, `gfxBitmapInvert`,
  `_gfxClearScreen`, `GFXasmLine2D`; Ts3's `clip_intersect`; Ml's `m_RMat3F_set`, `m_Point3F_len`,
  `m_asm_dot3`, `m_RealF_to_Int32`, through the inlines that call them), as in matilda2. The unclaimed `.text`
  outside the thunks and the zero fill is those modules' code (0x004a7fa0, 0x004a8510, 0x004ad860, 0x004afab0,
  0x004b09a0, 0x004b72d0, 0x004c0010: TASM's `add esp,-N`, self-modifying code through `markFunctionWritable`).
- 5 REF in `itrbasiclighting.cpp` (`buildPointList`, `emitLightFromSurface`, `lightSurface`, both `light`s): its
  `.bss` is in another order. `lightSurface`'s function-static `StateLightMap map` has its guard byte 8 bytes
  after `line` in the binary, before `sg_random`; ours puts it at the end. Not a source form found; perhaps
  another revision of the file.

### 2026-12-16 (later): the studio's debug builds (texTable, mpMerger, VMerge, picaNew)

Four Borland C++ 5.3 debug builds from `reference/tools/` (`reference/tools/README.md` has each one's evidence):

    bin/ssm --build textable scan --check   # functions: 562 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build textable image          # file: identical (125952 bytes, sha256 daf7fa97...52bb7)
    bin/ssm --build mpmerger scan --check   # functions: 1091 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build mpmerger image          # file: identical (281600 bytes, sha256 64fe842e...c065)
    bin/ssm --build vmerge scan --check     # functions: 251 MATCH  3 REF  39 DIFF  10 LOST  0 EXTRA  (52 open)
    bin/ssm --build picanew scan --check    # functions: 503 MATCH  4 REF  21 DIFF  7 LOST  0 EXTRA  (32 open)

**The studio's include path (`studio`).** A debug build compiles every assert in, and each names its file by
`__FILE__`: a header as the make file's `-I` found it. BUILTINS.MAK's `INCdir = inc;$(PhoenixInc)` gives
`inc\tVector.h` from a library's own `inc` and `D:\Phoenix\Inc\tvector.h` (texTable), `e:\fear\darkstar\inc\..`
(mpMerger) or `e:\darkstar\inc\..` (VMerge, picaNew) from the directory every library copied its headers to.
A build's `studio` key (`bcc.studio`) says so: `drive` as `msvc.drive` (a scratch directory of links, its `inc`
the listed directories' headers merged, the first of a name winning; `as` may have several components,
`fear\darkstar`), mapped as that letter in the private prefixes; `include`, the `-I` path as given, a relative
directory taken where bcc32 runs (in a variant's copy, linked to the library's own); `srcdir`, the spelling of the
source directory in `__FILE__` (`code\ts_material.cpp` from Starsiege's `Ts3/Code`). The object cache's records
of such a build's headers stay in the view or the drive's directory, so a version that takes a header over later
is a change (they were resolved to the version file at first: picaNew's own `g_bitmap.h` did not recompile its
includers). `scripts/test_versions.py`'s `test_studio`.

**texTable** (May 1999): `BORLAND.MAK`'s debug set then `optCPPFLAGS` (`.. -v -vi- -pc -DDEBUG -x -Od -k -O2
-vi`), static runtime, `c0x32.obj`; `<tribes>`'s `TexTable.cpp` unchanged. Its engine is Starsiege's branch
(the headers are `D:\Phoenix\Inc`'s, `grd.h` is Starsiege Terrain's, the Starsiege forms of `stringTable`'s
destructors, `writeString` and `PERSIST.CPP`'s lookups match) at a revision before 1.003: the version
`1999-05_textable` (parent `1999-06_1.003`), twelve whole files, each change an assert's line or a literal its
`_DATA` holds (no `GFXFont::isValidChar`; `Base::getClassName` and resManager's four heap checks present).

**mpMerger** (February 1999): the debug set WITHOUT `optCPPFLAGS` (`-Od`, `-vi-`: inlines out of line), plus the
make file's `-Jg -x`; the engine is `src/darkstar` as it is. `main.cpp` has one blank line fewer above `main`
(its asserts' lines). `vector.asm` is assembled by BC5's TASM with `/iinc`. `Core/code/lzhuff.cpp` is a hand line
after `filwstrm.cpp`: none of its own code is linked, but its definitions of `StreamIO::write(UInt8)` and
`read(UInt8*)` are the first in link order, and the original has them there (ilink32 pulls the member from
dbCore.lib; the 48 bytes moved `.text` by 2080 bytes until then).

**VMerge** (May 1998; the runtime DLL, `CW32MTI.LIB`): judged against `src/darkstar` (246 MATCH, against 232 for
`1999-02_remapart`); `vmerge.cpp` unchanged. Open by cause: the engine is an older revision than any in the tree:
`GFXBitmap` 20 bytes smaller at its head (`free` reads `pBitsBase` at +0x18, ours +0x2c), `VolumeRWStream` 4 bytes
smaller (`main`'s frame), `Phoenix_Assert::process`'s buffer 0x100 (ours 0x400), `tVector.h`'s and the Core
files' assert lines (`VolumeStream::createMap` +7, `Persistent::Base::load` +35, g_font's +11, ..); `usage`'s
REF is `vmerge.cpp`'s `_DATA`, which holds `.dat` and `.sdt` before `"1.0"` (a header of that date). A version
of its own (`1998-05_vmerge`) with those files is the work, each assert's pushed line read from its open row's
diff.

**picaNew** (November 1998; the runtime DLL): its zlib and libpng are C, which `ssm` did not compile. A build's
`cflags` (config.cflags, `bcc.flags_for`, the recipe) now compiles the `.c` files its link order names, as C;
nothing else changes for a build without them (`scripts/test_link.py`'s `test_c_sources`). The flags the bytes
ask for: `CCFLAGS` with the debug set, but no `-5` (with it bcc32 loads a byte to a register before a compare,
`mov dl,[eax+0xff]; cmp dl,0x10`, where the original compares memory; `-3`, `-4`, `-6` and none give the same)
and no `-DDEBUG` (zlib's `Tracev` prints). Only the members the original pulls are linked (no `pngwrite`,
`deflate`, `gzio`, ..). The engine is `src/darkstar` but for `GFXBitmap`, which has no `CacheInfo` yet (`new`
asks 0x50 bytes, the getters read `bitDepth` at +0xc): the version `1998-11_picanew` (parent `darkstar`),
`g_bitmap.h` and `g_bitmap.cpp`. Open by cause: g_bitmap's and g_pal's `read`/`write` and `Phoenix_Assert::process`
(the same older engine as VMerge's, assert lines and code), and in libpng `png_handle_sRGB` (an 8-byte frame
where ours has 4, so every later function of `pngrutil.c` is placed off and calls `png_crc_read` 7 bytes away),
`png_set_dither`, `png_init_read_transformations` and `png_do_bgr`: another libpng revision. The link writes
174,080 bytes against 152,576.

Tool faults found and fixed on the way:
- `link.qualifier` read a `const` member's `$xq` (`@Persistent@Base@store$xqr8StreamIOi`) as a type
  descriptor, so state/ gave `Base::store` no module (REF in the debug builds); the release 5.3 builds' state
  rows gained their module (`scripts/test_link.py`, `test_own_function_synthetic`).
- `ssm image` reported 776 bytes of texTable's `.text` "elsewhere" with the file identical: filwstrm.cpp's code
  opens with the type descriptor `@$xt$p11FileWStream`, which no row of state/ places
  (`image._lead_segments`); mpMerger's debug `_STCON0_` and `_STDES0_` share one `_TEXT` back to back, and
  `place.classify` rounded each to 4 (14 items "size"; an item's room is now what follows it in our layout);
  vector.asm's `_DATA` lay between colorMatcher's and base.cpp's and took no part in placing them
  (`imgdata.collect` takes the assembled sources). `test_debug_build`.
- A build of another compiler (`bcb3`) looked for TASM beside its own tree; it keeps BC5's (the config's `tasm`,
  else `TASM` beside `bc`); `link._asm_include` gives TASM a studio build's relative include directories first (`/iinc`, as
  `BORLAND.MAK`'s `tasmINC`).

### 2026-12-16 (later): the 1998 engine (picaNew, RemapSkins, VMerge)

Three programs of 1998, taken in the order where each finding helps the next, each a version of the tree holding
only the whole files that differ from its parent's (`reference/tools/README.md`, "The debug builds" and
"RemapSkins and the 1998 engine", has each file's evidence; `reference/versions/` the diffs):

    bin/ssm --build picanew scan --check       # functions: 556 MATCH  0 REF  2 DIFF  0 LOST  0 EXTRA  (2 open)
    bin/ssm --build remapskins scan --check    # functions: 491 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build remapskins link
    bin/ssm --build remapskins image           # file: identical (82432 bytes, sha256 faa8230787495db9cc906606959ed8bd59feecb5b82968d06be9a200c253a02b)
    bin/ssm --build vmerge scan --check        # functions: 420 MATCH  4 REF  4 DIFF  7 LOST  0 EXTRA  (15 open)

The chain is `darkstar` <- `1998-11_picanew` <- `1998-07_remapskins` <- `1998-05_vmerge`, by the bytes: VMerge and
RemapSkins share `avar`'s 256-byte buffer (picaNew's is 1024, `.bss` 0x300 bytes apart) and `GFXBitmap` without
`pBitsBase`; with the remapart branch as RemapSkins' parent more of its files differed. Not every file follows
the line: RemapSkins' `StreamIO` has the string functions that neither debug build has (a 5.3 unit keeps every
literal in its `_DATA`, and theirs carry none of their asserts' strings), so VMerge holds picaNew's `streamio` as
its own: RemapSkins is the game team's tree of that summer, the debug builds the tools' tree.

**picaNew**: the engine closed (nine files, `GFXBitmap` without its cache info, `PERSIST.CPP` without
`getClassName`, `FileWStream` without `assertIfInvalid`, `streamio` without the string functions, `g_pal`'s
`write` through `CreateFile`), libpng compiled as the make file did (`CCFLAGS` with `-Hu`, no `-v`), and
`luvConv.cpp` out of the link order (nothing of it is in the image; a 45th object put cw3240mt's import
descriptor first). Open: `png_handle_hIST` and `png_do_bgr`, the same instructions at other frame offsets: bcc32
5.3 lays a C function's frame out by the state the studio's `-Hu` precompiled header leaves.

**RemapSkins** (5.02, release): nine functions written from the binary, all MATCH; the engine (`stringTable`'s old `DataChunker`, non-virtual string functions in
`streamio`, inline `Vector` members, `avar`'s buffer, `g_bitmap` and `g_pal`) as the bytes say. The last 204 bytes
of `.text` were the runtime's references to `.bss`, 0x300 bytes off: `avar`'s buffer. The build mounts the game's
`res` (`starsiege.rc`) as `res/`, a build's own `mounts`.

**VMerge** (5.3 debug, May 1998): 251 MATCH to 420. Its 1998 Core streams, `volstrm` (`FindMatch` with no case
flag: `_main`'s call and `isMatch` matched with it), `g_bitmap`, `g_barray`, `g_pal`, `g_font`, `PERSIST` and
`tVector.h` (`reference/tools/README.md` lists each). Open, by cause: its 1998 `resManager.cpp` and
`tagDictionary.cpp` (7 LOST and about 9.5 KB of unclaimed `.text`; `gfxRes.cpp`'s functions use their
`ResourceType`), whose data shows whole files of which the link keeps a few functions; 3 REF from `coreRes.h`'s
`.dat`/`.sdt` literals, which that `resManager.h` brought into every including unit (`vmerge.cpp`'s `usage`
MATCHes with `#include <coreRes.h>`); `palMap`'s `_STCON0_` (the data's string order); and `g_font`'s
`getCharInfo` (exception-state resets) and `GFXObsoleteFont::read` (its assert ten lines lower in the 1998 text),
each with its `rbgfxio.lib` copy. Reaching identical needs the two 1998 files written from their strings and
their linked functions.

Tool faults found and fixed on the way:
- `ssm try` stopped with a UnicodeDecodeError on a source that is not UTF-8 (g_font.cpp's `\xb1`): sources are read
  and variants written byte for byte (`trial.read_source`; `scripts/test_sweep.py codepage`).
- `ssm diff FILE NAME --at 0xVA` compared the first overload of NAME at that address; it takes the one placed there
  (`cli._prefer_at`; `test_sweep.py diffat`).
- `--shapes constlocal` declared an integer local `Int32` in C files (zlib, libpng), which do not compile it; it is
  `int` where the file never names `Int32` (`scripts/test_shapes.py`).
- `ssm outline` called every function of a 5.3 build "no code of its own": `own_units` left out a 5.3 unit's own
  virtual segments, and a debug build's objects have no line records; both placed now, the latter by name
  (`units._attach_by_name`; `scripts/test_units.py`, `test_attach_by_name`).
- `bcc.pch` gives a C file no precompiled header of its own for a variant (`scripts/test_link.py`).
Noted, not looked into: whether the object cache should be keyed by the `-Hu` precompiled header picaNew's C
files are compiled with (its frames depend on that header's state).

### 2026-12-16 (later): 1.002

Dynamix's own 1.002 (Apr 10 1999, `reference/exe/Starsiege_1002_dynamix.exe`) as the version `src/1999-04_1.002`
over 1.003: 65 whole files and ten `removed` paths (`rounds/build-1002.md` has the rules and what the bytes showed;
`reference/versions/1999-04_1.002..1999-06_1.003.diff` the text):

    bin/ssm --build 1002 scan --check      # functions: 16196 MATCH  0 REF  2 DIFF  0 LOST  0 EXTRA  (2 open)
    bin/ssm --build 1002 link              # ilink32 exit 0, 0 unresolved, 0 duplicates, the staged order held
    bin/ssm --build 1002 image             # 354 of 714 modules at their address: .text 4 bytes short from 0x005cc298

What 1.002 is, by the bytes: the game without the mission editor (its four game files, `move.cpp`, the editor's
console commands); `Control` with two virtual scroll steps that the older pixel `ScrollCtrl` calls and the lists
override; Ted, the Landscape mapper, terrain, sky and input before their console scripting; protocol 2 with ten
blacklisted vehicles; spawning without the stat and permission vetting; `allowVehicle` skipping what a player
cannot pilot; older friendly fire, mounts, HUD weapon display and labels; `simInput.cpp`'s key table spelled out;
`stdlib.asm` with no `__ftol` of its own.

Findings that hold beyond 1.002:

- `home()` (0x422fc4) aligns a class home under 4 bytes by the type record's byte +1 (`alloc.py`'s `Z ... al=`),
  which under `-v` is compiler state: a `BitSet16` temporary sits below a gap of 0x30 (1.002) or 0x70 (1.003)
  bytes that nothing reads, moved by any declaration or function earlier in the unit, and other again in a `-S`
  compile. That is why 1.003's `bitstream.h` carries two stand-in members; 1.002's carries one. (Lesson in the
  inbox.)
- TASM32 5.2 crashes under wine on a module whose first segment is a `segment virtual` with no `.code`/`.data`
  before it; `ssm link` said only "did not assemble" and linked the stale object. `link.asm_log` now names the crash
  or the assembler's `Error`/`Fatal` lines (`scripts/test_link.py`, `test_asm_log`).
- A vtable slot whose relocation is chained with the unit's own segment is an override defined in that unit:
  `GuiTextList::scroll_Line_V` (1.003's `getRowHeight`).

Open then, by cause: `ScrollCtrl::read`, a dead store the original keeps (the flag in a stack home);
`HudMtrWeapDisplay::onPreRender`, a `lea`'s operand order tied to a reload of `m_extraCount`. Both match since
the next section.

### 2026-12-16 (later): 1.002's last two

    bin/ssm --build 1002 scan --check      # functions: 16198 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build 1002 link              # 556 objects; ilink32 exit 0; stamp: 296 fields, 40070 bytes; 0 unresolved; staged order: held
    bin/ssm --build 1002 image             # file: identical (3453952 bytes, sha256 00177f0dc361ceb83b1cd5300bf6cf9bdf8de8b6890ff6d9a905e0a1a7f352bc)

- **`ScrollCtrl::read`** (0x005cc298). 1.002's class has no member for the format's fifth flag (1.003's
  `useConstantHeightThumb`; nothing reads it, 1.000's code is the same), so `read` takes it into a local. A `bool`
  local is folded into the inlined `StreamIO::read(bool *)`: its assignment is a dead definition of a register
  candidate (a phantom entry, reference/BCC32-ALLOCATOR.md) and the store goes. The original has the store, to a
  one-byte home declared right before the read (the frame's order), and no status compare after it (so the
  result is not used). What gives that: a scratch byte of another type passed through the cast, `BYTE temp;
  sio.read((bool *)&temp);`: the inline then stores through memory. `BYTE` is this programmer's flag type
  (`Control::read`'s `BYTE temp2;`, the shell's `mbOpaque`, `mbBoarder`). `UInt8` matches as well; `char` and
  `signed char` fold as `bool` does. The choice among the forms that match is by style, not by bytes: an array of
  one, a one-member struct, `volatile` and `(void) &x;` match too and were not kept.
- **`HudMtrWeapDisplay::onPreRender`** (0x00520804). Every tree the same, and still `imul esi,[eax+0x2e8]`
  against our `imul esi,edx`: the optimizer's list of 32 expressions (0x49f6d0, 0x49f6d4; "The expression list" in
  reference/BCC32-ALLOCATOR.md) decides. With 1.003's `( rowGap + rowHeight ) * ( size + 1 ) + rowGap` the sum
  takes the list's last slot, is found again inside the `if`, and `m_extraCount` becomes a common subexpression of
  the test and the product. One value more before it and the sum gets no slot: a binary node whose left operand
  has none does not look up its right, and the member is read again. The values are `onRender`'s: its block of
  eight layout declarations, of which `onPreRender` reads six; `baseline` and `headerGap`, unread, emit nothing
  and take the slots. Either alone matches 1.002; both leave 1.003 and 1.004 MATCH (their `slack` fills the
  list anyway), so the 1.002 copy differs from 1.003's in what 1.003 added, not in this. Found with
  `reference/alloc/probes-2026-12-09/cse.py` (the list's slots per expression, allocator run 15).
- **`ssm image`** said `2 items not at their place: size` and 8 `.text` bytes as linked of a file that compared
  identical: `place.analyse` took a module with no address back from its first instance by its aligned size, and
  a row that starts at the unaligned end of the module before it (no `_TEXT` of its own: `ts_template.cpp` at
  0x0062683a, `stdlib.asm` at 0x00673787) holds that module's padding first. `place.instance_start`;
  `scripts/test_link.py`, `test_instance_start_synthetic`. The "6 bytes of `.text`" measured with a stand-in
  before were this, not `onPreRender`.
- **Two kinds for `ssm try --shapes`**: `byteflag` (`bool x; s.read( &x );`, x never read, against `BYTE x;
  s.read( (bool *) &x );`, and back) and `siblingdecl` (a run of declarations reading one object's members beside
  another function's longer run for the same object: each missing one added unread, in that order);
  `scripts/test_shapes.py`. `byteflag` alone takes `read` from its old text to MATCH. `siblingdecl` does so for
  `onPreRender` only from the text with 1.003's sum: from the old one the `commute` step it needs lowers the
  score alone and the declaration alone changes no byte, so `--climb` takes neither as a step (a pair no single
  rise leads to; `--depth 2` pairs only the best singles). No open function of another build has a site of
  either kind (picaNew's two and VMerge's two: 0 variants), and the three game builds have nothing open, so
  there is no batch search to rerun.

### 2026-12-16 (later): VMerge's 1998 resManager and tagDictionary; picaNew's two frames

    bin/ssm --build vmerge scan --check        # functions: 528 MATCH  0 REF  2 DIFF  0 LOST  0 EXTRA  (2 open)
    bin/ssm --build picanew scan --check       # functions: 556 MATCH  0 REF  2 DIFF  0 LOST  0 EXTRA  (2 open)

**VMerge**: 420 MATCH to 528. `src/1998-05_vmerge` gains `Core/inc/resManager.h`, `Core/code/resManager.cpp`,
`Core/inc/tagDictionary.h`, `Core/code/tagDictionary.cpp` (Core in 1998: `code\tagDictionary.cpp`; `version.json`
removes `console`'s two files) and `Dgfx/code/gfxRes.cpp`, written from the binary. The link keeps a few functions of
each; those MATCH, the rest are written in the form the unit's `_DATA` gives (each assert's text in order, two empty
strings, the header defaults) and are not checked (`reference/tools/README.md`, "The debug builds", lists both kinds
and the blank-line pads). What found the rest:
- `resManager.h` includes `streamio.h` and `coreRes.h` (no include guard, so `resManager.cpp` does not include it
  again): every unit including it has `.dat` and `.sdt` in its `_DATA`, which put `usage`, `m_qsort` and `g_font`'s
  `_STCON0_` right with `vmerge.cpp` untouched;
- the resource types live in a static `ResourceTypeVector *` (a class over `VectorPtr<ResourceType*>`, named by the
  type descriptors; two `inc` in `add`'s `new` are its two generated constructors), kept sorted by a lower bound;
- 5.3 makes a unit's inline template instances before `_STCON0_` and the others after it; the original has
  `resize`'s and `reserve`'s strings before `persist.h`'s, so the 1998 `tVector.h` has both `inline` (`palMap`'s
  `_STCON0_` REF went with it), and instances are made breadth first in order of reference (the three
  `Vector::reserve` strings after `findIDs`' `push_back` are a discarded function's, `TagDictionary::reserve`);
- `gfxRes.cpp`: `GFXBitmap::load( stream, 0 )`; `g_font.cpp`: 13 blank lines above `GFXObsoleteFont` (its assert on
  988).
Open: `GFXFont::getCharInfo` (and its `rbgfxio.lib` copy): three exception-context resets more than the original,
which go with `delete bitmap.pPalette` (its `// OPEN:` line). Linked (`ssm --build vmerge link`: 0 unresolved, 9
runtime members link.order does not name), it is 105,984 bytes against 105,472: `.text` +16 (vmerge.cpp -180,
base/registry +684, PERSIST -732, resManager +316 at their modules), `_DATA` sizes (registry +4889, base -4073,
resManager -564, ..), `_BSS` PERSIST +3072, 77 functions out of place (vorder, elsewhere, missing). The next step is
`ssm --build vmerge image --functions` and `image FILE --why` per module, largest first.

**picaNew**'s two (`png_handle_hIST`, `png_do_bgr`) are frames, not text. Read in bcc32 5.3 under the debugger
(`home()` at 0x423697): a home's alignment mask is its type record's byte + 1 for a type under 4 bytes, and for a
`png_byte[N]` array type that byte is never written (the record is allocated at 0x409872, which writes byte 0 only):
it is what the heap held, byte 1 of a free-list link the runtime's free wrote (0x47e116). Ours get 0x10 and
0x12/0x13; the original's frames ask for at most 3 (do_bgr) and 0x26/0x27 (hIST). Tried, none giving both: the
make's one bcc32 run over lpng in BORLAND.MAK's order with a response file (as an `after` chain: no function
changed), `-H= -Hu` against `-Hu` (no file read; a generated `.csm` fixes do_bgr and breaks four others), the
include path's length (k = 0..60: hIST at some, do_bgr never), the environment's size, a `BCC32.CFG` for each
likely install path, BC5's headers, `-DDEBUG`. So no make-plausible input found reproduces them; nothing is cached
by it (`-Hu` reads no file), and the image is not identical (its `.text` +4 at pngtrans and palMap's
exception tables, 56 bytes, follow).

### 2026-12-16 (later): VMerge and picaNew linked

    bin/ssm --build vmerge scan --check        # functions: 533 MATCH  0 REF  2 DIFF  0 LOST  0 EXTRA  (2 open)
    bin/ssm --build vmerge image               # file: ours 104960 bytes, original 105472
    bin/ssm --build picanew scan --check       # functions: 561 MATCH  0 REF  2 DIFF  0 LOST  0 EXTRA  (2 open)
    bin/ssm --build picanew image              # file: ours 152576 bytes, original 152576; .text 2978, .data 21, .reloc 124 differ

**picaNew**: the runtime members the search cannot place are hand lines (`vdelldtc.cpp`, `vnewldtc.cpp`, `xxa.cpp`,
`pureerr.cpp`, `setargv2.c`; `fmode.c`, `xinitcvt.c`, `xsetenvp.c` with no code); the link pulls nothing
`link.order` does not name. Every differing byte is the two open functions': 3 in `png_handle_hIST`, `png_do_bgr`
4 bytes longer, and the 4-byte shift after it (786 calls, 21 `.data` pointers, the same 2,233 relocation sites each
4 later, 3 bytes pushed past `.text`'s end). Checked with a byte compare that takes the shift back.

**VMerge**, each change what the image showed (`reference/tools/README.md`, "The debug builds"):
- `tVector.h`: `Vector`'s constructor and destructor `inline`, as RemapSkins has them (`vmerge.cpp`'s type
  descriptors name `~Vector<char*>`, `<int>`, `<VolumeItem>`, which the original lays out there): 25 instances out
  of place to 3;
- `PERSIST.CPP`, `PERSIST.H`: no `DataFieldManager` (`_BSS` +3072);
- `registry.cpp` out of `link.order` (nothing of it is linked; the same image without it);
- `filstrm.cpp`, `filwstrm.cpp`, `g_pal.cpp` without `resManager.h` (`.dat`/`.sdt` in their data);
- `ResourceTypeVector::lowerBound` a member defined before `typeof` (the original's first code of the module);
  `tagDictionary.cpp`'s ascii test and `readLine` not `static` (virtual segments in the original);
- `FindMatch::isMatch` on `char *`: the binary calls `strchr(char *, int)`; ours called the const overload and was
  MATCH by a resolver fault (below);
- hand lines for the runtime members (`vdelldtc.cpp`, `vnewldtc.cpp`, `__strchr.ASM`, `xxa.cpp`, `pureerr.cpp`,
  `setargv2.c`; three with no code).
Left: `getCharInfo` (+16, its `// OPEN:` line); `StreamIO::write(UInt8)`/`read(UInt8*)` (48 bytes), which the
original has right after `base.cpp`'s code, so first defined there by a module with nothing else linked, none of the
tree's 1998 Core files; `resManager.cpp`'s `_DATA` 564 bytes short: the original has the strings of a second
`Vector` class's instances and `Vector<void*>`'s `push_front` and `last` from functions the link discards (the order
in `reference/tools/README.md`); the uses that give it are not known. The 6 bytes after `.data`'s `_INIT_`/`_EXIT_`
records are ilink32's buffer, code from `.text` at the same place: they should follow once `.text` does.

ssm:
- `link.function_segments` maps the runtime members' virtual code segments (named by `link.order`'s
  `LIB:MEMBER` lines) to their member when the build's units are 5.3's: the runtime's objects have no translator
  record, so `vdelldtc.cpp`'s `_vector_delete_ldtc_` was nobody's; `image._layout` rounds the runtime's map rows to
  4 in such a build, as a 5.3 unit's (`scripts/test_link.py`, `test_debug_dll_build`);
- `imgdata.exact_end` counts our bytes after a module's last virtual table (5.3's exception tables follow them):
  modules after one ended short were placed 8 to 20 bytes early (`test_exact_end_synthetic`);
- `Resolver._twin_at`, `_place_twin`: two units of one segment with the same bytes and fixups (twins) never share an
  address. When a unit's guess is an address its twin already holds, the segment's offsets decide which of the two
  is there (the other moved by their distance, where its bytes are), and a caller's vote does not move a public name
  onto its twin's address. cw32mti.lib's `__strchr.ASM` is `jmp ___org_strchr` twice; a call of the const overload
  had put it on the non-const one's address, both MATCHed there and so did the caller (`scripts/test_imports.py`,
  `test_twins`, the objects in both orders: the const call REF now, MATCH before). The rule's first form (a twin
  placed is refused where the segment's base puts another twin off its bytes) turned 13 rows of the game builds
  MATCH -> COPY with no address lost (rbts.lib's `ts_matRender.cpp`, `glidesfc.cpp`'s and `g_font.cpp`'s one-`ret`
  functions: a prebuilt member of another revision than our source, its twins each at its own address, its
  segment's layout not the image's); 1004 and 1002 likewise. The gate counts addresses, so it said +0 -0. Now
  `scan --check` prints `rows whose verdict changed: N (MATCH -> COPY: N)` and the rows (`cli.verdict_changes`), and
  `scripts/test_link.py`'s `test_state_rows` asserts that a whole scan gives `state/functions.tsv` row for row.

### 2026-12-17: VMerge identical

    bin/ssm --build vmerge scan --check        # functions: 534 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build vmerge link                # stamp: 80 fields, 178 bytes set to the original's (5 time stamp, 75 uninitialised)
    bin/ssm --build vmerge image               # file: identical (105472 bytes, sha256 0c52c49e013ba46a8dbedc14876430fca561375b13c74d2f2c1bf67c097c039d)

The three causes "VMerge and picaNew linked" left, each with its evidence in `reference/tools/README.md`, "The
debug builds" (VMerge, "The image"):

1. **`GFXFont::getCharInfo`** (byte-verified). `int lookupTableIndex = index - charTableLookupOffset;` as one
   declaration. Under 5.3's `-x` a function-static object with a destructor leaves its exception context current,
   and the blocks around a later `delete` of a class with destructible members restore it at their ends (`mov word
   [ebp-N],8`), unless a declaration with an initialiser (or a loop) follows the static at function level. In
   `lessons` (the inbox) and in `--shapes decl` (below).
2. **`StreamIO::write(UInt8)`/`read(UInt8*)` after `base.cpp`** (layout-verified; the file is a stand-in). A
   library experiment (TLIB over the build's objects, ilink32 against the libraries, in a private prefix) showed
   that the layout is the library's member order and that a member after `base` defining the two inlines and
   nothing the link needs is pulled for them alone and gives the binary's addresses. No Core file of `<tribes>` or
   the tree defines them there, so which member the May 1998 library had is NOT known;
   `src/1998-05_vmerge/Core/code/streamByte.cpp` (two functions calling the two inlines; the name is ours) and a hand
   line in `builds/vmerge/link.order` stand in for it. To drop it: remove the file and the line; the image is then
   `.text` 48 bytes off in `base`/`lzhuff` and nothing else.
3. **`resManager.cpp`'s `_DATA`** (data-verified; the code is a reading). The order of a 5.3 unit's template
   strings is the order it makes the instances: the `Vector<T>` functions its own functions call directly, by
   first call, then level by level what those call (a `VectorPtr` wrapper is a level and has no string). The
   binary's 21 strings so name the members called and the order of their first calls: a `Vector` of a non-pointer
   type (`reserve`, `begin`, `end`, `increment`, `last`, and `operator[]` last of all), `VectorPtr`'s `push_front`
   and `last` after `remove`'s `erase`, then `Vector<void*>::pop_back`. Written as the volume list
   (`Vector<VolumeListEntry>`, reserved to `MaxVolumeListEntries`), a queue of unlocked resources
   (`VectorPtr<ResourceObject*>`: `pending`, `purge`) and `createResource` last in the file. The members and their
   order are the data's; which object each call was on, and everything else in those functions, is not.

Items 2 and 3 were replaced later the same day by the first alpha's code ("2026-12-17 (later): VMerge's stand-in
and reading replaced from the alphas" below): `streamByte.cpp` is gone, and the reading's queue was wrong.

The 6 bytes after `.data`'s `_INIT_`/`_EXIT_` records followed, as expected: a `--no-stamp` link differs from the
original in the stamped fields alone (headers 97, `.idata` 41, `.rsrc` 12 bytes).

Not evidence any more: that VMerge's `streamio.cpp` has no string functions "because none of their strings is in the
data". ilink32 lays out a 5.3 unit's own `_DATA` only when something kept refers to it, and nothing kept of
`streamio.cpp` does; the image is the same with them (`reference/tools/README.md`).

ssm:
- `shapes.declarations`: the reverse rewrite of `decl` (`T x; .. x = e;` -> `T x = e;`) refused the join when the
  assignment was the very next statement (the declaration's end token is exclusive, and the first mention after it
  was compared with `>`). `try --shapes decl` now finds `getCharInfo`'s form from the old text
  (`scripts/test_shapes.py`, "decl: a bare declaration assigned by the next statement").

Open in the debug builds: picaNew's two libpng frames, as before (closed the same day, next section).

### 2026-12-17: picaNew identical: the compiler's directory

    bin/ssm --build picanew scan --check       # functions: 563 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build picanew link               # stamp: 84 fields, 212 bytes set to the original's (5 time stamp, 79 uninitialised)
    bin/ssm --build picanew image              # file: identical (152576 bytes, sha256 45e3bc3e68ae2a7d9c5cf94210cafcee4cf8ffd0f4938fcb0296949997de152a)

The full account is `reference/BCC32-53-FRAMES.md`; the probes are `reference/alloc/probes-2026-12-17/frames53.py`
(`types`, `watch`, `force`, `trace`, `sim`, `model`). In short, with how each part is known:

1. **The mechanism** (read from `BCC32.EXE` 5.3, then watched). `home()` (0x423697) places a local of 1 to 3
   bytes with the alignment mask in byte 1 of its back-end type record (0x42371f, 0x42373a). For an array or
   struct that record is 16 bytes from bcc32's small heap, made by 0x409820, which writes byte 0, the size and
   the chain link and nothing else; the heap (0x484ea9, 0x484f9b) never clears a block. One record per (type
   code, size) per file. A hardware watchpoint on the byte over a whole compile shows `home()` as its only reader
   after the record is made (C and C++, `-v` or not, `-Od` and `-O2`): frame offsets are all it touches.
2. **Where the value comes from** (watched, simulated). Most often the block was the first argument of the
   `png_debug( 1, "in png_xxx\n" )` that opens each libpng function, and its first dword is still the
   preprocessor's link to the second argument's block (0x47e114), so the mask is bits 8 to 15 of a heap address;
   else zero pages, another pointer, or a block header's size. A simulator of the heap written from the code
   returns bcc32's own pointer for every request of a compile. Segments are 64K-aligned `VirtualAlloc`s, so the
   bits do not depend on the system. The note under "picaNew's two frames" above called 0x47e116 "a free-list
   link the runtime's free wrote": it is the macro-argument list, not `free`.
3. **By intervention** (the byte set in the compiler's memory, all 256 values per record). picaNew has six such
   records, in `pngrtran.c`, `pngrutil.c` and `pngtrans.c`, and no other file of it has one. The original's bytes
   need `0x09/0x0b`, `0x00`, `0x00/02/04/06`, `0x05`, `0x26/0x27` (`png_handle_hIST`) and `0x00/0x01` (`png_do_bgr`);
   with those, every function of the files is the original's. The original's values are themselves garbage,
   not zeros.
4. **What reaches the heap** (compiled, traced). Not `-y`, `-n`, `-Ti`, `-L`, `-D`, `-H=`, a `BCC32.CFG`, a
   response file, the order or number of files in a run, the directory bcc32 runs from, a stale `.csm`. `-Hu`
   does (one record for the image file it looks for) and is needed. A precompiled header IN USE leaves the heap
   clean, all six bytes 0, which gives `png_do_bgr` and loses four others: excluded, and BORLAND.MAK's `-H= -Hu`
   uses none anyway. `-v` changes no instruction, only the heap: with it the six fit at no length (so the C
   files had none; `-5`, `-O2` and zlib's `-DDEBUG` change the code). What is left is the path of each file opened: between the compiler's `INCLUDE` at 14 and at
   33 characters the trace differs in the 28 requests that hold the 14 system headers' paths, and in nothing
   else.
5. **The search** (compiled, and predicted by the model). Lengths 4 to 200: `png_do_bgr` is the original's at 33
   alone, `png_handle_hIST` at 19, 33 and 94, `pngrtran.c`'s two functions at 50 lengths and `png_handle_sRGB` at
   75; all six records at 33 and nowhere else. The replayed trace predicts the same lengths for the two functions with no compile. At 33 the
   whole of libpng and zlib is the original's (184 functions), also in BORLAND.MAK's own form: one run over the
   library from a response file, the compiler run from a tree of that name with its `BCC32.CFG`.
6. **The build**: `"studio": {"borland": "C:\\Apps\\Borland\\CBuilder3"}` in `ssm.json` (`bcc._map_tree`,
   `bcc.tree_options`; `scripts/test_versions.py`, `scripts/test_link.py`), and `cflags` now end `-H= -Hu` as the
   make rule does, so an image lying in the compiler's `BIN` is never used. 25 characters is the evidence; the name
   is a stand-in, since nothing of the studio's shows it. The twelve other 5.3 builds were compiled with the same
   directory and each keeps every MATCH, so they do not say more and stay on `C:\BC5`.

Left as it is: the scan's `-v` twin of `pngtrans.c` now differs from the object (another heap), so the scan
prints `boundaries inferred, not exact .. in 1 files`; no verdict depends on it. Not looked into: whether the same
heap explains zedBuild's and zedLight's `_vector_new_ldtc_` operands (`reference/LINK.md`, "Compiler operands"); `buildPVS`'s moves
with the directory, 0x01f20878 to 0x01f30878, not to the original's 0x018d0918. The earlier worker's
`BC32DEF.CSM` and `BC32DEF.#00` are still in the 5.3 tree's `BIN` on this machine; a tree without them gives the
same objects, and they can be deleted.

### 2026-12-17 (later): VMerge's stand-in and reading replaced from the alphas

    bin/ssm --build vmerge scan --check        # functions: 534 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build vmerge link                # stamp: 80 fields, 178 bytes set to the original's (5 time stamp, 75 uninitialised)
    bin/ssm --build vmerge image               # file: identical (105472 bytes, sha256 0c52c49e013ba46a8dbedc14876430fca561375b13c74d2f2c1bf67c097c039d)

"VMerge identical" above left two parts of `src/1998-05_vmerge` that gave the bytes without being the studio's
text (its items 2 and 3). Both are now the code of the game's first alpha, and VMerge is the same file. The full
account is `reference/tools/README.md`, "The debug builds" (VMerge: "The image", "The alphas"). In short, with
how each part is known:

1. **The evidence**: the two Alpha Tech Releases' executables, Borland C++ 5.02 release builds of the game that
   link all of Core. Their COFF time stamps are DOS dates and times (date in the low word): Feb 21 1998 and Jul 25
   1998, VMerge's May 22 between them. A file is compared with one as with any original: a scratch `ssm.json`
   outside the repository with a build whose `exe` is the alpha, whose version is a scratch directory with the
   1998 version as parent, the game's flags, `"sources"` the files to judge, and `//@<build> 0xVA` markers where
   the search does not place a function; then `SSM_CONFIG=.. bin/ssm --build <alpha> tu FILE --all`. Core's
   members were found by searching the alphas for the 1998 versions' cached objects' code. Nothing of an alpha is
   run or kept in the repository.
2. **`bitstream.cpp` replaces `streamByte.cpp`** (proven for February; likely for May). The first alpha has, between
   `base` and `blkstrm`, `bitstream.cpp` with `BitStream::writeString` and `readString`, the callers of
   `StreamIO::write(UInt8)` and `read(UInt8*)` the layout asked for; no static object. Written out
   (`Core/code/bitstream.cpp`, `Core/inc/bitstream.h`), all 16 functions are the alpha's byte for byte; the hand
   line in `builds/vmerge/link.order` names it. By July (the second alpha) the string functions were `StreamIO`'s.
   Not known: whether May's file had more than February's; nothing of it is linked but the two inlines.
3. **`resManager.cpp`'s discarded functions** (proven for February; May's data agrees throughout). The alpha's
   resource manager, 45 functions with the static constructor and destructor, all byte for byte: a `ThreadBase`
   with a volume list (`Vector<VolumeListEntry>`), a queue of resources for the thread to load
   (`VectorPtr<ResourceObject*>`), a dictionary and a linked timeout list. With the asserts VMerge's strings name,
   the unit's `_DATA` is VMerge's to the byte at the first compile, the 21 `tVector.h` strings in their order
   included, and the six kept functions are unchanged. The reading it replaces had the volume list right and the
   queue, the timeout list and `operator[]`'s caller wrong. `ResourceManager::add( ResourceType * )`'s test around
   its third assert is under `#ifdef DEBUG`: VMerge has the compare, neither alpha does. 40 of the 45 are also
   July's; the text is February's where they differ.
   Not known: May's `MaxVolumeListEntries` (20 in February, 100 in July) and whether any of July's five changed
   functions had changed by May; the asserts' conditions; the names no string gives; which of two functions the
   "pending" assert was in (the text takes the one whose resource has no lock).

Not done, a lead: `tagDictionary.cpp` (in Core in 1998) is in the first alpha at 0x00467b64. Compiled the same
way, 16 of its functions are the alpha's, `readAscii` differs and the seven data-verified ones are not placed: the
alpha's code there would give their text, as it gave resManager's. `gfxRes.cpp` was not compared.

What went wrong before, for the next such case: a discarded function's strings in a 5.3 debug unit pin the calls
and their order, not the objects, and a text can satisfy them and be wrong (the queue). An older or newer RELEASE
build of the same library, where the functions are kept, is the check; the asserts compile out, so one text is
judged by both binaries.

### 2026-12-17 (later): VMerge's tagDictionary from the first alpha

    bin/ssm --build vmerge scan --check        # functions: 534 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build vmerge link                # stamp: 80 fields, 178 bytes set to the original's (5 time stamp, 75 uninitialised)
    bin/ssm --build vmerge image               # file: identical (105472 bytes, sha256 0c52c49e013ba46a8dbedc14876430fca561375b13c74d2f2c1bf67c097c039d)

The lead the section above left is done: `src/1998-05_vmerge/Core/code/tagDictionary.cpp` is the first alpha's
member, every one of its 28 functions byte for byte there (asserts out), and VMerge's `_DATA` for the unit is the
original's as before. Full account: `reference/tools/README.md`, "The alphas" (`tagDictionary.cpp`, "The flags").

1. **The flag**: the first alpha imports `cw3230mt.DLL`, so it is compiled `-D_RTLDLL` for the comparison; that
   alone made `readAscii` MATCH (its `isspace` reads `_chartype` through the import slot), the text unchanged.
   `bitstream.cpp` and `resManager.cpp` give the same verdicts with it (16, 45; against July 40 of 45).
2. **The discarded functions** were a reading of the data and were wrong in shape: the alpha has `find` through a
   lower bound, `idToString`/`idToDefine` under the lock, `findIDs`, `findStrings`/`findDefines` over a static
   `match` (DOS wild cards), `defineToId` as a walk with `strcmp`, and `merge( const TagDictionary & )` where the
   reading had `reserve( int, int, int )`; `merge` reserves the strings twice, the second for the defines' sizes,
   as the binary has it. `writeHeader` is `<tribes>`'s form with a 65,808-byte line buffer. The lookups are
   `const`, so they use `Vector`'s assert-free `const` `begin`/`end` and add no string to VMerge's data.
3. **Line numbers**: two blank lines fewer before `compare` keep `addDefine`'s and `addString`'s asserts on 416
   and 433 (`writeHeader` is two lines longer).
4. The `_STCON0_` REF against the alpha was the scratch build's header, not the text: February's `coreRes.h` has
   no `.sdt` type (the overlay the earlier comparison used).

Not known: whether May still had `findStrings`, `findDefines`, `match` and `merge` (VMerge's data neither needs nor
excludes them); the names `lowerBound`, `merge` and the locals. The second alpha's tag dictionary is the later hash
table (`<tribes>`'s), so July says nothing here. `gfxRes.cpp` is still not compared with the alphas.

### 2026-12-17 (later): matilda2 and Zed linked by LINK.EXE

    bin/ssm --build matilda2 scan --check  # functions: 1826 MATCH  3 REF  0 DIFF  0 LOST  0 EXTRA  (3 open)
    bin/ssm --build matilda2 link          # LINK.EXE exit 0; stamp: 5 fields, 20 bytes ..; unresolved externals: 0
    bin/ssm --build matilda2 image         # file: ours 634939 bytes, original 634939; differing bytes outside the
                                           # stamped fields: headers 5, .text 246289, .rdata 1459, .data 146,
                                           # .idata 544, .reloc 12161
    bin/ssm --build zed scan --check       # functions: 4873 MATCH  5 REF  0 DIFF  0 LOST  0 EXTRA  (5 open)
    bin/ssm --build zed link               # stamp: 5 fields, 20 bytes ..; and 2 compile-time literals, 21 bytes
    bin/ssm --build zed image              # file: ours 1933364 bytes, original 1933364; differing bytes outside the
                                           # stamped fields: headers 2, .text 2163, .idata 664

Neither is identical. What was built (README.md, "matilda2", "Zed"):

1. **The assembler** (`f669743c`). The engine's `.asm` sources are assembled by MASM 6.11 (`<masm>`, `C:\MASM611`)
   as `makes/MSVC.MAK` ran it; every assembler module the two links pull is now MATCH, which took matilda2 from
   48 REF to 3 and Zed from 56 to 5 (`57c5d015`). `xref.emptied` no longer calls an `.asm` module "left with no
   functions" (a false note `tu` printed for each).
2. **`ssm link`** (`ssm/mslink.py`, `3347fdad`): LIB.EXE writes the engine's libraries from the make files'
   member lists, RC.EXE the `.rc`, LINK.EXE links `/incremental:yes /debug` from the project's directory under
   the studio's `D:`. Under wine LINK.EXE needs `WINEPRELOADRESERVE=3fff0000-40400000` and `MSDEV98\BIN` on the
   path (mspdb60.dll). Measured, each with the bytes: the `.res` last in the object list (the Rich header lists
   cvtres after cl only then: Rich equal in both); the library order (Ml first for matilda2, `Thred.mak`'s for
   Zed: the pull order lays the engine out as the original does); ML 6.11 against the studio's assembler,
   applied to the library's copy of an object (`masm_studio`): sections at 16 under `.486` (every such module
   of the original is at a multiple of 16, `l_raster`, `.386`, at 4) and no external for an unused `EXTERNDEF`
   (ML 6.11's pull `types.obj`, whose `RealF` constants the original lacks; its Rich header counts 17 objects
   without a compiler id, ours 18 until then). An `EXTERN` stays: `g_macros.inc`'s `timerVal` pulls
   `g_timer`, which the original has.
3. **The stamp**: the COFF and debug directory time stamps, the checksum (0 in both), the PDB signature and its
   age in the `NB10` record (matilda2's 4, Zed's 29: link counts), and apart the compiler's clock, a
   `__DATE__`/`__TIME__` literal (Zed's about box: 2 literals, 21 bytes), found from our map, its object's time
   within two days, and the original's bytes a date or time too. Two full links differ only in those
   (`scripts/test_coff.py`, `test_link`).
4. **`ssm image`**: headers, DOS stub and Rich header, section table, each section and the debug data, imports
   per DLL, the thunk table by name, every symbol of the map against `state/`'s address (a vtable's symbol is 4
   bytes into its COMDAT; a body `state/` names by two symbols, identical code, is at either: `Point2I`'s), and
   the functions whose room differs.
5. **Zed's source** (`6300df83`): THRED.rc without the "Select Brush" item and with `res/thred_pa.bin` (`.rsrc`
   now identical), and two line-count changes the `/ZI` `__LINE__Var` statics (each function's first line) ask
   for: LightView.cpp's three property-sheet blocks without their comment and trailing blank line, and
   ConstructiveBsp.cpp's two stores as one chained line (`ssm try`: the same code either way). Which text the
   studio had there is a guess; the line numbers are the evidence.

Verified: the default build, zedlight, picanew 0 open, matilda2 and Zed as above, `+0 -0`; `test_coff`,
`test_link`, `test_versions` 0 failed.

Open, with what is known:

- **matilda2's four rooms** (likely: the link history). An incremental link gives a function the room
  `align16(size + size // 4)` and a relink keeps it. `Refresh`, `OnEditasTexture`, `OnDblclkMaterialList` and
  `szNameOfMaterial` have 16 bytes less room in the original: the room a first link gives a function 10 to 25
  bytes shorter. The experiment (a scratch script, not in the tool): a full link with those four functions 16
  bytes shorter (and their objects' COFF time stamps changed, else LINK.EXE relinks nothing), then the real
  objects and an incremental relink: every one of the 1822 `.text` symbols at the original's address, `.reloc`
  differing in 81 bytes (12161 now), `Refresh` the original's. What the earlier text was is not known, and
  `ssm link` does not do this: a layout that is the original's only through an invented history is no evidence
  of the history. Left in that experiment: the funclets (`.text$x`) 16 bytes later, because the section's tail
  ends at 0x00450685 where the original's is at most 0x00450680 (the tail reserve's rule is not known).
- **The import order inside each DLL** (unknown). The same names in both; matilda2 MFC42D 174 of 233 at the
  original's place, MSVCRTD 5 of 62; Zed MFC42D 583 of 658, GDI32 0 of 18. Not the import libraries' member
  order; a toy relink appends imports it had not seen, so the original's order is likely its history too.
  Zed's `.idata` 664 bytes and 1844 `.text` operands that name an import slot are this alone.
- **Zed's `.textbss`** reserve (`.text` VirtualSize) 0x200 larger in ours (unknown: no ratio of the section's
  sizes fits both programs).
- **The `.bss` order** of the 3 and 5 REF (g_font's two statics; `itrbasiclighting`'s `StateLightMap` guard),
  and after it the C runtime's data 8 bytes off (Zed's 262 `.text` operands).
- **matilda2's six `THIS_FILE` strings** are lower case in ours; the original keeps the case cl was given, which
  cl does only for a file that uses a precompiled header. Compiling Matilda with `StdAfx`'s `/Yu` put Mledit's
  `.bss` in another order (2 REF more), so it was taken out; likely the project used `/YX` (automatic), not tried.
- The scan's `image:` line for a Microsoft build says "not measured (the last link wrote no PE)": it reads the
  Borland link's `link.json`. Not changed.

Notes that turned out wrong: that some assembler modules "were not found" (the link simply does not pull
them: nothing the program keeps refers to them); that `rn_persp` was missing (it is in Dgfx, now MATCH);
that the Rich header would follow from the compilers alone (only with the `.res` last).

### 2026-12-17 (later): matilda2's link history

    bin/ssm --build matilda2 scan --check  # functions: 1826 MATCH  3 REF  0 DIFF  0 LOST  0 EXTRA  (3 open)
    bin/ssm --build matilda2 link          # history: 2 links .. a full link, then 3 objects of the next build and
                                           # an incremental link
    bin/ssm --build matilda2 image         # file: ours 634939 bytes, original 634939; differing bytes outside the
                                           # stamped fields: headers 1, .text 32      (before: headers 5, .text
                                           # 246289, .rdata 1459, .data 146, .idata 544, .reloc 12161)
    bin/ssm --build zed image              # .. headers 2, .text 275                 (before: .text 2163, .idata 664)

LINK.EXE 6.00's incremental rules are written down in `reference/MSLINK.md`, each marked read (an address in
LINK.EXE, under gdb) or measured (a toy link, `reference/mslink/probes.py`, whose `all` checks every one):
rooms, the end of a group (`.text`'s pad before `.text$x`), the `.textbss` reserve, what a later link keeps and
when it relinks an object, the stamps, the import order (VC6's own `qsort`, `ssm/mscrt.py`), and cl's `.bss` order.

What was done, from a round left uncommitted:

1. **Reviewed and kept**: `ssm/msproj.py` (Developer Studio's builds, `/YX` automatic precompiled header, one
   session per build), the link history in `ssm/mslink.py` (a full link of the first build, the later builds'
   objects put over it and linked incrementally), `msvc.py`'s project hooks, `ssm.json`'s `project` for
   matilda2, `scripts/test_coff.py`'s project and history tests. **Fixed**: the relink rule (the docstring said
   the file time decides; LINK.EXE relinks an object only when its file time AND its COFF stamp both changed,
   measured 2 x 2), so msproj now starts each later build in a later second and `ssm link` refuses (a problem
   line) a session whose object has its predecessor's stamp or a link that left the image unchanged; the debug
   directory's stamp is the last FULL link's; `src/tools/Matilda/earlier/README.md`'s numbers (the room bands
   were one off at the lower end, `.text$x` is at 0x00450680, the `if( obj )` alternative puts it 16 bytes LATE,
   not early) and its citation of a `reference/MSLINK.md` that did not exist (written now). Added: `room`,
   `sizes_for_room`, `group_end`, `textbss` in mslink.py and `test_rules` in test_coff.py.
2. **The stand-in** (`src/tools/Matilda/earlier/`): proven to be a class, not a guess at text: the image fixes
   only four rooms (each a band of 12 sizes) and the end of `.text` (the sum of the quarters, 848 or 849); any
   text giving sizes in those bands with that sum gives the same image. The four `obj &&` removals are the
   smallest natural text in it.
3. **matilda2's import order and THIS_FILE case** follow (the qsort; `/YX`); 1822 of 1822 `.text` symbols at
   the original's address, rooms 0 differ.

Open, with what is known:

- **The `.bss` order** of matilda2's 3 REF (g_font) and Zed's 5 (itrbasiclighting), and the 8 bytes `.data`
  is off after it (matilda2's `.data` VirtualSize and 32 `.text` bytes; Zed's and 275): PROVEN a compiler matter,
  cl 12.00.8168 orders `.bss` by a hash of the decorated names, and a function-static guard's name `?$S<n>`
  carries a counter that each static data member declaration before it advances. One more such declaration in
  g_font's include chain (d in {1,3,6,7,9,12,13} of 1..14 tried) or two in itrbasiclighting's (d in {2,4,5,8})
  give the original's layout exactly (`probes.py bss`). UNKNOWN which declaration the studio's headers had: no
  header in g_font's chain differs in that count between `src/darkstar` and Starsiege's; in itrbasiclighting's
  only `ts_material.h` does. Not changed: no evidence picks the header.
- **Zed's `.textbss`** 0x200 larger (`.text` VirtualSize): PROVEN the rule (half the sum of the `.text`
  contributions, a command-line object's counted with its quarter, discarded duplicate COMDATs included, to
  0x200; an incremental link keeps the full link's) and that the original is a relink (debug directory 22:03:44,
  COFF 22:04:25, PDB age 29, the about box's `__TIME__` after the full link); LIKELY the full link's code was
  0x277 to 0x476 bytes smaller; UNKNOWN which objects. Not stood in: nothing bounds it to one class of text.
- The scan's `image:` line for a Microsoft build still reads the Borland link's `link.json`.

Verified: the default build 0 open, matilda2 1826/3, Zed 4873/5, zedlight 1158, picanew 563, all `+0 -0`;
`test_coff`, `test_link`, `test_versions` 0 failed.

### 2026-12-17 (last): matilda2 byte for byte; Zed's `.bss`

    bin/ssm --build matilda2 scan --check  # functions: 1829 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build matilda2 image         # file: identical (634939 bytes, sha256 dee13ffe...22d2fd)
    bin/ssm --build zed scan --check       # functions: 4878 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build zed image              # .. differing bytes outside the stamped fields: headers 1 (.textbss)

1. **matilda2's earlier text has evidence now** (`src/tools/Matilda/earlier/README.md`). `<tribes>/darkstar/
   Toolbin/matilda2.exe`, the studio's May 12 1998 build (LINK 5.00, read only, never run), calls
   `ResourceManager::load` (0x0040fce9, `this` 0x0045aca8) at the same four places and tests `obj->resource`
   (+0x1c) at each with no test of `obj` (0x00402dd5, 0x00404cce, 0x0040649c, 0x00409440): this directory's
   text, line for line. Its `load` never returns NULL for a name (it adds what the dictionary lacks); the Feb
   1999 one does, which is what the final text's `obj &&` / `!obj ||` guard against. The text was not changed;
   the README says what is evidence (the four tests, May 1998; the rooms, Feb 23) and what is not (that nothing
   else in the class differed at the full link). `<tribes>/darkstar/Tools/Matilda/mods` is an older revision
   still (`TSMaterial`, no `rm.load`), no help.
2. **The `.bss` order, stood in for** (`src/darkstar/README.md`). PROVEN that one tree cannot give both: with one
   static data member more in g_font.cpp's headers matilda2's 3 REF MATCH and Zed's `GFXFont::getCharInfo` (Zed
   compiles g_font.cpp too, April 8) goes REF; no header in the chain has a `#if` on the flags that differ. So
   matilda2 has a version of its own, `src/1999-02_matilda2` (parent `darkstar`): `g_bitmap.h` with
   `GFXBitmap::sm_driverSequenceNumber` declared where a blank line was (no assert moves), defined nowhere (as
   `currentDriverSeqCount` already is). Zed's two: `ITRCollision::nodeCount`, `nodeMax` in `src/darkstar`'s
   `itrcollision.h` (also works in `tplane.h`; in `itrlighting.h` it costs two of `itrlighting.cpp`'s rows).
   The names and the headers are STAND-INS: the counts are what the bytes ask. The choice of header: GFXBitmap was
   the class of g_font's chain changing then (cache info added after Nov 1998), and `itrcollision.h` is already at
   an earlier revision for Zed. The Borland builds of `src/darkstar` see a declaration nothing defines: no change.
   Not done: reading cl's counter out of C1XX.DLL (the coordinator allowed it); it would say which constructs
   advance it, not which the studio's headers had.
3. **Fixed in the tool**: `bcc.fresh` kept an object whose header the view now takes from another version (a
   version gaining its own copy): the record's deps are real paths and the old file had not changed. It now
   asks `versions.locate` of each dep (`_dep_moved`); before the fix the new version compiled nothing.

Open: Zed's `.textbss` reserve (`.text` VirtualSize, 0x200), as before (`reference/MSLINK.md` section 7).
Verified: default, 1004 0 open +0 -0; matilda2 1829, Zed 4878, +3 / +5 -0; zedshape, zedbuild, zedlight,
mpmerger, remapskins, vmerge, picanew 0 open -0 and `file: identical`; test_coff, test_link, test_versions.

### 2026-12-17 (after): Zed's `.textbss`, its history read and not reproduced

    bin/ssm --build zed image              # .. differing bytes outside the stamped fields: headers 1 (as before)
    PYTHONPATH=. python3 reference/mslink/probes.py sum zed     # the sum, and each object's discarded copies

The goal was Zed byte for byte through its link history, as matilda2's. What the image says
(`reference/MSLINK.md` sections 3, 4 and 7 have the rules and the numbers):

- PROVEN, the reserve: the original's `.text` raw data is int3 to 0xf8780 and zero after, VirtualSize 0x173480, so
  `.textbss` is 0x7ad00 (ours 0x7af00) and its full link's sum 0xf5801..0xf5a00 (ours 0xf5c77): 0x277..0x476
  smaller. The sum is now observed contribution by contribution (`probes.py sum`: LINK.EXE under gdb, 5,096
  contributions, every running total LINK.EXE's): both groups of `.text` (`.text$x` too), a command-line
  function `s + s/4`, a library member `s`, a discarded duplicate COMDAT its own `s` (LNK_REMOVE, no quarter).
- PROVEN (measured), two rules more: a discarded copy does not count in a group's pad (`probes.py dups`), and a
  changed library makes the next link a full one (`probes.py libfull`). With the rooms (all 4,549 at the original's
  address), the group ends (the quarters within -5..+7) and no new import or thunk, the only part of the sum the
  history can have changed is the discarded copies.
- PROVEN: `THRED.obj` alone cannot give it. It is the only object the image names as rebuilt after the full link
  (`__TIME__`), and its discarded copies (83 bytes) take the sum to 0xf5c07 at most, the same 0x200 window.
- PROVEN: relinking an unchanged object leaves no byte (a scratch script: full link, then THRED and four more
  touched and relinked: identical outside the stamps), and the `<tribes>` revision changes (Light, LightView,
  THREDDoc) predate the full link (rooms). So nothing in the image names the other object(s); thirteen of Zed's
  own could each account for it alone.
- Not reproduced, no stand-in: the brief allows one only when tied to evidence for which objects changed, and
  there is none. Zed stays at `headers 1` (`.text` VirtualSize). Nothing in `src/` or `ssm/` changed.

Verified: zed 4878 MATCH 0 open, matilda2 1829 and `link` + `image` `file: identical`; test_coff, test_link,
test_versions.

### 2026-12-18: Zed byte for byte, its history through a stand-in

    bin/ssm --build zed link               # history: 2 links, the build before the last (link.history): a full
                                           # link, then 2 objects of the next build and an incremental link
    bin/ssm --build zed image              # file: identical (1933364 bytes, sha256 21f3f277...476e)

1. **The header hypothesis, tested: no header fits** (`reference/MSLINK.md` section 7, "A header changed?"). Each of
   the 525 discarded `.text` copies of Zed's 57 objects (42,123 bytes) was named from the objects and matched, in
   order, to `probes.py sum zed`'s contributions (the per-module totals agree to the byte); each attributed to the
   header defining it, each object's includers from `msvc.includes`. Dropping every copy of one symbol fits the
   window (0xf5801..0xf5a00) for 9 symbols, 5 of them called from the files' own functions (not a header change);
   the header-only form (one inline's body without one call, what only that call kept alive gone, no kept copy
   lost, the inline's room kept) fits for 2 pairs of all: MFC's own `CArray::SetAtGrow` -> `SetSize`, and
   `ts_camera.h`'s `Camera` constructor without `fVisibility.push_back`, compiled 25 bytes shorter (outside its room,
   slack 3). PROVEN for that form; other header changes (two inlines, a class's members) were not enumerated.
2. **The stand-in** (the user's fallback). Searched: one function of one file whose earlier text does not call
   one inline (the inline and what only it kept alive gone from that object, no kept copy lost, the function's
   room kept). Exactly ONE pair of all fits: `CTHREDView::DrawSolid` without `PointArray::addPoint` (sum 0xf5817).
   `src/tools/Zed/earlier/THREDView.cpp` writes its two calls `addPoints( 1, &in_point )` (803 bytes, room 1008 as
   799's). Measured with real links first (a scratch relink: full link with it, then the final object), then
   built in: `link.history` in Zed's `link` (`ssm.json`), `mslink.earlier_objects` compiles `THRED.cpp` and the
   stand-in again (under the file's own name on the studio's drive through `msproj._overlay_drive`, with its
   precompiled header) for the full link and puts the scan's objects of both over them for the incremental one.
   The earlier object's `.rdata` is 126 bytes shorter; the relink lays the final one out as the original has it.
   Nothing is stamped beyond the existing fields (5 fields, 2 compile-time literals). Documented as a stand-in:
   `src/tools/Zed/earlier/README.md`, README.md's table, `reference/tools/README.md`.
3. **Fixed in the tool**: `ssm try` (and every variant through `msvc.compile_one(.., at=..)`) of a Zed file compiled
   `/Yu` put its `#line 1 "name"` above the precompiled header's `#include`, which `/Yu` skips: `__FILE__` came
   out as the copy's path and every `__LINE__Var` one higher, so even "as it is" scored REF (THREDView.cpp's
   `OnViewCentercameraatorigin`: file 69 of 91). The `#line` now goes right after that `#include`, numbered for the
   line after it ("as it is" MATCH, 91); trial.py's `CACHE_VERSION` 5 drops the rows scored the old way.
   matilda2's variants (no `msvc.pch`) are as before.

Proven: the reserve's rule and window (before); that no single header-only call removal fits; that the stand-in
gives the original byte for byte. Likely: other objects than `THRED.obj` changed between the links. Unknown:
which, and how; the stand-in is one choice of one (its shape), with no evidence beyond the sum and the room.

### 2026-12-18: 1.000, from an outside contribution

    bin/ssm --build 1000 scan --check      # functions: 16117 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build 1000 link              # ilink32 exit 0, 0 unresolved, 0 duplicates, the staged order held
    bin/ssm --build 1000 image             # file: identical (3442688 bytes, sha256 42569d3408848481f994cf7684135d18a286a33554845d574e326711b8a8a298)

Retail 1.000 (Feb 20 1999, Dynamix's `reference/exe/Starsiege_1000_dynamix.exe`) as the version `src/1999-02_1.000`
over 1.002: 53 whole files, no `removed`. The text is an outside contribution to the published repository, which
built 1.000 byte for byte from that repository's older one-tree layout: 109 files with `#if STARSIEGE_VERSION ==
1000` / `!= 1000` conditionals, a `builds/1000/link.order`, and a change to `ssm` passing a build's `-D` to TASM32
for `stdlib.asm`. How it was brought in (`rounds/build-1000.md`, "Where the text came from"):

1. Each of the 109 files resolved at 1000 and at the default (only the conditionals on that macro; every other
   directive as written), giving the contribution's 1.000 and 1.003 texts; its 1.003 text against this tree's
   differs in comments, pads and one reformatted enum.
2. Its 1.003-to-1.000 delta merged three ways onto this tree's 1.003, then onto 1.002's copies (base 1.003). Where
   1.002 and 1.000 both changed a place and the two agree outside comments and whitespace, 1.002's text was kept.
   Where they did not (14 files), each was read: the same change in other words (Control's scroll virtuals, the
   key table, the ScrollCtrl, the Landscape plugin's `manager`, the spawn case of PlayerManager, the combo box)
   took 1.002's, and the scan judged it; a real 1.000 difference (the build stamp, the version string, the CD
   track table, the `regEqual` id, the GDI and 3dfx tests) took 1.000's.
3. Files whose result was 1.002's own text were dropped: 56 of the 109 (six of them the mission editor's and
   `move.cpp`, `lsTexTable.cpp`, which the contribution empties for 1.000 and 1.002 has already removed).
4. `stdlib.asm` needs nothing: 1.002's copy already has no `__ftol`, so the `ssm` change was not taken.

The first scan was 16116 MATCH and one DIFF, `MemPlugin::init`: its assert's line, 576, which the merged
`#line` gave as 573 (the contribution's `#line 573` counted its own conditional lines after it). Linked, the image
was identical at the first try (714 of 714 modules at their address).

Changed from the contribution's text, the bytes unchanged: its `#define rendererNameToDisplayText( name )
( name )` and `#define g_inputKeyNames DIKCodeList` written out at each use; its `formatVersionString` declaration
replaced by `extern const char ssGameVersion[];`; comments rewritten where they cited what this tree cannot check
(a Tribes debug object's symbol, "as in Tribes" for a loop `<tribes>` does not have). Kept as the contribution had
it: the `gOGLTx.cpp` order (`isCurrent`, `isCurrentLM` after `refreshBitmap`; the contribution's tree defined
them twice under conditionals), the older texture caches and memory manager, and simVolumetric's three explicit
instantiations, a stand-in for the `home()` gap (README.md, "What stands in"): without them five frames differ;
`bitstream.h`'s stand-in members give it too, at ten more (two to nine and eleven to twenty-four do not), so the
local one was kept.

RemapArt's snapshot `src/1999-02_remapart` now hangs off 1.000 (none of the files it compiles has a 1.000 copy;
`--build remapart` identical). The two share a month, so `vdiff.pairs` put the parent first by name; of two
versions of one month the child is now the older (`reference/versions/1999-02_remapart..1999-02_1.000.diff`).

Proven: 1.000 byte for byte from these sources; every other build unchanged. Likely: the 1.000 copies say what
the studio's 1.000 had wherever the bytes see it. Unknown: the names the contribution marked as guesses (the
paletted-texture members, the single texture cache's sentries), and what stood in simVolumetric.cpp's place.

### 2026-12-19: the engine's assembler modules from source

    bin/ssm scan --check                   # functions: 15099 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm link; bin/ssm image            # link: 562 objects (536 C++, 25 assembly, 1 startup); file: identical

No build links a prebuilt engine library or object any more: the six libraries `scripts/fetch_libs.py` downloaded
(`rbgfx.lib`, `rbgfxio.lib`, `rbml.lib`, `rbterr.lib`, `rbts3.lib`, `rbCommon.lib`) and `types.obj`, `m_trig.obj`,
`mipBlit.obj` are out of the build; the script and its call in `scripts/ssm_config.py` are removed, so neither CI
nor the Docker image downloads anything for the link. What the links took from them was assembler modules alone
(21 library members in the game builds, `g_bm`, `m_matf`, `m_base`, `m_dot` in the tools, and the three objects);
the 13 to 15 "library members pulled that link.order does not name" are all the runtime's (`FILES.C`,
`GLOBALS.C`, `stdexcpt.cpp`, ..), none an engine library's. Each module is now assembled from `src/darkstar`
(Tribes' text, byte for byte `<tribes>`'s; `Terrain/Code/mipBlit.asm` brought in for the game's `_MipBlt`) by
TASM 5.2 with BORLAND.MAK's `ASMFLAGS`, `/t /m /ml /z /zi /w-MCP /DBORLAND` (`/DBORLAND` matters: `types.inc`'s
fastcall macros), with the library's `inc` and the tree's other `inc` directories as include path, in a response
file (the path is longer than TASM32's command line). Compared section by section with the members it replaces
(`omf.parse`: code, data, the fixups in record order, the bytes no record writes, alignment, publics, externals):
all 34 of the libraries' `.asm` members and the three objects are equal, and so are `stdlib.asm` and the two
`vector.asm` under the new flags (they were `/ml /m9`). The game's view gets the tree as the mount `darkstar/`
(`ssm.json`'s `mounts`; a build whose own chain holds `darkstar` is not given it, `config.py`), its link orders
name `darkstar/Ml/Code/m_matf.asm`, and `link.asm_sources` assembles what a link order names in a mount
(README.md, "Versions", "The engine's assembler sources").

zedLight's link order named `rbml.lib:m_base.asm`, which its 5.3 link discarded (nothing refers to it; no row of
its map); as a source its eight functions were LOST, so the line is gone. Counts, before (the fetched libraries)
and after, every scan `+0 addresses matched, -0 regressed` and every image `file: identical`, in both variants:

| build | MATCH before | after | COPY before | after |
|---|---|---|---|---|
| 1.003 | 16531 | 15099 | 180 | 35 |
| 1.004 | 16694 | 15296 | 275 | 35 |
| 1.002 | 16205 | 14775 | 177 | 30 |
| 1.000 | 16078 | 14747 | 255 | 30 |
| extract, vtlist, vt | 656, 671, 840 | 603, 618, 786 | 35, 40, 29 | 29, 34, 21 |
| remapart, babuild | 921, 558 | 837, 504 | 29, 37 | 29, 29 |
| zedshape, zedbuild, zedlight | 848, 997, 1158 | 795, 944, 1100 | 39, 26, 30 | 33, 20, 23 |
| remapskins | 491 | 473 | 49 | 30 |
| textable, mpmerger, vmerge, picanew | 562, 1091, 534, 563 | the same | 53, 36, 28, 4 | 29, 12, 0, 0 |
| mstrsvr, infinitespawn, launch | 53, 299, 285 | the same | 0, 27, 27 | the same |
| matilda2, zed (Microsoft, untouched) | 1829, 4878 | the same | 0, 0 | the same |

What went: the libraries' C++ members were judged beside our sources and MATCHed or were COPY at the same
addresses; two `rn_filln.asm` rows sat on `rn_nontx.asm`'s identical functions. A row of the address's own source
stays. `scripts/test_link.py` reads `g_timer.asm`'s assembled object and the new module names; its one-`ret` twins
are each their source's row now.

Proven: every module the links take is assembled from source to the member's bytes, and every Borland build's
image is its original byte for byte without the libraries. Likely: the studio assembled these same texts with
these flags (the members' THEADR and dependency records name `code\x.asm` and `inc\..`, `C:\Phoenix\Inc\..`, as
BORLAND.MAK's rule would). Unknown: whether its debug builds passed `-DDEBUG` (no source tests it).

### 2026-12-19 (later): the demo

    bin/ssm --build demo scan --check      # functions: 14753 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build demo link              # 556 objects, ilink32 exit 0, 0 unresolved, 0 duplicates, the staged order held
    bin/ssm --build demo image             # file: identical (3444736 bytes, sha256 13fe836be06238ff926d67c58a14892d7e4b35c220222c810083fe4b189ca9d1)

The Starsiege demo (`V 001.000r`, Mar 26 1999, Dynamix's `reference/exe/Starsiege_demo_dynamix.exe`) as the
version `src/1999-03_demo` over 1.000: 28 whole files, no `removed`, `-DSTARSIEGE_DYNAMIX` for `glLoader.cpp` (the
build's `file_flags`, as 1.000's and 1.002's). Against 1.000 with no
file of its own it left 140 open, against 1.002 98; the demo is 1.000's game, network and memory code with 1.002's
graphics drivers, and 1.000 as the parent takes 28 files where 1.002 would take about 43 (`rounds/build-demo.md`,
"Why 1.000 is the parent", "What the demo changes"). Twelve of the 28 are 1.002's (or 1.003's, which 1.002 reads)
text unchanged; three are 1.002's with 1.000's `setResolution`, `GL_POLYGON` and cache sizes; the rest the demo's
own: no tutorial, multiplayer or chat, the campaign held to `ha0` and `ha1`, the HUD's Dynamix logo (tags 160027,
160028 added to the base's `ssTags.h`: macros, no bytes), `regOk` as `DEMO 1.00`, no `dataDump`, the recording
timeouts, the 8-bit warning turning OpenGL off, `stricmp` in `findPlanetByName`, the build stamp. The link order is
1.000's, derived (`--derive-order`: 16 hand lines kept, three places where 1.000's order broke). The image was
identical at the first link after the scan reached 0 open (714 of 714 modules at their address).

Three stand-ins (README.md, "What stands in"): a dead `Int32 lines = 1;` in `HercPlugin::consoleCallback` (one
allocator entry more, `alloc --rewrite pad@30`; no weight-only rewrite gives it), a declaring block for the
options' chat tab (an arm that only jumps out), and `short` on two backward jumps of exactly -128 bytes in
`b_blit.asm` and `p_rastdc.asm`, which Turbo Assembler 5.2 (ours and C++Builder 3's, every `/m`) makes near and the
demo's assembler made short. For the last, `ssm/versions.py` now lets a version's copy of a mounted file replace
the mount's (`src/1999-03_demo/darkstar/Dgfx/code/`; a file the mount lacks is still refused, both in
`scripts/test_versions.py`), and `ssm versions` compares such a copy with the mount's file
(`reference/versions/1999-02_1.000..1999-03_demo.diff`). No `//@demo` markers: the default build's marker pattern
would read them; the search places every function. CI builds it in the `other` job's matrix (artifact `demo`), and
the container with `--build-arg VERSION=demo`.

Gates, after: 1.003 15099 (both configs), 1.004 15296, 1.002 14775, 1.000 14747, remapart 837, all 0 open, +0,
-0; 1.000 and 1.002 linked identical; `test_versions.py`, `test_link.py` pass.

Proven: the demo byte for byte from these sources; every other build unchanged. Likely: the demo is a branch of
1.000 that took 1.002's drivers in March. Unknown: the two C++ stand-ins' text, the demo's assembler, and whether
the demo's drivers differ from 1.002's anywhere the bytes do not see.

## What MATCH did not cover, found by the above

- **A file's own strings and statics** (fixed). A reference into the file's `_DATA` has no symbol
  to agree on and was not checked at all. `Resolver._data_same` now compares the item's content
  with what the original has where its operand points. That moved 68 functions from MATCH to REF.
  Most are real: `BaseShadowRenderImage::drawShadow` uses 0.1 and 100 where the original has 0.15
  and 500; many refer to the wrong string. Three (`Flyer::selectGaitFromGroundSlope`,
  `HudMtrCommand::buildDefaultActionMap`, `Inspect::writeFieldTemplateBlock`) differ only past the
  first 24 bytes of a table and were not opened. Uninitialised statics (`_BSS`) have no content, so
  swapping two of them is still not seen; that needs data layout (open work 4). 117 of 626 file
  data segments are referenced at offsets that do not agree on one base, which is the size of that
  job.
- **Calls inside one file** (fixed). Such a call has no symbol; its target is a position in the
  file. One caller's word could outvote the place where the target function itself had matched, so
  `addCommand` swapped for `addVariable` in `CMDConsole`'s constructor stayed MATCH. Where a
  function's bytes matched is now where it is, unless a `//@` marker says otherwise. Four
  functions went to REF.
- **Uninitialised statics, within one function** (fixed). `scratchBuffer[0]` changed to
  `scratchBuffer[1]` in `c_dbecho` stayed MATCH: the offset sits in a relocated operand and `_BSS`
  has no content to compare. A file's data segment has one base, so all of a function's operands
  into it must imply the same one; 58 functions did not, and are REF. A function with a single
  operand into its `_BSS` still cannot be checked without the file's data layout.
- **Several functions at one address** (not fixed). 1,716 addresses carry more than one row of
  `state/functions.tsv`. Some are legitimate (one original body serving many template
  instantiations: 114 rows at 0x00402800). Others are duplicate bodies in two files of the rebuild
  (`teamMaskToColorIndex` and `ssTeamColourCodeFromMask` at 0x0041a740), and a linked image would
  hold two copies where the original has one. Each row is MATCH on its own terms. The tool does not
  say which copy is the original's.

## Not verified

- The 553 "none" rows above: not broken down. Some are library members the old link pulled in.

## Open work, in suggested order

1. **The LOST functions.** `Resolver._extras` marks a LOST function EXTRA on one of five kinds of
   evidence, each recorded with the row: matched neighbours back to back; a file edge occupied by
   matched code; a file with no match and none of its strings in the image; a class whose type
   information our build emits and the image lacks; a room in which every original function
   (`ghidra_functions.txt`) already has an address. Except for the first and the two whole-file
   and whole-class rules, nothing may refer to the function. All 297 found this way have been
   removed (above). `Resolver._lookalikes` and `Resolver._callers_say` give a LOST function an
   address instead, where the evidence is there.

   Two rules were tried and withdrawn because a check contradicted them: "another file's first or
   last function is adjacent" (wrong for `ssAiGetOwnerSpeedAndClosingRate`, 0x00427a9c: our files
   are not the original's files) and "the class is in the image, so the member is real" (the
   rebuild adds invented members to real classes).

   Located, now DIFF: 21 by resemblance to unmatched code (`_lookalikes`), 59 from a DIFF function
   that calls them (`_callers_say`: the caller's instructions are lined up with the original's, and
   where our call sits on an original call with two agreeing instructions on each side, the
   original's target is the address). The old table knows an address for 11 of the 59 and agrees
   on all 11; with a looser alignment it disagreed on 2 of 14, hence the context rule. Pointers in
   data tables that matched code refers to are followed too (`_table`); that located only 2.

   The 697 still LOST, by what is known (`ssm next` prints the groups and the current counts):
   63 are real (the original has unclaimed functions where they would sit; addresses listed), 78
   share a room with fewer unclaimed original functions than candidates, about 190 have no room
   but something still refers to them, 108 have neighbours that are not adjacent in file order,
   256 are in files with nothing matched, and about 20 are static initialisers or inline copies.
   Apart from the 63, no evidence the tool can read says whether they are real; they settle as
   their callers and files get written.
2. **Duplicate bodies**: say which of several functions at one address is the original's (link
   order, or the file whose neighbours are adjacent there) and mark the others.
3. **From the pilot's reports**:
   - A DIFF function can get worse with no verdict changing. Record each DIFF function's score
     (instructions reproduced) in `state/functions.tsv` and gate on it. Scoring all 975 takes about
     15 s of `objdump`; it should be cached per object.
   - `ssm diff` on a MATCH function prints hunks for operands into the file's own data (an address
     on one side, `<_DATA+0x..>` on the other). Print both sides the same way.
   - A REF on own data says "not ours" without showing either side or naming the static.
   - `ssHercNewWeaponArray` is REF at 0x005eb5c4, placed there by content; the original inlines it.
     Small helpers placed by content at an unrelated address should not be placed at all.
   - Functions that sit in the wrong file (`Vehicle::loadHudPrefs` in `ssWeaponArray.cpp`,
     `Vehicle::requestNavMarkerDrop` in `esNavMarker.cpp`) cannot reach MATCH where they are: their
     statics belong to another file's data. Moving them is file-boundary work (5).
   - Old-process comments (`ROUND 38`, `fixes/queue/...`, per-line addresses) go stale on every
     edit; decide whether to strip them.
   - The next pilot should run with Ghidra up, on files without a near-miss bias, and for longer,
     to measure the rate on functions that are not almost done.
4. **Data comparison**: each file's `_DATA`/`_BSS` against the image (string pool order, statics).
   The resolver already collects each module's data base address (`Resolver.segbase`); nothing
   checks content yet. Vtables and type descriptors are already compared as virtual segments.
5. **File boundaries and link order** from matched addresses, then the `ilink32` whole-file check.
   The old repository has a working `ilink32` recipe (`tools/link_ilink32.sh`).
6. **Source-form search**: port the old `tools/cgs_search.py` rewrite rules onto `ssm tu`.
7. **Original function ends**: for a DIFF function the original's extent is "up to the next address
   known to start something" (`Resolver.extent`). Ghidra's function list would make it exact
   (`<ghidra-project>/Starsiege.gpr`, live daemon; see the old `docs/agents/ghidra.md`).

## Things that will bite

- **Never compile in the shared `<wine-prefix>` prefix.** Other sessions use it, and bcc32 runs that
  share a prefix fail silently. `ssm` copies it into private RAM prefixes; keep it that way.
- **The gate is per address.** `state/functions.tsv` is keyed by original address, so renames and
  moves are invisible to it (checked: a function rename and a file rename give no regression, a
  one-character break gives one). Where two functions match at one address, breaking one of them
  is not a regression while the other still matches.
- **A template or inline function exists in many objects.** The tool reports the best copy; which
  copy the linker takes is a link-order question.
- **Calls between functions of one file carry no fixup.** `split_units` in `match.py` finds them by
  encoding and treats them as implicit relative fixups. If a file's verdicts look wrong after a
  neighbour changes size, look there first.
- **`UNIQUE_MIN` (12 bytes)**: a unit with fewer fixed bytes is never placed by a content hit alone;
  it needs a caller, a neighbour or a marker.
- **Markers outvote callers** (`MARK_WEIGHT` in `match.py`). A wrong `//@ 0xVA` shows up as REF on
  the callers that disagree.
- **The object cache is keyed by content** (source, the headers the last compile read, the recipe).
  A git worktree seeds its cache from the main checkout's on its first scan (`bcc.seed`).
- **`harness/` and `ssTest*` are excluded** in `ssm.json`: they are the old project's test code,
  not part of the original.
- **`.cpp` files that another file textually `#include`s** are compiled on their own as well.
  Harmless (their functions just appear twice), but it inflates counts slightly.

## How the matcher decides (short version)

1. `omf.py` reads an object into sections and fixups. `bcc.py` attaches exact function boundaries
   from the debug twin.
2. `match.split_units` cuts each code segment into functions; each virtual segment is one unit.
3. `match.search` finds where each unit's fixed bytes occur in the image, checking relocation
   sites.
4. `match.Resolver.run` places units: unique content hits first, then repeatedly whatever the
   already-placed units imply (their fixups name callees' addresses; a file's code is contiguous).
5. `Resolver._settle` settles one address per symbol (references outvote duplicate definitions; a
   file-local function is where its bytes matched),
   re-checks every fixup of every placed unit against it, and assigns MATCH / REF / DIFF / LOST.
6. On a whole scan, `_lookalikes` gives a LOST function an address where unmatched code resembles
   it, and `_extras` marks the LOST functions the original has no room for.
