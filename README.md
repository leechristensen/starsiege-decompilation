# starsiege-decompilation

A byte-for-byte reimplementation of `Starsiege.exe` (Dynamix, 1999; Borland C++ 5.02) in C++, and
`ssm`, the tool that says in about a second whether a compiled function is the original's. The same
tree builds the studio's tools that shipped beside the game, each byte for byte as well.

- `PROCESS.md`: how the work is done and why it is built this way.
- `AGENTS.md`: the brief for someone writing game code (the `src/` loop).
- `HANDOFF.md`: current state, what is verified, what is open, where to go next.
- `reference/COMMANDS.md`: every `ssm` command and option.
- `reference/LINK.md`: how the link and the image check work, and the linker's rules behind them.
- `reference/tools/README.md`: the studio's other programs, where each came from and what it is.

## Status

Every released `Starsiege.exe` is in `reference/exe/` (`reference/exe/README.md` says where each
came from), and the studio's tools are in `reference/mstrsvr/` and `reference/tools/`. As of 2026-12-19
each of them is built byte for byte (`file: identical`) from `src/`:

| program | original | build | functions | compiler | CI |
|---|---|---|---|---|---|
| Starsiege 1.003, Starsiege Players' edit (the target) | `reference/exe/Starsiege_1003_ssp.exe` | (default) | 15,099 | Borland C++ 5.02 | yes |
| Starsiege 1.003, Dynamix | `reference/exe/Starsiege_1003_dynamix.exe` | (default), `dynamix` config | 15,099 | Borland C++ 5.02 | yes |
| Starsiege 1.004, Starsiege Players' edit | `reference/exe/Starsiege_1004_ssp.exe` | `--build 1004` | 15,296 | Borland C++ 5.02 | yes |
| Starsiege 1.004, Dynamix | `reference/exe/Starsiege_1004_dynamix.exe` | `--build 1004`, `dynamix` config | 15,296 | Borland C++ 5.02 | yes |
| Starsiege 1.002, Dynamix | `reference/exe/Starsiege_1002_dynamix.exe` | `--build 1002` | 14,775 | Borland C++ 5.02 | yes |
| Starsiege 1.000, Dynamix (retail) | `reference/exe/Starsiege_1000_dynamix.exe` | `--build 1000` | 14,747 | Borland C++ 5.02 | yes |
| the Starsiege demo, Dynamix | `reference/exe/Starsiege_demo_dynamix.exe` | `--build demo` | 14,753 | Borland C++ 5.02 | yes |
| the master server | `reference/mstrsvr/mstrsvr.exe` | `--build mstrsvr` | 53 | Borland C++ 5.02 | yes |
| RemapArt | `reference/tools/RemapArt.exe` | `--build remapart` | 837 | Borland C++ 5.02 | yes |
| RemapSkins | `reference/tools/RemapSkins.exe` | `--build remapskins` | 473 | Borland C++ 5.02 | yes |
| extract, vtList, vt (the volume tools) | `reference/tools/extract.exe`, `vtList.exe`, `vt.exe` | `--build extract`, `vtlist`, `vt` | 603, 618, 786 | Borland C++ 5.3 | no |
| InfiniteSpawn, BaBuild, Launch | `reference/tools/InfiniteSpawn.exe`, `BaBuild.exe`, `Launch.exe` | `--build infinitespawn`, `babuild`, `launch` | 299, 504, 285 | Borland C++ 5.3 | no |
| zedShape, zedBuild, zedLight | `reference/tools/zedShape.exe`, `zedBuild.exe`, `zedlight.exe` | `--build zedshape`, `zedbuild`, `zedlight` | 795, 944, 1,100 | Borland C++ 5.3 | no |
| texTable, mpMerger, VMerge, picaNew (debug builds) | `reference/tools/texTable.exe`, `mpMerger.exe`, `VMerge.exe`, `picaNew.exe` | `--build textable`, `mpmerger`, `vmerge`, `picanew` | 562, 1,091, 534, 563 | Borland C++ 5.3 | no |
| matilda2 | `reference/tools/matilda2.exe` | `--build matilda2` | 1,829 | Visual C++ 6.0, MASM 6.11d | no |
| Zed | `reference/tools/Zed.exe` | `--build zed` | 4,878 | Visual C++ 6.0, MASM 6.11d | no |

The functions column is the scan's MATCH count; every build has 0 open. CI builds and checks every
program whose compiler it can obtain, Borland C++ 5.02 ("Setup"); Borland C++ 5.3, Visual C++ 6.0 and
MASM 6.11d are not freely redistributable, so the builds that need them run only where you provide
those trees ("Other compilers" below), and CI and the container leave them out.

## Quick start

With Docker, one command builds the game and checks it is the original:

    docker build --output out .

`out/xrBStarsiege.exe` is the result. The build fails if it differs from the original by one byte.
`--build-arg VERSION=1004` builds 1.004 instead, `--build-arg VARIANT=dynamix` Dynamix's own release;
`VERSION=1002`, `1000`, `demo`, `mstrsvr`, `remapart` or `remapskins` the others the container can build.

Without Docker, on Debian 12:

    sudo dpkg --add-architecture i386 && sudo apt-get update
    sudo apt-get install wine wine32:i386 binutils python3
    git clone https://github.com/leechristensen/tribes-build-image ../tools
    WINEPREFIX=~/.wine-ssm WINEARCH=win32 wineboot -i

Write a config with those paths and point ssm at it:

    python3 scripts/ssm_config.py ssp --bc ../tools/BC5 --wine-template ~/.wine-ssm
    export SSM_CONFIG=$PWD/ssm.ssp.json

Then:

    bin/ssm scan     # compile and compare every function; ends "0 open"
    bin/ssm link     # link the executable
    bin/ssm image    # compare it with the original; ends "file: identical"

The same three with `bin/ssm --build 1004` build and check 1.004 ("The 1.004 build" below), and with
`--build NAME` every other program in "Status". "Setup" below has the details.

## Setup

Two ways: a container that has everything, or the same steps by hand on Linux.

**In a container.** The `Dockerfile` installs wine and binutils on Debian 12, fetches Borland C++
5.02 and Turbo Assembler 5.2, checks their hashes, makes the wine prefix and writes its own config
(`ssm.docker.json`, found through `SSM_CONFIG`):

    docker build --output out .                  # build, link, and fail unless the result is the original
    docker build --target tools -t ssm-tools .   # or only the environment, for the other commands:
    docker run --rm -it -v "$PWD":/src ssm-tools # then, inside: ssm-config, then bin/ssm scan ...

`--build-arg VARIANT=dynamix` (or `ssm-config dynamix`) targets Dynamix's own release instead
(`reference/exe/README.md`), `--build-arg VERSION=1004` (inside: `bin/ssm --build 1004 ...`) 1.004, and
`VERSION=1002`, `1000`, `demo`, `mstrsvr`, `remapart` or `remapskins` those builds. The container has Borland C++
5.02 only: the builds of other compilers are not in it ("Other compilers").

**By hand** (Debian 12, as the container; other distributions: the same packages by their names):

1. The packages: wine with its 32-bit half, binutils and Python 3.

       sudo dpkg --add-architecture i386
       sudo apt-get update
       sudo apt-get install wine wine32:i386 binutils python3

2. The Borland tools. [tribes-build-image](https://github.com/leechristensen/tribes-build-image)
   has Borland C++ 5.02 (`BC5/`) and Turbo Assembler 5.2 (`TASM/`) side by side; the container uses
   commit `ac1b3e66`. Check them against "The build tools' hashes" below before anything else: the
   bytes come out the original's only with those exact files.

       git clone https://github.com/leechristensen/tribes-build-image <tools>
       git -C <tools> checkout ac1b3e664d3461c836f0073d769b9a21376c2c1a

3. A wine prefix for ssm to copy from (`wine_template`). ssm never runs in it or writes to it: each
   compile worker gets its own prefix built from its registry files and `drive_c`.

       WINEPREFIX=<wine-prefix> WINEARCH=win32 WINEDLLOVERRIDES=mscoree,mshtml= wineboot -i
       WINEPREFIX=<wine-prefix> wineserver -w

4. The config. `ssm.json` ships with `/path/to/...` placeholders; `scripts/ssm_config.py` writes a
   copy with your paths beside it (`ssm.ssp.json`, ignored by git), as CI and the container do:

       python3 scripts/ssm_config.py ssp --bc <tools>/BC5 --wine-template <wine-prefix>
       export SSM_CONFIG=$PWD/ssm.ssp.json

   `dynamix` instead of `ssp` targets Dynamix's own releases; either config serves 1.003 and, with
   `--build 1004`, 1.004, and every other build in "Status" (1.000, the demo and 1.002 are Dynamix's alone, and
   the tools have no variants: their entries keep their own originals and flags, so either config builds
   them the same). `tasm` defaults to `TASM` beside `bc`, which is where tribes-build-image has it. Or
   edit `ssm.json` itself: `bc` and `wine_template` (`exe` already names the target in `reference/exe/`;
   relative paths are taken from the config's directory; `${SSM_BC}` in a build's `libs` stands for
   its compiler tree). `kuna` is optional (`--flow` only; "kuna" below): add it to
   either. The builds of other compilers need their trees ("Other compilers").

5. Check: `python3 reference/exe/verify.py` (the original executables' hashes), then the three
   commands below. A first `bin/ssm scan` that ends `0 open` says the tools are right.

**The scratch directory.** ssm keeps its working files in `/dev/shm/ssm-<uid>/<checkout>`, a RAM
disk, unless the config sets `work` (another build's are beside it: `<checkout>-1004`, `<work>-1004`). Each compile worker has a private wine prefix there with a
wineserver that stays up between compiles (it exits ten minutes after the last; `bin/ssm stop` ends it
at once), so starting bcc32 costs tens of milliseconds and a scan's hundreds of compiles run in
parallel. The prefixes must be private: bcc32 fails silently when two compiles share
one. The object cache, precompiled headers and the link's output sit beside them. One directory per
checkout keeps worktrees apart (a new worktree starts from a copy of the main checkout's objects).
Expect 0.5 to 2 GB per checkout; all of it is rebuilt when deleted. Where `/dev/shm` is small (64 MB
in a container by default) set `work` to a directory on disk: it works, more slowly.

**Other compilers.** Fourteen of the tools were not built by Borland C++ 5.02 ("Status"): the 5.3
ones by C++Builder 3's Borland C++ 5.3, matilda2 and Zed by Microsoft Visual C++ 6.0 with MASM 6.11d.
None of these is freely redistributable, and this repository neither ships nor downloads them: bring
your own copy, from your own media, laid out as "What it needs" says and checked against the hashes
there, and name the trees when writing the config:

    python3 scripts/ssm_config.py ssp --bc <tools>/BC5 --wine-template <wine-prefix> \
        --bcb3 <bcb3> --vc6 <vc6> --masm <masm>

(each of `--bcb3`, `--vc6` and `--masm` is optional: without one, the builds that need it say so when
used and every other build works). They run under the same wine. CI and the container do not build them.

## Build, link and check the image

Three commands, run from the repository's root, take the sources to a `Starsiege.exe` and say whether
it is the original. There is no makefile: `ssm` drives the compiler and the linker.

**0. Once: set up the machine** ("Setup" below). Borland C++ 5.02, Turbo Assembler 5.2, wine,
binutils' `objdump` and Python 3, and `ssm.json` pointing at them and at the original executable
(`reference/exe/Starsiege_1003_ssp.exe`). Nothing is installed and nothing outside the repository is
written to; the tool's scratch is `/dev/shm/ssm-<uid>/<checkout>`, in RAM, and may be deleted at any
time ("The scratch directory" below).

**1. Build and verify: `bin/ssm scan`.** Compiles every `.cpp` of the build's version of `src/`
("Versions") with bcc32 (only the files
that changed since the last run), compares every function with the original's bytes and writes the
result to `state/`. About a minute the first time, 30 to 40 seconds after that. It should end:

    functions: 15099 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    ...
    .text: 2908160 of 2908160 bytes are ours (100.00%): ...

Anything other than `0 open` is listed by `bin/ssm next`; a file that fails to compile is named with
bcc32's message. To check without writing `state/` (after editing, before a commit): `bin/ssm scan
--check`, which ends `since last scan: +0 addresses matched, -0 regressed`.

**2. Link: `bin/ssm link`.** Links the objects the scan built (and the assembly sources, the prebuilt
libraries and the resources) with ilink32, about 12 seconds. The lines to read:

    link: 562 objects (...); ilink32 exit 0; PE written: /dev/shm/ssm-<uid>/<checkout>/link/xrBStarsiege.exe
    stamp: 299 fields, 40075 bytes set to the original's (41 time stamp, 258 uninitialised); ...
    unresolved externals: 0
    duplicate publics: 0 symbols in 0 groups of modules
    staged order: held (the map's .text follows link.order)

The executable is `xrBStarsiege.exe` in the directory the `PE written:` line names, with `Starsiege.map`
and `ilink32.log` beside it; `--out DIR` puts them in a directory of your choice. The name is the
original's internal module name; copy it as `Starsiege.exe` to use it. After the link the time stamps
and the bytes ilink32 leaves uninitialised are set to the original's values (`stamp:`; `reference/LINK.md`, "The stamp",
says which and why this hides nothing). `bin/ssm link --no-stamp` leaves the file as ilink32
wrote it: the same program, 6,537 bytes different from the original, all inside those fields.

**3. Check the image: `bin/ssm image`.** Compares the executable just linked with the original, every
header field and every byte, about 45 seconds. The last line is the verdict:

    file: identical (3545600 bytes, sha256 7dde1c9cfbdd71839d2b2fdd689b93c01fd8b1ce988c11a837f71ed33a6c185b)

When it is not identical, that line gives the differing bytes per section and the lines above it say
where they come from (a module off its address, a function of another size). `bin/ssm image EXE`
checks any other linked file, a `--no-stamp` one for instance. To see it without trusting the tool:

    BUILT=/dev/shm/ssm-<uid>/<checkout>/link/xrBStarsiege.exe      # the path from your `PE written:` line
    cmp $BUILT reference/exe/Starsiege_1003_ssp.exe && echo same
    sha256sum $BUILT                                            # 7dde1c9c...c185b

**Then, if you like.** `PYTHONPATH=. python3 scripts/test_link.py` checks what the link must keep
(imports, resources, two links giving the same bytes, a `--no-stamp` link differing only inside the
stamped fields). `scripts/run_exe.py setup`, `images`, `run`, `compare` start the built executable
and the original under wine in a private copy of the game, through the same scripted scenario, and
compare what they print and draw (`scripts/run_exe.py --help`). The tool keeps a wineserver per compile
worker for speed; each exits on its own ten minutes after its last compile, and `bin/ssm stop` stops
them at once.

After changing a source file the same three steps apply; `bin/ssm tu FILE` gives one file's verdicts
in a second while you work.

## The 1.004 build

The same tree builds 1.004 (Aug 13 1999) byte for byte as well: Starsiege Players' edit of it,
`reference/exe/Starsiege_1004_ssp.exe` (sha256 `59f6d94e...2e37`, 3,615,232 bytes). Every command
takes `--build 1004` first (or `SSM_BUILD=1004` in the environment); the build compiles the sources'
version `1999-08_1.004`, the complete base, and the 1.003 build the version `1999-06_1.003`, which
holds the files whose 1.003 text differs ("Versions" below; `rounds/build-1004.md`). Its state is
`builds/1004/state/`, its link order `builds/1004/link.order`, its scratch its own:

    bin/ssm --build 1004 scan --check      # functions: 15296 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build 1004 link
    bin/ssm --build 1004 image             # file: identical (3615232 bytes, sha256 59f6d94e38d3e8a98598bea2714aec06127aa253635613d1001dcd18a69b2e37)

Without `--build` every command is the 1.003 build's, as above. A change must leave both as they are.
Dynamix's own 1.004 (`Starsiege_1004_dynamix.exe`, sha256 `a77e83e2...52c1`) comes out byte for byte
from the `dynamix` config (`scripts/ssm_config.py dynamix`), as its 1.003 does: each config names
the variant's original of every release, and the variants differ in one file's flags (`file_flags`:
`glLoader.cpp` with `-DSTARSIEGE_DYNAMIX`), so one object cache serves both.

## The 1.002 build

The tree builds 1.002 (Apr 10 1999) byte for byte as well: Dynamix's own
`reference/exe/Starsiege_1002_dynamix.exe` (sha256 `00177f0d...52bc`, 3,453,952 bytes). Every command takes
`--build 1002` first; the build compiles the version `1999-04_1.002`, whose parent is `1999-06_1.003`: 65 whole
files whose 1.002 text differs (no mission editor in the game, the older ScrollCtrl and HUD weapon display, Ted and
the Landscape mapper before their console scripting, the older terrain, sky, input and spawn code; "Versions",
`rounds/build-1002.md`), and ten files 1.003 has that 1.002 does not (`removed`). Its state is
`builds/1002/state/`, its link order `builds/1002/link.order`:

    bin/ssm --build 1002 scan --check      # functions: 14775 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build 1002 link
    bin/ssm --build 1002 image             # file: identical (3453952 bytes, sha256 00177f0dc361ceb83b1cd5300bf6cf9bdf8de8b6890ff6d9a905e0a1a7f352bc)

The last two functions to match were of one file each (`rounds/build-1002.md`, "The last two"):
`ScrollCtrl::read` reads the format's fifth flag, for which 1.002's class has no member, into a scratch `BYTE`
through `StreamIO::read(bool *)` (a `bool` local's dead store is dropped, 3 bytes short), and
`HudMtrWeapDisplay::onPreRender` declares the whole block of layout values `onRender` has, two of them unread:
they emit no code, but fill the optimizer's list of 32 expressions, so a later sum gets no place in it and
`m_extraCount` is read from memory again. A change must leave this build as it is too.
It has one variant, Dynamix's: its entry in `ssm.json` gives `glLoader.cpp` its `-DSTARSIEGE_DYNAMIX`
itself (`file_flags`), so either config builds it the same.

## The 1.000 build

The tree builds 1.000 (Feb 20 1999, the retail release) byte for byte as well: Dynamix's own
`reference/exe/Starsiege_1000_dynamix.exe` (sha256 `42569d34...a8a298`, 3,442,688 bytes). Every command takes
`--build 1000` first; the build compiles the version `1999-02_1.000`, whose parent is `1999-04_1.002`: 53 whole
files whose 1.000 text differs (the older memory manager, the older OpenGL and Glide texture caches with paletted
textures, no `formatVersionString` and no `regEqual`, the server list pinging every server; "Versions",
`rounds/build-1000.md`), and no `removed`: 1.000 has the files 1.002 has. Its state is `builds/1000/state/`, its
link order `builds/1000/link.order`:

    bin/ssm --build 1000 scan --check      # functions: 14747 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build 1000 link
    bin/ssm --build 1000 image             # file: identical (3442688 bytes, sha256 42569d3408848481f994cf7684135d18a286a33554845d574e326711b8a8a298)

Its text came from an outside contribution to this repository, which built 1.000 from one tree under
`#if STARSIEGE_VERSION == 1000`: its 1.000 deltas were put on the tree's 1.002, as the versions now write it, which already had 56 of its 109
files' changes (`rounds/build-1000.md`, "Where the text came from"). A change to a 1.002 file is a change to 1.000
too, and must leave this build as it is.
Like 1.002 it has Dynamix's variant alone, `glLoader.cpp`'s define in its own entry.

## The demo build

The tree builds the Starsiege demo (`V 001.000r`, compiled Mar 26 1999, linked Apr 7) byte for byte as well:
Dynamix's own `reference/exe/Starsiege_demo_dynamix.exe` (sha256 `13fe836b...a9d1`, 3,444,736 bytes). Every
command takes `--build demo` first; the build compiles the version `1999-03_demo`, whose parent is `1999-02_1.000`:
28 whole files whose demo text differs, and no `removed` ("Versions", `rounds/build-demo.md`). Its state is
`builds/demo/state/`, its link order `builds/demo/link.order`:

    bin/ssm --build demo scan --check      # functions: 14753 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build demo link
    bin/ssm --build demo image             # file: identical (3444736 bytes, sha256 13fe836be06238ff926d67c58a14892d7e4b35c220222c810083fe4b189ca9d1)

The demo is 1.000's game, network and memory code with most of 1.002's graphics drivers (the OpenGL and Glide
texture caches, `gfxPlugin`, the shadows), and its own changes: no tutorial, multiplayer or IRC chat (the main
menu greys those buttons and rebuilds its tab list, the options' chat tab selects nothing, the CD checks are
gone), the campaign held to the human campaign's first two missions (`ha0`, `ha1`), a Dynamix logo in the HUD's
corner (`IDBMP_DYNA_LOW`, `IDBMP_DYNA_HIGH`), `regOk` setting `$Version` to `DEMO 1.00` with no registry check, no
`dataDump` console command, the recording timeouts of the attract mode (60 s) and the player (32 s), and the 8-bit
warning turning OpenGL off. Two of its assembler modules (`b_blit.asm`, `p_rastdc.asm`) have a backward jump of
exactly -128 bytes short where Turbo Assembler 5.2 makes it near: the demo's copies of those two `darkstar/` files
say `short` (a version's copy of a mounted file replaces the mount's, "Versions"). A change to a 1.000 file is a
change to the demo too, and must leave this build as it is. Like 1.000 it has Dynamix's variant alone,
`glLoader.cpp`'s define in its own entry.

## Versions

`src/` holds one directory per version of the sources, named `yyyy-mm_version`: the compile date inside the
executable, then the version. Each holds whole files and no version conditionals (`#if STARSIEGE_VERSION` is
gone). `src/1999-08_1.004/` is the complete base (`engine/`, `game/`, every file in its 1.004 form); every other
version holds only the files that differ from its parent's, whole, and names its parent in a `version.json` in
its own directory:

    src/1999-08_1.004/version.json      {"parent": null, "removed": []}
    src/1999-06_1.003/version.json      {"parent": "1999-08_1.004", "removed": ["engine/Terrain2/code/gridToTerr.cpp"]}
    src/1999-04_1.002/version.json      {"parent": "1999-06_1.003", "removed": ["game/code/FearMissionEditor.cpp", ..]}
    src/1999-02_1.000/version.json      {"parent": "1999-04_1.002", "removed": []}
    src/1999-02_remapart/version.json   {"parent": "1999-02_1.000", "removed": []}
    src/1999-03_demo/version.json       {"parent": "1999-02_1.000", "removed": []}
    src/darkstar/version.json           {"parent": null, "removed": []}
    src/1999-02_matilda2/version.json   {"parent": "darkstar", "removed": []}

(`removed`: paths, files or directories, the parent has and this version does not: 1.003 has no `gridToTerr.cpp`.)
`1999-02_remapart` is a snapshot: the engine revision `RemapArt.exe` links, older than 1.000 (the month is the
1.000 disc's, which carries the tool; the file has no compile date), holding the two files it differs in; it hangs
off 1.000 (none of the files it compiles has a 1.000 copy of its own, so it reads 1.002's text there). `darkstar` is a tree of its
own, a second base: the engine's Tribes branch, which the zed tools and matilda2 link, taken from `<tribes>/darkstar`
with `<tribes>`'s directory names (`Core/`, `Dgfx/`, `Interior/`, `Ml/`, `Ts3/`, `console/` at its top, no
`engine/`) and changed only where the bytes say so (`src/darkstar/README.md` lists each file and why). A build
names its version (`ssm.json`'s `"version"`, and a build's own): the default build (1.003) and the other tool builds
`1999-06_1.003`, `--build 1004` `1999-08_1.004`, `--build 1002` `1999-04_1.002`, `--build 1000` `1999-02_1.000`, `--build demo` `1999-03_demo`, `--build remapart` `1999-02_remapart`, `zedshape`, `zedbuild`,
`zedlight`, `zed` and `mpmerger` `darkstar` (their modules `Core/code/base`, `Interior/code/itrportal`, ..), and
`matilda2` `1999-02_matilda2`, a child of `darkstar` of one header (its `.bss` order; "matilda2").
`ssm` finds a file in the build's version first, then its parent's, and so on (`ssm/versions.py`). No source
holds a conditional for a version or a branch: `ENGINE_TRIBES` is gone with the Tribes-branch tools' move.

The compilers do not search that way: a quoted `#include "x.h"` is looked for first beside the including file, so
an unchanged base file would read the BASE's copy of a neighbour header its version has changed. So each build
compiles from a merged view, a scratch directory (`<work>/view`: `/dev/shm/ssm-<uid>/<checkout>[-<build>]/view`)
of real directories and one link per file to the nearest version's copy, rebuilt in a fraction of a second by
every `ssm` command. The compiler sees one tree, under the same relative names as before (`code\x.cpp`, so
`__FILE__` and the assert strings are unchanged), and every quoted include is found in the version that wins
(`scripts/test_versions.py` compiles one both ways). A module's name is its path under the version directory
(`game/code/turret`), so `state/`, `link.order` and `ghidra_functions.txt` do not name versions; every path
`ssm.json` gives under `src/` (`src`, `include`, `after`, `resources`, `libs`, `exclude`) is read in the view,
except one that names a version directory itself, which is that file as it is.
The object cache is keyed by the content of the file and of the headers it read, wherever they came from.

The studio's tools' own files are not a version's: they live in `src/tools/<tool>/` (the studio's directory names,
`Vt`, `MasterServer`, `Matilda`, .., with their `code`, `inc`, `res`). `ssm.json`'s `mounts`, `{"tools": {"dir":
"src/tools", "was": "engine/Tools"}}`, puts that directory in every build's view as `tools/`, linked file by file
beside the version's `engine/` and `game/`, so a tool's file compiles from `tools/Vt` as `code\vt.cpp`, as it did
from `engine/Tools/Vt`, and its module is `tools/Vt/code/vt`. A build that walks the whole tree for its sources
(the game's) compiles nothing of a mount; a tool build names its sources (`"sources": "order"`: its link order's;
or a list, matilda2's). Each tool build names the engine version it compiles (`version`). `src/tools/...` names a
tool's file; the old `src/engine/Tools/...` is read as its new place, with a note.

**The engine's assembler sources.** Every Borland build assembles the engine's `.asm` modules it links from
source, with Turbo Assembler 5.2 and BORLAND.MAK's flags (`/t /m /ml /z /zi /w-MCP /DBORLAND`, in a response file
as its rule gave them; `ssm/link.py`); no prebuilt engine library or object is linked, and nothing is downloaded.
Those sources are Tribes' (`<tribes>/darkstar`; the game's versions hold none of them but the unlinked
`c_raster.asm`), so they are the `darkstar` version's files (`src/darkstar/Dgfx/code/p_rastdc.asm`,
`Ml/Code/m_matf.asm`, .., `Terrain/Code/mipBlit.asm`), not copied into a game version. A second mount,
`{"darkstar": {"dir": "src/darkstar"}}`, puts that tree in every build's view as `darkstar/`, beside `engine/`; a
build whose own version chain holds `darkstar` (the zed tools, mpMerger, the 1998 tools, matilda2, Zed) has it at
its top already and is not given the mount. A game build's link order names `darkstar/Ml/Code/m_matf.asm` where
it named the library member `rbml.lib:m_matf.asm` (a darkstar build's names `Ml/Code/m_matf.asm`), and nothing
compiles the mount's C++ sources. A module of the mount assembles in its library's directory with its library's
`inc` and the mount's other `inc` directories as its include path, as the studio's `inc;C:\Phoenix\Inc` did. Each
object is the library member it replaces byte for byte in its code, data, fixups and unwritten bytes (the members
of TribesRebirth's `darkstar-libs-v1` release and the copies the project was measured with alike; `types.asm`,
`m_trig.asm` and `mipBlit.asm`, which the game links as objects, included). A version may hold its own copy of
a mounted file under the mount's name (`src/1999-03_demo/darkstar/Dgfx/code/b_blit.asm`): it replaces the mount's
file in that version's view and its children's; a file under a mount's name that the mount does not have is
refused. `ssm versions` compares such a copy with the mount's file.

Name a file by its real path (`src/1999-06_1.003/game/code/PlayerManager.cpp`), by its path under the version
(`game/code/PlayerManager.cpp`: the build's own copy), or by the old `src/game/code/PlayerManager.cpp`; a real
file the build does not compile (the base's copy, under the 1.003 build, of a file 1.003 has its own) is refused
with the name of the file it uses. Writing a file through the tools (`try --apply`, `move`) writes the version's
file.

To see the versions and what one changed (`ssm/vdiff.py`):

    bin/ssm versions                              # the versions as a tree: parent, files of its own, removals, builds
    bin/ssm versions 1.003 1.004                  # what changed from 1.003 to 1.004: a summary, then a unified diff
    bin/ssm versions 1.003 1.004 --stat           # the summary alone (--names: the paths alone)
    bin/ssm versions 1.003 1.004 engine/Dgfx      # a directory, a file or a glob ('game/code/ss*')

Any two versions compare, not only a parent and its child: each side is its MERGED tree, as a build compiles it
(the mounts, `src/tools`, are in no version). A name is whole or an unambiguous part (`1.003`, `remapart`). Left
out unless `--all` is given: blank lines (so a pad, the blank lines that keep an assert's line, is no change and
the lines it stands for show as what they are; hunks carry the files' own line numbers) and the address-marker
lines (`//@ 0xVA`, `//@1004 0xVA`, `//@WRITTEN 0xVA ..`; a file differing in them alone is not listed). `-w`
leaves out whitespace inside a line; `-U N` sets the context. `reference/versions/` holds the diff of every
dated version against its parent, older first (`1999-02_remapart..1999-02_1.000.diff`, `1999-02_1.000..1999-03_demo.diff`, `1999-02_1.000..1999-04_1.002.diff`,
`1999-04_1.002..1999-06_1.003.diff`, `1999-06_1.003..1999-08_1.004.diff`), written by `bin/ssm versions --write reference/versions`;
`scripts/test_versions.py` fails while one is stale. A version's own files are also plain directories:

    ls -R src/1999-06_1.003                                              # the files 1.003 has its own copy of
    diff src/1999-08_1.004/game/code/PlayerManager.cpp src/1999-06_1.003/game/code/PlayerManager.cpp

To add a version (an older one at the end of the chain, or a child of an existing one): make its directory,
`src/yyyy-mm_version/version.json` with its parent, copy into it each file whose text differs from the parent's
and change it there, give a build `"version": "yyyy-mm_version"`, and write its diff (`bin/ssm versions --write
reference/versions`). A change one version needs in a file the
versions share is made in a copy in that version's directory, never in the shared file. A line an assert passes
(`AssertISV`, `__LINE__`) keeps its number: where a version drops lines above one, blank lines stand in their
place (not `#line`).

## The master server

A third target: the studio's master server, `mstrsvr.exe` (17,920 bytes, a console program; the original is
`reference/mstrsvr/mstrsvr.exe`, sha256 `d356d75c...8a6f`), from the four files of
`src/tools/MasterServer` (the tools' own files, outside the versions, "Versions"; where the original comes from and what
revision of the source it is: `reference/mstrsvr/README.md`). It is `--build mstrsvr`, with its own state
(`builds/mstrsvr/state/`) and link order (`builds/mstrsvr/link.order`):

    bin/ssm --build mstrsvr scan --check   # functions: 53 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build mstrsvr link
    bin/ssm --build mstrsvr image          # file: identical (17920 bytes, sha256 d356d75cdbc91e4e1c3e75a69d81792602fa57a54ac831d9026689aea00c8a6f)

It is compiled with the studio's flags for it (`-D_RTLDLL -x`: the runtime DLL, exceptions on) and linked as its
make file did, `ilink32 -c -Tpe -ap -V4.0 c0x32.obj + mstrsvr.obj servcmd.obj servlist.obj servlog.obj, mstrsvr.exe,
, import32.lib cw32mti.lib`: the build's `link` key in `ssm.json` gives the options, the startup object, the output
name and the libraries' order (the import descriptors come in the order of the first library that imports from
each DLL: KERNEL32 and WSOCK32, then cw3230mt.DLL). The runtime is imported: `cw32mti.lib` names its entries
(`pe.IMPORT_LIBS`), and a variable bcc32 declares imported (`cout`, `_argc`; omf.Obj.import_flags) is read
through its import address table slot, `mov eax,[slot]`, where a call or an address taken goes to the thunk.
Of the library's own code members, XXV.CPP, XXA.CPP, MATHERR.C, MATHERRL.C and SETARGV2.C are linked; its string
members (__strchr.ASM, ..) never are, the import of the same name being found first. SETARGV2.C is too short to
search for and is placed by a hand line in `link.order`. It has no variants: either config builds the same
file, since its entry keeps its own `exe` and gets an empty `file_flags` (`scripts/ssm_config.py`), and it links
none of the engine libraries. In a container: `docker build --output out --build-arg VERSION=mstrsvr .`; CI
builds and checks it (artifact `mstrsvr`).

## The volume tools

Three more programs, the studio's volume tools as the later CD shipped them (`reference/tools/README.md`):
`extract.exe`, `vtList.exe` and `vt.exe`, console programs built by **Borland C++ 5.3** (C++Builder 3's
compiler), each from one file of `src/tools/Vt/code` and the engine's
Core, gfxio, Ts3 and Ml code their make file linked from the libraries. Each is a build of its own, with its own
state and link order (`builds/<name>/`):

    bin/ssm --build extract scan --check   # functions: 603 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build extract link
    bin/ssm --build extract image          # file: identical (92160 bytes, sha256 eb92982cd518768135e41ad57b11c404787e44fa7fb0e9075336e66ebc7bef76)
    bin/ssm --build vtlist scan --check    # functions: 618 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build vtlist link
    bin/ssm --build vtlist image           # file: identical (94720 bytes, sha256 fdfe7b81fc40660ec09bf0949df19ee3a067eedbca0b474aaca338f4406ff7e8)
    bin/ssm --build vt scan --check        # functions: 786 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build vt link
    bin/ssm --build vt image               # file: identical (120320 bytes, sha256 5c4b525ff16ef792ccde86c25125072587a61855ac99bc29f9dd20f7f4bf5b55)

**Another compiler.** A build names the Borland tree that compiles and links it: `"compiler": "bcb3"` takes its
`bc` from the config's key `bcb3` (`/path/to/BCB3` in `ssm.json`; the machine's path in the config
`scripts/ssm_config.py --bcb3 DIR` writes), C++Builder 3's `BIN`, `LIB` and `INCLUDE` ("What it needs"). Everything that follows `bc`
follows it: the tree mapped as `C:\BC5` in the build's private prefixes (a prefix made for another tree is
pointed at this one), `${SSM_BC}` in its `libs`, the object cache's recipe, `import32.lib`, the startup
object and the linker. The tree has no `BCC32.CFG` (its installer writes one), so `ssm` gives what BC5's says,
its own `INCLUDE` and `LIB`, after the command line's directories, where bcc32 searches a configuration file's
(both trees have a `bitset.h`, and the engine's must be found). Its files are upper case (`LIB/CW32MT.LIB`);
`cfg.tree()` finds them whatever the case.

**What 5.3 does differently.** It compiles every function to a virtual segment of its own, which ilink32
keeps only when something refers to it; `_TEXT` keeps the static constructor and destructor. So:
- state/'s row for such a function names its module (`link.own_function`; templates, type descriptors and
  thunk sets stay `-`), `ssm tu` counts them, and a function the link discards (no row in the last whole
  scan) is no open work;
- a module's `_TEXT` (`_STCON0_`, 11 bytes, too short to search for) is placed where its own segments start,
  less its size rounded to 4 (`Resolver._text_before_segments`): ilink32 lays a module out as its `_TEXT`
  followed by the segments it owns, each at a multiple of 4; and the map starts a 5.3 module's row where the
  one before it ended, so `ssm image` takes its first byte at the next multiple of 4;
- a module can be linked for its template instances alone: `registry.cpp` has no function of its own in any
  of the three, but its definition of `Vector<void*>`'s constructor, destructor and `resize` is the first in
  link order, and they follow `m_qsort`'s code (a hand line in each `link.order`);
- the runtime's smallest members (del.cpp, new.cpp, CVTFAK.C, PUREERR.CPP, ..) are placed by hand lines.

The units are compiled with the studio's release flags (its make rules' `CPPFLAGS` and `optCPPFLAGS`, `-O2 -vi`)
and linked as `ilink32 -c -w-dup -V4.0 -m -s -v -Tpe -ap c0x32.obj + .., X.exe, , import32.lib cw32mt.lib`
(the build's `link`): without `-v` the COFF header says "debug stripped" (0x0200) where the original does not,
and the studio's `-s -m` order writes a map of the publics alone, which `ssm` cannot read, so `-m -s`. A build
of `"sources": "order"` compiles only the modules its link order names. The gfxio library's `g_bm.asm` and
the Ml library's `m_matf.asm` are assembled from `src/darkstar` ("The engine's assembler sources"; their link
orders name `darkstar/Dgfx/code/g_bm.asm` and `darkstar/Ml/Code/m_matf.asm`). The engine's sources come out under 5.3 as they are; the tools' own files differ from
`<tribes>`'s later text in what the bytes show: `extract`'s single usage line, `VTList`'s `FindMatch` of
16384 entries, `vt.cpp`'s `printf` for `cout` (no `iostream.h`, which 5.3 compiles only with exceptions on) and
`pVol->open( tempBuf, compressType )` with the size left at its default.

## RemapArt, InfiniteSpawn and BaBuild

Two GUI programs from the same CD and a console one from the studio's tools pack (`reference/tools/README.md`),
each a build of its own (`builds/<name>/`):

    bin/ssm --build remapart scan --check      # functions: 837 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build remapart link
    bin/ssm --build remapart image             # file: identical (125952 bytes, sha256 6f84bc418a611f3943143cebe3c2ad8a0bf6ed00ccfefb280dd363487b4d626c)
    bin/ssm --build infinitespawn scan --check # functions: 299 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build infinitespawn link
    bin/ssm --build infinitespawn image        # file: identical (64512 bytes, sha256 0512672ffa1927bc19c043fc6046d83ff7aef1bfeefd6c2d50a55fd90c6b3b92)
    bin/ssm --build babuild scan --check       # functions: 504 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build babuild link
    bin/ssm --build babuild image              # file: identical (82944 bytes, sha256 25450738e21e689d49c114a08bc42b75e7f825d9a9ddeca327955c0367f389a9)

**RemapArt.exe** is the game's compiler, 5.02, with the game's flags: `src/tools/RemapArt/code/remapart.cpp`
(the studio's `reference/tools/remapart.cpp`, its one change the single loop over the pixels the binary has) and
the engine's Core, gfxio and `PERSIST.CPP` as an older revision than the game's. That revision is the build's
version, `src/1999-02_remapart` (parent `1999-02_1.000`; "Versions"), whole copies of the two files it differs in
(1.002's `PERSIST.CPP` with no `Base::getClassName` and `g_font.cpp` with no `GFXFont::isValidChar` are its
own as well): `stringTable.cpp` whose two Core destructors keep their heap check in a local, and `volstrm.cpp`, which
writes and reads volumes as `PVOL` with no ` VOL` case and whose text above `VolumeStream::openFile` (the studio's,
as `<tribes>` has it) puts its `AssertISV` on line 122, not 124. It is linked `ilink32 -c -Tpe -aa -V4.0 -m -s` after `c0w32.obj`, with `import32.lib
cw32mt.lib`; CVTFAK.C and CVTFAKW.C are hand lines. Its `.rsrc` is two icons, byte for byte the game's
`starsiege.ico`, so the build compiles `src/1999-08_1.004/game/res/starsiege.rc`. `remapart.cpp` and `stringTable.cpp` both define
`stringTable`; ilink32 takes the first, as the studio's link did.

**InfiniteSpawn.exe** is Borland C++ 5.3 (the volume tools' tree, `"compiler": "bcb3"`), the static runtime, linked
as the volume tools are. Its one file, `src/tools/InfiniteSpawn/code/spawnIt.cpp`, is `<tribes>`'s
`darkstar/Tools/infiniteSpawn` taken to the binary's revision 1.1: a port on the command line before the program,
a UDP socket that sends the server a GameSpy query every ten seconds and restarts it after two minutes without an
answer (`buildQuery`, `readResponses`, `sendPing`, the master server's packet with a 2048-byte body). Its `.rsrc` is
`spawnit.rc` with the studio's `spawnit.ico` (byte for byte the binary's icon) and the `DVCLAL` resource the 5.3
linker adds by itself. del.cpp, delarray.cpp, xxa.cpp, xxv.cpp, CVTFAK.C and CVTFAKW.C are hand lines.

**BaBuild.exe** is 5.3 as well, a console program built and linked as the volume tools are:
`src/tools/BATool/code/babuild.cpp` is `<tribes>`'s `darkstar/Tools/BATool/Code/babuild.cpp` unchanged, with
the engine's Core (base, blkstrm, filrstrm, stringTable, filwstrm, resManager, streamio, `PERSIST.CPP`) and gfxio
(`g_bitmap`, `g_barray`, `g_font`, `g_pal`, `gfxRes`, `g_bm.asm`) as they are; nothing of Ml is linked. `registry.cpp`
is a hand line after `filrstrm.cpp` (its `Vector<void*>` instances are the first), and so are the runtime's small
members. Its `.rsrc` is the linker's `DVCLAL` alone. Though from the Tribes tools pack, it links Starsiege's engine
branch, not Tribes': built from `src/darkstar` (2026-12-16) it loses 4 addresses, `StringTable`'s and `DataChunker`'s
destructors (Tribes' heap check in a local), `StreamIO::writeString` (Tribes' `maxLen`) and
`AbstractTaggedClass::create` (Tribes' lookup by the name as given), so it compiles `1999-06_1.003`.

## zedShape, zedBuild and zedLight

The studio's interior tools, three console programs built by Borland C++ 5.3 (`"compiler": "bcb3"`, the static
runtime, `c0x32.obj`, linked as the volume tools are), each a build of its own (`builds/<name>/`):

    bin/ssm --build zedshape scan --check      # functions: 795 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build zedshape link
    bin/ssm --build zedshape image             # file: identical (118784 bytes, sha256 bb88a737322f62398db691f947724878c76c075cd0ffa2ef7cdf5c7779d176e5)
    bin/ssm --build zedbuild scan --check      # functions: 944 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build zedbuild link
    bin/ssm --build zedbuild image             # file: identical (161792 bytes, sha256 ebbaaedf742eeb9072b8aae51688ee6835920295a3f71568b79850bdf9c37cbc)
    bin/ssm --build zedlight scan --check      # functions: 1100 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build zedlight link
    bin/ssm --build zedlight image             # file: identical (180224 bytes, sha256 92b222d2c3ad701c9b0f2f1b2e25517a37bc12e232eba889add9a114913a3d6b)

All three are their originals byte for byte; zedBuild and zedLight through the stamp's one kind that is the
compiler's and not the linker's (`reference/LINK.md`, "Compiler operands"). Where a function makes an array of objects
whose class has a constructor and no destructor, 5.3 calls `_vector_new_ldtc_` with the destructor NULL and, for
its destructor mode, a `push imm32` nothing in the compiler sets: an address in bcc32's process, whatever its
memory held (0x018d0918 in the original's `ITRPortal::buildPVS`, 0x01f20878 in ours; a 93-character `-D` on the
command line moves ours by 0x78), so no source form gives the studio's. The runtime reads that argument only in
its handler for a constructor that throws, to choose how to call the destructor, and there is none. The judge
compares the operand as wild and the row says `compiler garbage set aside: +0x..`; the stamp sets the original's
value: 2 operands in zedBuild (`buildPVS`; `_STCON0_` of `itrportal.cpp`) and 6 in zedLight
(`ITRBasicLighting::MapData::set` twice, `emitSurfaceLight`, `ITRCollision`'s and `PolyBSPClip`'s constructors,
`HuffmanProcessor::buildTables`), of which 5 and 8 bytes differ from ours (the others' garbage is the same as the
studio's). `itr3dmimport.cpp`'s `_STCON0_` (12 bytes, too short to search for) is placed before the module's first
segment, `TPolyVertex`'s constructor, an inline other units define too but this one first in link order
(`Resolver._text_before_segments` takes the segments the link keeps in it).

The tools' own files are `<tribes>`'s `darkstar/Interior/code` `zedSParse.cpp`, `itrbuild.cpp` and `itrlight.cpp`,
unchanged (`src/tools/Zed*/code`). The engine they link is Tribes' branch, not Starsiege's: the builds compile the
version `darkstar` ("Versions"), `<tribes>/darkstar`'s Core, Dgfx, Interior, Ml, Ts3 and console sources, and
nothing of the game's tree; the assembler modules they link (`g_bm.asm`, and in zedBuild and zedLight
`m_dot.asm` and `m_matf.asm`, in zedBuild `m_base.asm`) are that version's own, assembled by TASM 5.2 (zedLight's
link order named the library's `m_base.asm` too, which its link discarded: nothing refers to it). Of the files they compile, five
differ from `<tribes>`'s (`src/darkstar/README.md`): no `__cdecl` on `convertClassName` and `m_qsort` (the tools are
`-pr`), no `hitSolidNode` in `ITRCollision`, and `TS::Material::write` and `MaterialList::version` as they were
before `<tribes>`'s "old show tool" change. The rest is `<tribes>`'s text: `PVOL` volumes, the heap check in a local,
`PERSIST.CPP`'s lookups by the name as given, `writeString` with a `maxLen`, a 72-byte `TS::Material`. Hand lines:
`bitstream.cpp` (its static `HuffmanProcessor`, after `base.cpp`) and `registry.cpp` (the `Vector<void*>`
instances, after `m_qsort.cpp`) and the runtime's members the search cannot place (`del.cpp`, `delarray.cpp`,
`new.cpp`, `newarray.cpp`, `xxa.cpp`, `xxv.cpp`, `cvtfak.c`, `cvtfakw.c`, `pureerr.cpp`; in zedBuild and zedLight
also `vdelldtc.cpp`, `vnewldtc.cpp`), in all three; in zedLight also `tplane.cpp` and the Ml unit `m_euler.cpp`
(between `m_dot.asm` and `m_matf.asm`), and `m_random.cpp` and `m_euler.cpp` as sources where the library's
members are of other sizes. Each `.rsrc` is the linker's `DVCLAL` alone.

## Launch

`launch.exe` (54,784 bytes, January 1999) is Borland C++ 5.3, a GUI program with the static runtime, linked as
InfiniteSpawn is (`c0w32.obj`, `-aa`). Of its code only `WinMain` is the studio's, written from the binary
(`src/tools/Launch/code/launch.cpp`, no source found): it starts the program its command line names with
`CreateProcess` and returns 0, or 1 when that fails. Its `.rsrc` is the linker's `DVCLAL`; del.cpp, delarray.cpp,
xxa.cpp, xxv.cpp, CVTFAK.C and CVTFAKW.C are hand lines.

    bin/ssm --build launch scan --check        # functions: 285 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build launch link
    bin/ssm --build launch image               # file: identical (54784 bytes, sha256 50f54c6f26de505995433ca18f7860088ef04426aebd51452a2370b0e7cef41f)

## The studio's debug builds

Four programs of the tools pack and the CD built by Borland C++ 5.3 with `BORLAND.MAK`'s debug set (every assert
in; `reference/tools/README.md`, "The debug builds", has the flags and the evidence for each change), each a build
of its own (`builds/<name>/`):

    bin/ssm --build textable scan --check      # functions: 562 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build textable link
    bin/ssm --build textable image             # file: identical (125952 bytes, sha256 daf7fa978139099258208d9b326072472936d2b90f67bcb5b15eedb08ae52bb7)
    bin/ssm --build mpmerger scan --check      # functions: 1091 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build mpmerger link
    bin/ssm --build mpmerger image             # file: identical (281600 bytes, sha256 64fe842eae98e432f2b765d7c89b912f4df17f760a6e764e4541fd21b342c065)
    bin/ssm --build vmerge scan --check        # functions: 534 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build vmerge link
    bin/ssm --build vmerge image               # file: identical (105472 bytes, sha256 0c52c49e013ba46a8dbedc14876430fca561375b13c74d2f2c1bf67c097c039d)
    bin/ssm --build picanew scan --check       # functions: 563 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build picanew link
    bin/ssm --build picanew image              # file: identical (152576 bytes, sha256 45e3bc3e68ae2a7d9c5cf94210cafcee4cf8ffd0f4938fcb0296949997de152a)

An assert pushes `__FILE__`, so a debug build compiles under the studio's include path: a build's `studio` key
gives the drive, the directory as the make files named it (`D:\Phoenix`, `e:\fear\darkstar`, `e:\darkstar`), the
library directories whose `inc` the make files copied to its `inc`, the `-I` list as given and the source
directory's spelling (`bcc.studio`; `scripts/test_versions.py`'s `test_studio`). A build's `cflags` compile the `.c`
files its link order names as C (picaNew's zlib and libpng). `studio.borland` names the directory the studio's
compiler was in (BORLAND.MAK's `BORLAND`): the private prefixes map it to the build's compiler tree, beside
`C:\BC5`, and bcc32 is given its `INCLUDE` and `LIB` under that name (picaNew, below).

**texTable.exe** (May 1999, static runtime) is `<tribes>`'s `TexTable.cpp` unchanged over Starsiege's engine at a
revision before 1.003, the version `src/1999-05_textable` (parent `1999-06_1.003`). **mpMerger.exe** (February
1999) is `<tribes>`'s `Tools/mpMerger` with one blank line fewer in `main.cpp`, over `src/darkstar` unchanged,
compiled `-Od` without the optimised set; `lzhuff.cpp` is a hand line in its `link.order` (its copies of
`StreamIO::write(UInt8)` and `read(UInt8*)` are the first). **VMerge.exe** (May 1998) and **picaNew.exe** (November
1998) import the runtime DLL (`-D_RTLDLL`, `CW32MTI.LIB`); each is its original byte for byte. Their engine is 1998's, older than any release's, and is three versions of the tree, each the files that differ from the next, newer one:
picaNew compiles `src/1998-11_picanew` (parent `darkstar`: `GFXBitmap` without its cache info, `PERSIST`, `base`,
`streamio`, `filwstrm`, `g_pal` as the bytes say), RemapSkins `src/1998-07_remapskins` (below) and VMerge
`src/1998-05_vmerge` (parent `1998-07_remapskins`: older Core streams, `volstrm` with no case flag in `FindMatch`,
`g_barray`, `g_pal`, `g_font`, `GFXBitmap` without `pBitsBase`).

**picaNew and the compiler's directory.** Two libpng functions, `png_handle_hIST` and `png_do_bgr`, came out as
the original's instructions at other stack offsets. Borland C++ 5.3 places a local array or struct of 1 to 3 bytes
by an alignment mask it reads from a byte of the type's record that it never sets: whatever the 16-byte block of
its heap held before (most often a link the preprocessor left between the two arguments of the `png_debug( 1, "in
png_do_bgr\n" )` that opens every libpng function). That heap does not clear what it hands out, and its history
is a function of the input: the code, and the path of every file bcc32 opens, its own headers among them. Six
such records in three libpng files each hold the original's bytes to one value or a few (found by setting the byte
in the compiler's memory, all 256 values), and with the compiler's `INCLUDE` directory named by 33 characters all
six come out; at no other length from 4 to 200 do they. So the build says where the studio's compiler was,
`"studio": { "borland": "C:\\Apps\\Borland\\CBuilder3" }`: 25 characters. The length is what the bytes give; the
name is not known, and ours stands in for it (any directory of that length gives the same file). The other 5.3
builds come out the same with it or without and keep `C:\BC5`. `reference/BCC32-53-FRAMES.md` has the mechanism
as read from `BCC32.EXE`, the interventions, the search and what is not known; the scan notes `boundaries
inferred, not exact` for `pngtrans.c`, whose `-v` twin has another heap history.

VMerge's `gfxRes` is written from the binary: the functions its link keeps are the original's byte for byte, the
rest are there for the strings and order its `_DATA` shows (`reference/tools/README.md`, "The debug builds", says
which are which). `resManager` and `tagDictionary` (in Core then) are the alpha's code, as are `bitstream.cpp`: three parts of it that the link discards
are now the code of the game's own alpha, the first Alpha Tech Release's executable (linked Feb 21 1998, Borland
C++ 5.02), compiled with the game's flags and compared there. `Core/code/bitstream.cpp` is the member of the 1998
Core library that stood between `base.obj` and `blkstrm.obj`: the `BitStream` of early 1998 had `writeString` and
`readString`, which call `StreamIO::write(UInt8)` and `read(UInt8*)`, and of it VMerge's link keeps only those two
inlines' copies (the first in library order, so they follow `base.cpp`'s code; a hand line in `link.order`); all 16
functions of the file are the alpha's byte for byte. `resManager.cpp`'s discarded functions are the alpha's
resource manager, all 45 functions of the file byte for byte there with the asserts compiled out: a loader thread,
the volumes in a `Vector<VolumeListEntry>`, a queue of resources to load, the unlocked ones on a linked list; with
the asserts VMerge's strings name, the unit's `_DATA` is VMerge's to the byte, `tVector.h`'s strings in their order
included. `tagDictionary.cpp`'s are the alpha's too, the whole file (28 functions) byte for byte there: the
header writer, lookups by id through a lower bound over the sorted entries, `findIDs`, a wild-card search over the
strings and the defines, `defineToId` and a merge of another dictionary (which reserves the strings twice, the
second time for the defines' sizes); VMerge's `_DATA` for the unit is unchanged. (The alpha imports the runtime
DLL: it is compared with `-D_RTLDLL`, which `readAscii`'s `isspace` needs.) What stays unknown: whether any file
changed between February and May where VMerge shows nothing (the list's size, 20 in February and 100 in July; five
functions differ in July; July's tag dictionary is another, later class), the asserts' conditions, and the names no
string gives.

## RemapSkins

`RemapSkins.exe` (82,432 bytes, July 1998, the second Alpha Tech Release's `Skins` directory) is Borland C++ 5.02,
built and linked as RemapArt is (`c0w32.obj`, `-aa`, the game's flags, `cw32mt.lib`), `--build remapskins`:

    bin/ssm --build remapskins scan --check    # functions: 473 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build remapskins link
    bin/ssm --build remapskins image           # file: identical (82432 bytes, sha256 faa8230787495db9cc906606959ed8bd59feecb5b82968d06be9a200c253a02b)

Its own code, `src/tools/RemapSkins/code/remapskins.cpp`, is written from the binary (no source found): RemapArt's
relative with a window, a progress bar, a time estimate and a Quit button, remapping every `*.bmp` of the directory
to `skins.ipl`. The engine is the version `src/1998-07_remapskins` (parent `1998-11_picanew`): `stringTable` with
the old `DataChunker` (one block list, no free list, no heap check), `streamio` whose string functions are not
virtual and take no `maxLen`, `Vector`'s constructor, destructor and `resize` inline, `avar`'s buffer of 256
bytes (picaNew's is 1024; VMerge's 256), and `g_bitmap` and `g_pal` as the bytes say. Its `.rsrc` is the game's
`starsiege.rc`, which the build mounts as `res/` (its version chain has no `game/`).

## matilda2: the Microsoft toolchain

`matilda2.exe` (634,939 bytes, Feb 23 1999), the material-list editor, is an MFC program built by **Microsoft
Visual C++ 6.0** (cl 12.00.8168, link 6.00.8168) as a debug build: `/MDd` (MFC42D.DLL, MSVCRTD.dll),
incrementally linked. A build says so with `"toolchain": "msvc"` and names the tree with `"compiler": "vc6"`
(`<vc6>`, the key `vc6`, `scripts/ssm_config.py --vc6`: `VC98/BIN`, `VC98/LIB`, `VC98/MFC`, `VC98/INCLUDE`, `MSDEV98/BIN`, as the
Visual Studio 6.0 CD has them). Its assembly sources are assembled by **MASM 6.11d** (`<masm>`, the key `masm`,
`scripts/ssm_config.py --masm`: `BIN/ML.EXE`, mapped as `C:\MASM611`, the make file's name for it). It is judged function by function, and linked by the studio's
own linker as its project did (`ssm/mslink.py`):

    bin/ssm --build matilda2 scan --check  # functions: 1829 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build matilda2 link          # history: 2 links ..; stamp: 5 fields, 20 bytes ..; unresolved externals: 0
    bin/ssm --build matilda2 image         # file: identical (634939 bytes, sha256 dee13ffe25a0d4a1b16bfd7861507cd9359c7dbc9e87bceab049b8a30522d2fd)

Matilda's own sixteen files (`src/tools/Matilda/{code,inc,res}`, `<tribes>`'s unchanged) are all MATCH,
450 functions with their exception funclets. The engine it links is Tribes' branch, the version `1999-02_matilda2`,
whose parent is `darkstar` ("Versions"; `src/darkstar/README.md`), and every function of it is the original's byte for byte, the assembler
modules' too (`types.asm`, the Dgfx rasterisers, `m_base`/`m_dot`/`m_matf`, `ts_fast.asm`: the sources list
those the link pulls) and `ts_matRender.cpp`. g_font.cpp's `.bss` is in the original's order through a
STAND-IN: cl orders a unit's `.bss` by a hash of the names, a function static's guard `?$S<n>` carries a counter
each static data member declared before it advances, and the original's layout asks for one more than
`src/darkstar` declares; Zed, two months later, compiles the same unit and asks for none, so matilda2's headers
are a version of their own, `src/1999-02_matilda2`: `g_bitmap.h` with one more static data member in `GFXBitmap`,
declared and never defined (`reference/MSLINK.md`, section 6; which declaration the studio had is not known).

What the tool does for it: `ssm/coff.py` reads COFF objects and libraries into the same `omf.Obj` (a function
is a COMDAT section of its own under /Gy; an inline, template, string or vtable a virtual one; a function's
`.text$x` funclets a section split at their labels; the C runtime's absolute symbols written into the bytes;
import libraries in the short format; OLDNAMES.LIB's aliases), and `ssm/msvc.py` runs `CL.EXE` in the private
wine prefixes, `C:\VC6` the tree and the studio's `D:\darkstar` a scratch directory of links into the build's view, `src/darkstar`'s libraries (`"root": ""`; "Versions"),
its `Tools` the view's `tools/` (`msvc.drive.mount`)
(with the merged `D:\darkstar\inc` the libraries copied their headers to), each file compiled under the name and
from the directory the studio's build used (`msvc.names`, `msvc.groups` in the build's entry: `__FILE__` is in
the assert strings), and `ML.EXE` for a `.asm` source as `makes/MSVC.MAK` ran it (`/c /D__MASM__ /Cp /DMSVC
/coff`, the group's include path; its own recipe, its `include` lines its dependencies). `pe.Image` reads the incremental-link table (`ilt`, `follow`): every operand that reaches a
`jmp` thunk is followed to its function. With no link order, the build's list of `sources` is the order its
objects are judged in (whose copy of an inline or template instance is the first). A COMDAT function is placed by its neighbours in section order (int3
padding, 16-byte alignment); the link keeps every COMDAT, called or not, so a run of unplaced ones is laid out from
a placed neighbour's end or back from its start (`Resolver._comdat_fill`: the whole run when it meets the placed
section at its other end, else the object's own functions alone), and a function's funclets are one block at the
base its handler's reference says (`Resolver._split_sections`). `MFCS42D.LIB` (WinMain, the static MFC members) is
searched before `MFC42D.LIB`, as link.exe does for an `_AFXDLL` debug build. Matilda is compiled `/GB /Zp4 /MDd /W3 /GR /GX /ZI /Od` (`/Gd`: the make file's
`/Gz` is an older revision's), the engine with `makes/MSVC.MAK`'s flags and its debug set `/Od /Gd /Zi`
(`src/darkstar/makes/MSVC.MAK`); `scripts/test_coff.py` checks the reader, the libraries, the thunk table, a
judgement, the assembler and the link. The scan's `.text` line counts a run of `int3` between two claimed functions as padding, whatever its length (the
room the incremental link leaves), and each import thunk's six bytes alone (`match.claimed`; the import libraries'
thunks sit in groups with code between them): `.text: 326646 of 477936 bytes are ours (68.35%)`.

**The link.** `ssm link` for a Microsoft build (`ssm/mslink.py`; the build's `link` key) does what the project's
make file did, in the link's private prefix with the studio's drive `D:` a stage under `<work>/link/d`: LIB.EXE
writes the engine's libraries (`D:\darkstar\lib\dmml.lib`, `dmcore`, `dmts3`, `dmgfx`, `dmgfxio`; each `libs` entry's
members in its make file's order, those the build compiles), RC.EXE compiles the `.rc`, and LINK.EXE links
`/incremental:yes /debug` from the project's directory (`Tools\Matilda`), so the CodeView record names
`D:\darkstar\Tools\Matilda\Exe\matilda2.pdb`; under wine it needs `WINEPRELOADRESERVE=3fff0000-40400000`
(`reserve`: the incremental database's mapping at 0x40000000). The stage is emptied first, so the first link is
a full one; a build with a project (`msvc.project`, below) is linked again incrementally once per later build of
it. LIB.EXE and LINK.EXE run with Visual C++ 6.0's own `qsort` (`ssm/mscrt.py`: LIBC.LIB's member, in place of
wine's), whose order of equal keys is each DLL's import order. The objects are given in the make file's order with the `.res` last (the Rich header lists cvtres's
entry after cl's only then); the libraries in the order whose pull order lays the engine out as the original
does (Ml first for matilda2, `Thred.mak`'s for Zed). The assembler's objects go into the libraries as ML wrote
them. Which ML matters: the studio's was **6.11d** (the Windows 98 DDK's), not 6.11. Two things say so, and 6.11d
does both where 6.11 does neither: its simplified segments are 16-byte aligned under `.486` (PARA; the original
has every such module at a multiple of 16 and the one `.386` module, `l_raster`, at 4; 6.11 writes DWORD under
every processor), and an EXTERNDEF the module never uses is no external (6.11 writes `types.inc`'s `_RealF_One` ..
into `ts_fast.obj`, which pulls `types.obj`, whose constants the original does not have: its Rich header counts
17 objects without a compiler id, with 6.11's objects 18). The code bytes are the same from both
(`scripts/test_coff.py`, `test_masm`).

The stamp (`mslink.fields`, `--no-stamp`: not) sets what the link fills from the clock or from its own run: the
COFF header's time stamp, the debug directory's, the PDB's signature and its age in the CodeView `NB10` record
(the original's 4: four links wrote the PDB; ours two), and the optional header's checksum (0 in both);
apart, the compiler's clock: a `__DATE__`/`__TIME__` literal (Zed's about box), found from our map and checked
to be within two days of its object's own time. Two runs of the link of one input differ in those and nowhere
else (`scripts/test_coff.py`). `ssm image` then compares every byte: the headers, the Rich header, the section table,
each section and the debug data after them, the imports per DLL (names and order), the thunk table, every symbol
of our map at the address `state/` gives the original's, and each function whose room differs:

    headers: 0 fields differ besides the stamped ones (0 stamped fields differ: none); DOS stub and Rich header equal
    imports MFC42D.DLL   233 names (original 233): order equal          (and MSVCRTD, KERNEL32, USER32, GDI32)
    incremental-link thunks: 288 (original 288), 288 at the original's place, first at 0x00401005 (original 0x00401005)
    layout .text   1822 of 1822 symbols at the original's address; 1 runs of one distance:
    layout .rdata  379 of 379 symbols at the original's address; 1 runs of one distance:
    layout .data   177 of 177 symbols at the original's address; 1 runs of one distance:
    rooms: 0 functions whose room (to the next function of their object) differs from the original's
    file: identical (634939 bytes, sha256 dee13ffe25a0d4a1b16bfd7861507cd9359c7dbc9e87bceab049b8a30522d2fd)

**The project and its history** (`ssm/msproj.py`, `msvc.project` in the build's entry; `reference/MSLINK.md`). An
incrementally linked image keeps the rooms its last FULL link gave each function (a quarter more than its size,
to 16), and four of matilda2's (`gfxPreviewWind::Refresh`, `CMatilda2Dlg::OnEditasTexture` and
`OnDblclkMaterialList`, `MaterialListEdit::szNameOfMaterial`) are those of sizes 10 to 13 bytes smaller: the
original is a relink (its debug directory says the full link was at 22:52:59, its COFF header 23:05:36). So the
build compiles Matilda's sixteen files as Developer Studio did, one after another with one automatic precompiled
header (`/YX"stdafx.h"`, `Obj\matilda2.pch`), in two builds: the first with `src/tools/Matilda/earlier/`'s three
files as the text was then (the final text without the test of `obj` before `obj->resource` at the four
calls of `ResourceManager::load`, as the studio's May 1998 build of matilda2 has them; its README says what
bounds it, rooms and the end of `.text`, and that any text of the class gives the same image), the second the three real files alone, as the image's
`__FILE__` strings say (under `/ZI` a file that made the header has its name in lower case, one that used it as
given: seven and six, which only this order gives). `ssm link` links the first build's objects in full, then puts
the second's over them, each with a file time two seconds later (LINK.EXE relinks an object only when its file
time and its COFF stamp both changed), and links again; the scan judges the last build's objects, and `ssm try`
compiles a variant with the header its file used. With g_font.cpp's `.bss` (above) the linked file is the
original's byte for byte.

## Zed

`Zed.exe` (1,933,364 bytes), the studio's interior editor (its classes are THRED's, `CTHREDDoc`), is MFC and
Visual C++ 6.0 as well, a debug build, incrementally linked: `--build zed`, judged and linked as matilda2 is:

    bin/ssm --build zed scan --check       # functions: 4878 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build zed link               # history: 2 links ..; stamp: 5 fields, 20 bytes ..; and 2 compile-time literals ..
    bin/ssm --build zed image              # file: identical (1933364 bytes, sha256 21f3f277...476e)

Its own files are `src/tools/Zed`, `<tribes>`'s `darkstar/Tools/zed` (flat, as the binary's `D:\darkstar\Tools\zed\X.cpp`
names them) taken to the binary's revision in eight places (`reference/tools/README.md`, "Zed"); six files of it the build
does not compile (`Gfxwin.cpp`, `LightDialog.cpp`, `StaircaseDialog.cpp`, `P_EDGE.CPP`, the two `ts_pointarray`
copies: nothing of them is in the binary). The engine is `src/darkstar`, the libraries' files the binary links
(Core, Dgfx, Interior's lighting, `m_euler.cpp`, Ts3, and the assembler modules), with `<tribes>`'s `Thred.mak` flags: `/GB /Zp4 /MDd /W3 /GR
/GX /ZI /Od` and its defines (`GRIDTOOL`, `DEBUG`, `COREAPI=__cdecl`, ..) for every file. Two things the build
needs that matilda2 does not:

- the precompiled header (`msvc.pch` in the build's entry: `create` the file compiled `/Yc`, `header`, `dirs`):
  every file of `tools/Zed` that includes `stdafx.h` is compiled `/Yu` with the header `StdAfx.cpp` made, as the
  project did. It is not only speed: under `/ZI` cl writes `__FILE__` in lower case unless the file uses a
  precompiled header, and Zed's `THIS_FILE` strings keep the case cl was given (`D:\darkstar\Tools\zed\ChildFrm.cpp`);
  without it 185 functions fewer match;
- `msvc.file_flags` (a file's own flags in place of the build's): `Matcanvs.cpp` and `MaterialProperties.cpp` are
  compiled without `/DDEBUG` (their copies of the engine's inlines have no `AssertFatal`), and so is the
  precompiled header they use, made once per set of flags (one made with `/DDEBUG` defines `DEBUG` in every file
  that uses it, whatever that file's command line says).

`itrbasiclighting.cpp`'s `.bss` (a function-static `StateLightMap`'s guard byte, which Zed's binary has 8 bytes
after `line`) is the original's through a STAND-IN: two static data members more in `ITRCollision`
(`src/darkstar`'s `itrcollision.h`, declared and never defined) move the guard's name counter where the
original's layout asks (`reference/MSLINK.md`, section 6; which two the studio had is not known). The `.text`
line, `.text: 993187 of 1520768 bytes are ours (65.31%)`, leaves the incremental-link thunks and the section's 503,040 bytes of zero fill.

Linked (`Tools\zed`, `Debug\Zed.exe`, `Thred.mak`'s libraries `dmcore dmgfx dmgfxio dmml dmts3` and the
Interior make file's `dmitr` and `dmzeditr`), every function and every datum of our map is at the original's
address (`layout .text 4549 of 4549`, `.rdata 1363 of 1363`, `.data 371 of 371`), `.text`, `.data`,
`.rsrc` (THRED.rc as the binary's revision has it) and `.rdata` are the original's byte for byte, and the Rich header
and the 1966 thunks and every DLL's import order (`ssm/mscrt.py`) are the original's. The `.textbss` reserve
(`.text`'s VirtualSize) is the original's through a link history with a STAND-IN: the original is a relink 41
seconds after its full link, whose sum (half of it is the reserve) was 0x277 to 0x476 bytes smaller, and the image
allows only one kind of difference there: fewer duplicate COMDAT copies, which the link discards and the sum
counts at their own size. `THRED.cpp`, the one file the image names as compiled after the full link (its about
box's `__TIME__`), cannot account for it alone (83 bytes of copies). `ssm.json`'s `link.history` (`ssm/mslink.py`,
`earlier_objects`) links in full with `THRED.cpp` and `THREDView.cpp` compiled again, the latter from
`src/tools/Zed/earlier/THREDView.cpp` (`DrawSolid` calling the engine's `addPoints( 1, &in_point )` where the
final text calls the inline `addPoint`, nine discarded copies fewer), then relinks the final two incrementally. Which
other file changed and how is not known: of every one-function, one-inline change of one file, this is the only
one that fits the sum and the room (`src/tools/Zed/earlier/README.md`; `reference/MSLINK.md` section 7;
`reference/mslink/probes.py sum zed` lists each object's discarded copies and the sum without them).

## What stands in for unknown text

Everywhere in the tree something gives the original's bytes without being known to be the studio's own text or
setting. Each is listed here with what the bytes or the data fix (EVIDENCE) and what we chose (INVENTED), so a
reader does not take a name, a wording or a header for the studio's. Anything not listed is either the studio's
text (`<tribes>`'s, taken back to the binary's revision where the bytes say so) or was matched from the bytes
alone and written in the studio's style.

| Build | Where | What it is | Evidence | Invented | Argued in |
|---|---|---|---|---|---|
| picanew | `studio.borland` in `ssm.json`, `C:\Apps\Borland\CBuilder3` | the directory the studio's 5.3 compiler was installed in, which sets bcc32's heap history and so six frame alignments in libpng | its length, 25 characters (the `INCLUDE` path of 33): all six records come out at it and at no other length from 4 to 200 | the name; any directory of 25 characters gives the same file | README.md, "The studio's debug builds"; `reference/BCC32-53-FRAMES.md` |
| matilda2 | `src/tools/Matilda/earlier/` (`gfxPreviewWind.cpp`, `matilda2Dlg.cpp`, `Mledit.cpp`) | the text of three files at the last full link, thirteen minutes before the last build | the four `obj &&` / `!obj ||` tests are absent in the May 1998 build of the same program, which calls `ResourceManager::load` at the same four places; the rooms and the end of `.text` fix sizes to bands | any text of the same sections and sizes would do; the tests' removal is the smallest natural one; whether anything else changed since May 1998 | `src/tools/Matilda/earlier/README.md`; `reference/MSLINK.md` sections 1 to 4 |
| matilda2 | `src/1999-02_matilda2`, `Dgfx/inc/g_bitmap.h` | `GFXBitmap::sm_driverSequenceNumber`, a static data member declared and defined nowhere | the count: one more such declaration (or 3, 6, 7, 9, 12, 13) puts `g_font.cpp`'s `.bss` at the original's offsets; Zed, compiling the same unit, asks for none | the member's name, and the choice of header and class | `src/darkstar/README.md`, "Its child"; `reference/MSLINK.md` section 6 |
| zed | `src/darkstar/Interior/inc/itrcollision.h` | `ITRCollision::nodeCount` and `nodeMax`, static data members declared after `polyBSP` and defined nowhere | the count, two: it moves a function static's guard name counter so `itrbasiclighting.cpp`'s `.bss` is the original's | the names and the header (`tplane.h` works too; `itrlighting.h` costs two rows) | `src/darkstar/README.md`; `reference/MSLINK.md` section 6 |
| vmerge | `src/1998-05_vmerge/Core/code/bitstream.cpp`, `Core/inc/bitstream.h` | February 1998's `BitStream::writeString` and `readString`, standing for May's member that stood between `base.obj` and `blkstrm.obj`; a hand line in `link.order` | the member's place and that its link keeps only the two `StreamIO` inline copies; the first alpha's code matches byte for byte (February) | whether May's file had more than February's; the text is February's | `reference/tools/README.md`, "The debug builds" (VMerge) |
| vmerge | `Core/code/resManager.cpp`, `Core/inc/resManager.h` (discarded functions) | the first alpha's resource manager, 45 functions | byte for byte in the alpha, and VMerge's `_DATA` (asserts' strings, the 21 `tVector.h` strings) to the byte | `MaxVolumeListEntries` (20, February's; July's is 100); which of five July-changed functions had changed by May; the asserts' conditions; names no string gives; which function had the "pending" assert; `add`'s test under `#ifdef DEBUG` | `reference/tools/README.md`, "The alphas" |
| vmerge | `Core/code/tagDictionary.cpp` (discarded functions and the rest) | the first alpha's `TagDictionary`, 28 functions | byte for byte in the alpha (asserts out) and VMerge's data | May against February where the data does not tell | `reference/tools/README.md`, "The alphas" |
| vmerge | `Dgfx/code/gfxRes.cpp` | `GFXBitmap::load( stream, 0 )` and the rest of the file, written from the binary | the functions the link keeps are the original's byte for byte; no palette in May 1998 | the functions the link discards (there for the strings and order `_DATA` shows) | `reference/tools/README.md`, "The debug builds" (VMerge) |
| 1002 | `SimGui::ScrollCtrl::read` (`game/code/`, 1.002's copy) | `BYTE temp; sio.read( (bool *) &temp );` for the fifth flag, which 1.002's class has no member for | a stack home for the flag whose store is kept (a `bool` local's is dropped) | the form: `UInt8`, a one-element array, a one-member struct or `volatile` also keep it; the name | `rounds/build-1002.md`, "The last two" |
| 1002 | `SimGui::HudMtrWeapDisplay::onPreRender` | `baseline` and `headerGap` declared and never read | the optimizer's 32-slot list: without them `m_extraCount` is read from memory again | the names, taken from `onRender`'s | `rounds/build-1002.md`, "The last two" |
| 1000 | `engine/common/Sim/Code/simVolumetric.cpp` (1.000's copy) | three explicit instantiations, `template class Vector<Box2F>;`, `Vector<SimCanvas*>`, `Vector<Point3F>`, before the drawing code | the same `home()` gap as 1.002's and 1.003's (simVolumetric's five frames); they give 1.000's, as ten stand-in members more in `bitstream.h` would | the form and the place: what 1.000's text had there is not known | `rounds/build-1000.md`, "What the 1.000 bytes showed" |
| demo | `game/code/ssHercPlugin.cpp` (the demo's copy), `HercPlugin::consoleCallback` | `Int32 lines = 1;` at the top, never read | one register candidate more than the text without `dataDump` (`alloc --rewrite pad@30` gives the original; a dead definition emits no code and pushes one temporary below the cut of 31); no weight-only rewrite gives it (`alloc --source`) | which local: any dead int, pointer or bool there gives it; the name is `dataDump`'s line counter | `rounds/build-demo.md`, "The two stand-ins in C++" |
| demo | `game/code/dlgOptions.cpp` (the demo's copy), `OptionsDelegate::onMessage` | `case IDOPT_TAB_CHAT: { DWORD panel = IDOPT_PNL_CHAT; } break;` | the original has an arm of its own for the chat tab that does nothing but jump out (its jump table keeps the case); an empty `case X: break;` shares the break and leaves no arm | the form: a declaring block that emits nothing is the one found; the studio's text (likely the panel's call taken out) is not known | `rounds/build-demo.md`, "The two stand-ins in C++" |
| demo | `darkstar/Dgfx/code/b_blit.asm`, `p_rastdc.asm` (the demo's copies of the mount's) | `jnz short @@byte_loop`, `jl short @@setupLoopStart` | each is a backward jump of exactly -128 bytes, short (2 bytes) in the demo and near (6) from Turbo Assembler 5.2 as the source is, under every `/m` setting and from C++Builder 3's TASM32 as well | not text: the demo's assembler (an older TASM, by the encoding) chose short by itself; `short` stands for that | `rounds/build-demo.md`, "The assembler" |
| 1002, 1003 | `Core/inc/bitstream.h` (1.002's copy one member, 1.003's two) | stand-in members (`hasError` and another) that shift a type record's gap | `home()` aligns a class home under 4 bytes by a byte of the type record, a compiler-state value moved by any earlier declaration: 0x30 in 1.002, 0x70 in 1.003 for simVolumetric's five frames | which members the studio had; no source form gives the gap | `rounds/build-1002.md`; HANDOFF.md, "1.002's last two" |
| zedbuild, zedlight | `stamp:` line, "compiler operands" | a `push imm32` bcc32 5.3 never sets (its process's heap address) in `_vector_new_ldtc_` calls | the shape is found in our objects and paired at the original's address; the runtime reads the value only in a handler that does not run | not source: the stamp writes the original's value (2 operands in zedBuild, 6 in zedLight); the judge compares them as wild | `reference/LINK.md`, "Compiler operands"; "zedShape, zedBuild and zedLight" |
| zed | `src/tools/Zed/earlier/THREDView.cpp`, `link.history` in `ssm.json` | the text of `THREDView.cpp` at the last full link, 41 seconds before the last: `DrawSolid` calling `addPoints( 1, &in_point )`, not the inline `addPoint` | the `.textbss` reserve fixes the full link's sum (0x277..0x476 bytes fewer discarded copies); `THRED.cpp`'s `__TIME__` says it was compiled again, and it cannot account for the sum alone | the file and the change: no evidence beyond the sum and the room; chosen as the one change of its shape (one function of one file not yet calling one inline) that fits, of every such pair in Zed's 57 objects; the wording (any `DrawSolid` of 795..807 bytes without `addPoint`) | `src/tools/Zed/earlier/README.md`; `reference/MSLINK.md` section 7 |

## Commands

    bin/ssm scan                       # build everything, verify, write state/  (~60 s cold, ~25 s warm)
    bin/ssm scan --check               # the same without writing state/
    bin/ssm next -n 20                 # what is open
    bin/ssm tu FILE                    # one file: verdict per function  (~1 s)
    bin/ssm diff FILE NAME             # original vs ours, by instruction
    bin/ssm target 0xVA [bytes]        # the original's code at an address
    bin/ssm data 0xVA [bytes]          # the original's data at an address
    bin/ssm link [--out DIR]           # link the executable  (~12 s)
    bin/ssm image [EXE]                # the linked executable beside the original, every byte  (~45 s)
    bin/ssm stop                       # stop the background wineservers
    bin/ssm versions [A B [PATH..]]    # the sources' versions, and what one changed from another
    bin/ssm --build 1004 CMD ...       # any command against the 1.004 build
    bin/ssm --build NAME CMD ...       # any command against another build: 1002, 1000, demo, mstrsvr, remapart,
                                       # remapskins, extract, vtlist, vt, infinitespawn, babuild, zedshape,
                                       # zedbuild, zedlight, launch, textable, mpmerger, vmerge, picanew,
                                       # matilda2, zed (ssm.json's `builds`)

`reference/COMMANDS.md` lists every command and option (`try`, `live`, `alloc`, `similar`, `outline`,
`move`, `sweep`, ...).

## What it needs

The original executable is in this repository (`reference/exe/`, with every other released
version); the rest is not ("Setup" above says where to get it). Paths are set in `ssm.json`, which
names that executable and ships with `/path/to/...` placeholders for the rest: replace them with yours. The documents write locations outside the repository as
placeholders too: `<game>` is the directory of an installed copy of the game (`Starsiege.exe`,
`TexTable.exe`; `scripts/run_exe.py` runs the built executable in a copy of it), `<bc5>` and `<tasm>` Borland C++ 5.02's and Turbo Assembler's directories,
`<bcb3>` C++Builder 3's
(Borland C++ 5.3: `BIN`, `LIB` and `INCLUDE` as its CD's `IMAGE/BORLAND/CBUILDER` has them), `<vc6>` Visual C++
6.0's (`VC98/` and `MSDEV98/` as the Visual Studio 6.0 CD has them), `<masm>` MASM 6.11d's (`BIN/ML.EXE`,
`BIN/ML.ERR`), `<wine-prefix>` the wine prefix, `<kuna>` a checkout of [kuna](https://github.com/leechristensen/kuna)
(below), `<tribes>` the source of the studio's
next game (`darkstar/`, `program/code/`), `<starsiege-rebuild>` the earlier attempt's checkout (its
`tools/` has the Ghidra and tag helpers), `<ghidra-project>` the Ghidra project, `<borland-reborn>`
the Borland code generator's source, and `<borlandunmangler>` a checkout of
[borlandunmangler](https://github.com/leechristensen/borlandunmangler), the Borland name unmangler
(reference only: ssm does not run it; kuna's build pulls it in).

| what | `ssm.json` key | where |
|---|---|---|
| the original executable (sha256 `7dde1c9c...c185b`, 3,545,600 bytes) | `exe` | `reference/exe/Starsiege_1003_ssp.exe` |
| Borland C++ 5.02 (`BIN/bcc32.exe`, `LIB/cw32mt.lib`, `INCLUDE/`) | `bc` | `<bc5>`: tribes-build-image's `BC5/` |
| an initialised wine prefix to copy registry files from (read only) | `wine_template` | `<wine-prefix>` |
| Turbo Assembler 5.2 (`BIN/TASM32.EXE`), for `ssm link` only | `tasm` (default: `TASM` beside `bc`) | `<tasm>`: tribes-build-image's `TASM/` |
| wine, `objdump` (binutils), Python 3 (standard library only) | - | wine 8.0, binutils 2.40, Python 3.12 |
| C++Builder 3's Borland C++ 5.3 (`BIN/BCC32.EXE`, `LIB/CW32MT.LIB`, `INCLUDE/`), for the 5.3 tool builds only (a build's `"compiler": "bcb3"`) | `bcb3` | `<bcb3>`: your own copy ("Other compilers") |
| Microsoft Visual C++ 6.0 (`VC98/BIN/CL.EXE`, `VC98/LIB`, `VC98/MFC`, `VC98/INCLUDE`, `MSDEV98/BIN`), for `--build matilda2` and `zed` only (`"compiler": "vc6"`) | `vc6` | `<vc6>`: your own copy |
| MASM 6.11d (`BIN/ML.EXE`, `BIN/ML.ERR`), for `--build matilda2` and `zed`'s assembly sources | `masm` | `<masm>`: your own copy |
| [kuna](https://github.com/leechristensen/kuna) (`kuna signatures`, branch `borland-const-pools`), for `--flow` only | `kuna` | `<kuna>/decompiler/target/release/kuna` |

**kuna.** Only `--flow` (`ssm diff --flow`, `ssm next --flow`, `ssm similar --by flow`) needs it; ssm
runs it itself, so nothing else calls it, and without the `kuna` key those commands say so and the rest
works. Build it from source on the `borland-const-pools` branch: kuna's release binaries and install
script are upstream's, which has no `kuna signatures` and no Borland prototypes. It needs a Rust
toolchain and fetches [borlandunmangler](https://github.com/leechristensen/borlandunmangler) (pinned
in `decompiler/crates/kuna-cli/Cargo.toml`):

    git clone -b borland-const-pools https://github.com/leechristensen/kuna <kuna>
    cd <kuna>
    make                                   # the binaries and the SLEIGH specs
    cd decompiler && cargo build --release -p kuna-cli --features embed-specs

then set `kuna` in `ssm.json` to `<kuna>/decompiler/target/release/kuna`.

`ghidra_functions.txt` (the original's function starts, `functions` in `ssm.json`) is in the
repository; without it `scan` still works and marks fewer functions `EXTRA`.

**The build tools' hashes.** The result is byte-exact only with these exact tools, so check yours
first. These are the files the build runs or links, with their SHA-256 (measured 2026-12-10). Under the `bc` directory (the tree is mapped into the wine prefix as `C:\BC5`):

    69c0ac63d34cdf9c73566d81e92189c68ca17923bd890197c8a80bdd7b6f197f  BIN/bcc32.exe       the compiler (700,416 bytes)
    bc21abbfcba3a2e40986eded1d838a399faa34341c9db2ec59d118f27c2a67fb  BIN/cpp32.exe       its preprocessor (`ssm data --why` only)
    9b0556fc500618edb3cf8c5d5358211195556b5d0219d3579df9548631d42216  BIN/BCC32.CFG       two lines: -IC:\BC5\INCLUDE, -LC:\BC5\LIB
    d4e397072feca8db7cd90fd4179452b01925f7c224f97ffdbb889cda1e20511f  BIN/ilink32.exe     the linker (233,472 bytes)
    71647c96fd462206239267a843f714cb3053dae3133ec3c8ca99c9c7565c7680  BIN/rlink32.dll     the linker's resource binder
    f6fadbb160018e07c2e1d8a42b2f9976dc37e775cbe16ed29d81cb64ec8fc940  BIN/brcc32.exe      the resource compiler
    0314cede0e92ff87461f6212a975f344750846252900788ed729a0aeec71feae  BIN/rw32core.dll    brcc32 loads it
    bbd45df30531b0ca0d43f6123dbe2f44b6e1f84e8b6295eb9717da9a76a48304  BIN/cw3220mt.dll    brcc32 loads it
    92db24c843f09bc02dd9b5dce2be7798393088ba2cb16ee4a40fdf648c3681fc  LIB/c0w32.obj       the startup object, linked first
    52e8e79adb7076d5a740225b2fc1ac947102556705c56ab94104248527404a8b  LIB/cw32mt.lib      the runtime library
    4450063685ac8df621cb913cecc9ebed1f12fc33d68a490ba3c92cfdadaa61ff  LIB/import32.lib    the import library
    ecec6c8579417911f3c54f2250ebbb7c4882ca6dca2934192fc809f44c382800  LIB/c0x32.obj       the master server's startup object (measured 2026-12-15, as the next)
    f288358264b62ef9c7903cb154fc29e1219ac18c68fe94d913c77790b4611911  LIB/cw32mti.lib     the master server's runtime: the DLL's import library

under the `tasm` directory:

    efcd055cddf59043de396f6be7880713bd68077c9782ca8acd732f9731959f99  BIN/TASM32.EXE      the assembler (188,416 bytes)

and the compiler's headers, `INCLUDE/` under `bc`, 1037 files, as one digest over every file's hash
and path:

    cd <bc>; find INCLUDE -type f | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum
    548a67d6a574da59ace8af9a12f5c9096cc03b0cd75f5e2de7c26f10b628ff06  -

The volume tools' builds, under the `bcb3` directory (measured 2026-12-16; no `BIN/BCC32.CFG`, "The volume
tools"):

    d0a4999ac473be77e454626c2653463c1269bfe1556a4019e0ad55eea6d37e60  BIN/BCC32.EXE       Borland C++ 5.3 (745,472 bytes)
    1036d07fc7444551ba931c48f3266b746484421629be1bc73bf02684532ab06c  BIN/ILINK32.EXE     Turbo Incremental Link 3.0 (269,312 bytes)
    b0f84d13ba8e059741835506bb854d0004f1907197d429ac6928d338c8dce927  BIN/ILINK32.DLL     the linker loads it
    dfd0e573e4669d45c0f09fbf5c6a05f46bbededda405f2ad0590c878686f3a0f  LIB/C0X32.OBJ       the startup object, linked first
    58d2ba6263a5199a3896bfc738a5879c47cdfde71fdbb865516010be0fad3e59  LIB/CW32MT.LIB      the runtime library
    b5b683d3229d46114b33c7d6929bb92fcefd125ae77e9773f40362ee78315182  LIB/IMPORT32.LIB    the import library

and its `INCLUDE/`, 1189 files, digested as BC5's above:

    a97647d1edcd8ec8fe804f1b0400893100a86b4a8978b66aa4d8812b1dc50cc6  -

`--build matilda2` and `zed`'s compiler, under the `vc6` directory (the tree's `SHA256SUMS`):

    d9220fdfaf355c81f26e7b03c5dc628ec72ff81c99dc38ed98b1ad4bdbbb309c  VC98/BIN/CL.EXE     cl 12.00.8168
    ee14a2603a1339f95db2e396751f7e51b50e421731229fb2416a01f974689d80  VC98/BIN/C1.DLL     the C front end
    4095e9e8de5ac4b13dbfe310abb8de711475b1a92c5f94375919947937f3237e  VC98/BIN/C1XX.DLL   the C++ front end
    45187b0b6288240f73272a7c61e6329c50048a76e57db3bb87b6f0229e09e27d  VC98/BIN/C2.DLL     the code generator
    08d3a4c9701c8f6c871b2c48bd74d07422aa1f86e5d9a4ddb2c9bd6a88b857e7  VC98/BIN/LINK.EXE   link 6.00.8168 (`ssm link`)
    35aa049482a40f3ce04028200151cd6f1d417dc50de6bc7951e310654f167df9  VC98/BIN/LIB.EXE    the librarian (runs LINK /lib)
    5e8377423582f57a94432209405fc3a96615e1799cbfab62787bed6ff40f8fe5  VC98/BIN/CVTRES.EXE the .res converter LINK runs
    582d0e68739b1128199d0ffc12eb62f48a17a3216a791fd6be948ff9e2eb2ffa  MSDEV98/BIN/RC.EXE  the resource compiler
    5932342fc326b056988cebc710b414592b81c9ba18b9ae247b838a6021f2e434  MSDEV98/BIN/RCDLL.DLL  RC.EXE loads it
    7c90b80d42914562332e28c253415e72a80c6651003d08a9ffdc4ba6e27fc37c  MSDEV98/BIN/MSPDB60.DLL the PDB writer

and the assembler, under the `masm` directory: MASM 6.11d (banner "Version 6.11d", copyright 1981-1995), as the
Windows 98 DDK has it (`BIN_WIN98_ML.EXE` and `BIN_WIN98_ML.ERR` as `BIN/ML.EXE` and `BIN/ML.ERR`). Not
6.11 (`en_masm611`'s `ML.EXE`, sha256 `94595b9c...ce2f`, 388,608 bytes), whose objects differ in section
alignment and in the externals they list ("matilda2", "The link"):

    33455c7e38348ffda7b73eb66b818f0c00e5d8d52f08eae665616e3a5c9c9b8b  BIN/ML.EXE          ML 6.11d (388,096 bytes)
    6d8ca8b5e41c601531639814bf8fa3b6c7db289c83bcfeee5c9fdab79905431f  BIN/ML.ERR          its messages

To check: `cd <bc>; sha256sum BIN/bcc32.exe BIN/ilink32.exe ..` and compare, or paste the lines'
first two columns into a file and run `sha256sum -c` on it there. The original executable's is
`7dde1c9cfbdd71839d2b2fdd689b93c01fd8b1ce988c11a837f71ed33a6c185b`. wine, objdump and Python only run
and read these; their versions (wine 8.0, binutils 2.40, Python 3.12) do not enter the bytes.

`ssm` never writes to any of them. Its own scratch (private wine prefixes, the object cache) lives
in `/dev/shm/ssm-<uid>/<checkout>` (one directory per checkout, so worktrees do not collide) and
can be deleted at any time; the next `scan` rebuilds it. The cache is keyed by file content, and a
new git worktree starts from a copy of the main checkout's objects, so its first scan is a warm one.

**Flags for one file (`file_flags` in `ssm.json`).** `"file_flags": {"engine/Dgfx/code/glLoader.cpp":
"-DSTARSIEGE_DYNAMIX"}` (paths under `src`) adds flags after `flags` for those files only; only their
objects' cache keys change. It is how the Dynamix build differs from the target
(`scripts/ssm_config.py` writes both configs; `reference/exe/README.md`), so one object cache serves
both.

**Files compiled after another (`after` in `ssm.json`).** One file (`ssActiveArray.cpp`) is compiled in one bcc32 run after
another (`ssGuiChatController.cpp`), as the studio's make batch did, because bcc32's scheduler carries state from one file to
the next (`reference/BCC32-ALLOCATOR.md`, "The `after` key"). Workers do not add pairs.

## Layout

    bin/ssm        launcher
    ssm/           the tool (about 4,500 lines of Python, no dependencies)
      pe.py          the original image by address, and its relocation sites
      omf.py         Borland object/library reader: sections, symbols, fixups, line and debug records
      coff.py        Microsoft COFF object/library reader into omf's model (COMDATs, funclets, weak externals,
                     absolute symbols, short import members, OLDNAMES aliases)
      msvc.py        the cl driver for a `"toolchain": "msvc"` build: C:\VC6, the studio's D:\darkstar, names, groups,
                     the precompiled header (`pch`), a file's own flags (`file_flags`)
      match.py       units, content search, the resolver (addresses and verdicts), source markers
      scan.py        parallel load + search over many objects
      bcc.py         compile driver: private RAM wine prefixes, object cache, the debug twin, precompiled headers
                     for variants, lanes (concurrent searches in one checkout: SSM_LANE, else claimed), the files compiled
                     after a predecessor in one run (`after`: chain, command)
      after.py       `ssm after FILE PRED`: a file judged alone and after a predecessor, the evidence rule
      asm.py         instruction diffs with references shown by name; layout-blind and per-arm comparison
      trial.py       `ssm try`: variants of a function compiled from copies, in a pool of processes (one wine
                     prefix each), once per distinct text, scored once per distinct output, cached across runs
      search.py      `ssm try --shapes --climb`: seeds, lazy steps in the learned kind order with the differing
                     lines first, walks, occupancy, bounds, the minimal chain (reference/shapes/kinds.tsv)
      classify.py    `ssm diff --class`, `ssm next --classes`: walls, effective match, computations, jump tables
      flow.py        `--flow`: ours linked at the original's address into a scratch copy of the image, both sides
                     signed by `kuna signatures --symbols` (every address of state/ with its linker name, and the
                     return, `this` and parameter list of ours from the objects' -v records), the feature multisets
                     compared and put in words; `similar --by flow`
      shapes.py      `ssm try --shapes`: one function's statements and blocks, and the meaning-preserving
                     rewrites of them (refused, and counted, where the meaning could change)
      similar.py     `ssm similar`: the matched functions' original code, normalised and indexed by runs (cached
                     under state/functions.tsv's content), ranked against an open function's; shared runs
      alloc.py       `ssm alloc`: bcc32 run under `winedbg --gdb`, the allocator's table dumped at its breakpoints,
                     and rewritten in memory for --solve; --scratch: the scratch-register picker's requests and
                     code buffer; --frame: home() and the expression temporaries (reference/BCC32-ALLOCATOR.md);
                     never used by the scan or gate
      live.py        `ssm live`: bcc32 -S's register occupants per statement, its symbol records (stack homes,
                     arrival registers), the model's weights, the original's registers beside ours
      units.py       `ssm outline`, `map`, `move`: a file's top-level items, a range of the image by file,
                     moving whole functions between files
      why.py         `ssm data FILE --why`: each _DATA item's origin (cpp32's line-marked output) beside the original's
      xref.py        who refers to whom across the cached objects: which seeds a file checked alone may trust
      link.py        `ssm link`: TASM32 for the .asm sources, link.order, staging, ilink32, its log and map
      stamp.py       the post-link stamp: the fields ilink32 fills with the time or buffer contents, set to the original's
      image.py       `ssm image`: a linked PE beside the original
      imgdata.py     its data segments: what each module lays out, where the original has it, the accounts
      cli.py         the commands
      config.py      ssm.json (or the config SSM_CONFIG names); a build's compiler tree (`compiler`), `cfg.tree()` for its
                     files whatever their case; `file_flags`, a file's own flags (the Dynamix variant)
      versions.py    the sources' versions: the chain of parents, the merged view a build compiles (and its mounts,
                     `tools/`), a user's path to the file the build uses (`cfg.real`, `versions.locate`, `moved`)
      vdiff.py       `ssm versions`: the versions as a tree, and a diff of two merged trees (pads and markers left out)
    Dockerfile, .github/workflows/build.yml   the container and CI ("Setup")
    ssm.json       paths, the mounts (`mounts`: src/tools as the view's tools/), include order, compiler flags, libraries, the files compiled after a predecessor (`after`),
                   the builds (`builds`: 1004, 1002, 1000, demo, mstrsvr, extract, vtlist, vt, remapart, infinitespawn, babuild,
                   zedshape, zedbuild, zedlight, launch, matilda2, zed), a build's link (`link`), its
                   compiler tree (`compiler`: `bcb3`) and its sources (`"sources": "order"`: its link order's)
    link.order     the original's module order for `ssm link` (`ssm link --derive-order` rewrites it from state/)
    builds/NAME/   another build's own state/ and link.order (`ssm.json`'s `builds`; `bin/ssm --build NAME`)
    src/           the reimplementation, one directory per version ("Versions"): 1999-08_1.004/ (the base:
                   engine/, game/), 1999-06_1.003/ (the files 1.003 differs in), 1999-04_1.002/ (the files
                   1.002 differs in from 1.003), 1999-02_1.000/ (the files
                   1.000 differs in from 1.002), 1999-03_demo/ (the files the demo
                   differs in from 1.000), 1999-02_remapart/ (RemapArt's
                   older engine), darkstar/ (the engine's Tribes branch, a base of its own: the zed tools',
                   mpMerger's and matilda2's, and every build's assembler sources, mounted as darkstar/
                   in the others' views; its README.md lists what differs from <tribes>'s), each with its
                   version.json; tools/ (the tools' own files, in no version)
    state/         written by `ssm scan`; never edited by hand
      functions.tsv  address, status, size, module, symbol[, why EXTRA or what is known of a LOST one] -- one row per function, keyed by address
      symbols.tsv    address, symbol -- every symbol address the matched code agrees on
      gaps.tsv       address, length -- ranges of .text no matched function covers
      data.tsv       base, size, file, segment -- where each file's data sits in the original, by its references
      progress.json  the totals
    lessons/       what workers found, by topic, keyed by what the diff shows (see AGENTS.md);
                   rules.tsv: the mechanical ones, as rewrites `ssm sweep` can try everywhere
    rounds/        the task note for a worker and the merge script (see HANDOFF.md, "How to run a round")
    scripts/       ssm_config.py, which writes a config per variant with this machine's paths;
                   checks (cross-validation against the old project, the mutation test, test_units.py
                   for outline/map/move, test_link.py for link/image, test_shapes.py for --shapes, test_sweep.py for the
                   search, the classifiers, the precompiled header and the scores),
                   trace.py, which measures how workers spent their tool calls, and shapes_all.py, which
                   runs `try --shapes --climb` over every DIFF function unattended into one TSV (several
                   at once, in class order, skipping functions whose scope is exhausted; each improved
                   function's minimal chain as a variants file `--apply min` writes), and solve_all.py, which
                   runs `alloc --solve --solve-budget` over every DIFF function into one TSV (the leads in words);
                   run_exe.py, which runs an image under wine in a private copy of the game through a scripted
                   scenario (a local server, the training mission, the client joined, the world rendered) and
                   compares two runs' console transcripts and screenshots (`setup`, `images`, `run`, `compare`)
    reference/     the originals (exe/, mstrsvr/, tools/), the versions' diffs (versions/), what was measured
                   about the compilers and linkers (BCC32-*.md, MSLINK.md, LINK.md, image/, alloc/), COMMANDS.md
    reference/shapes/  kinds.tsv: per-kind counts from every sweep, which order the search
      xval_269.tsv   every function the old table calls differing and ssm calls MATCH, explained

## The linked image

100% means the built and linked PE: `ssm link` links the objects the scan judged (with the assembled
sources, the prebuilt objects and the library members `link.order` names) in the original's module
order, then sets the time stamps and the bytes ilink32 leaves uninitialised to the original's ("the
stamp": each field found from our own file's structures, nothing else touched, so it hides no
difference). `ssm image` then compares every header field and byte with the original.
`reference/LINK.md` has the details: the stamp, the relocation table's order, where each function and
template instance sits inside a module, and what `ssm image` reports.

## Verdicts

- `MATCH`: every byte outside relocated operands equals the original, the relocated operands sit
  exactly on the original's relocation sites, each one points at the address its symbol has, and
  each string or initialised static of the file it refers to has the original's content. All of
  a function's operands into its file's data agree on where that data starts.
- `REF`: bytes agree, but a call or data reference goes somewhere else than the original's, or to
  data that is not the original's.
- `DIFF`: the address is known and the code there differs. The address comes from a marker, a
  matched caller, a matched neighbour, a differing caller whose call lines up with the original's,
  or (in `scan`) unmatched code that resembles the function.
- `LOST`: no address known. Nobody has located it yet; `//@ 0xVA` above the definition fixes that.
  `ssm next` says what is known: unmatched room where it would sit (likely real, look there), no
  room but still referred to, or nothing matched in its file.
- `EXTRA`: not in the original. The matched code around it leaves no room: its matched neighbours
  in the file sit back to back in the image, or the file's edge meets other matched code and
  nothing refers to the function. A whole file is `EXTRA` when nothing in it matches or has an
  address and none of its string literals occurs in the image; so is a member of a class whose
  type information our build emits and the image lacks, and a function whose room holds no
  original function without an address (`ghidra_functions.txt`). Remove it, or fold it into its
  callers. `ssm tu` sees one file, so it reports only the first kind; `scan` and `next` report all.
  `EXTRA` is evidence, not proof: check before deleting.
- `COPY` (in `state/` only): a `DIFF` or `REF` function at an address a different module
  `MATCH`es: a runtime library's member that our `src/` reimplements, or a stand-in file. Not
  open work and not counted in the totals; the scan prints how many there are. For one under
  `src/`, `ssm tu`, `diff` and `next` say "address already matched by <module>": delete it or fold it.
- `UNUSED` (a whole scan only): a virtual code segment (a template instance, an out-of-line copy of
  an inline, a `$vsn` thunk set) that nothing the link lays out refers to. ilink32 keeps a virtual
  segment only when a segment it lays out refers to it, and of several definitions only the first
  module's in `link.order` counts, so only that copy's references reach further; the roots are the
  non-virtual segments of the modules `link.order` names (`Resolver._linked_reach`, the rule
  `link.emitted` applies to a link and checks against its map). Borland emits every member of a class
  template whether it is called or not, and many have one body (every `Vector<T>::increment` is
  `inc; cmp; jle; call resize`), so their bytes occur in the original at another function's address:
  until 2026-12-09 67 such instances were REF at 0x00402800, `Vector<void*>::increment`'s. An UNUSED
  unit is not placed and says nothing; the row has no address, module `-`, and its last column says
  where its bytes occur and who MATCHes there. Listed only when its bytes occur in the original.
  Not open work, not counted in the totals; `scripts/test_link.py` checks that no UNUSED segment is
  in the link and that every segment the link lays out is judged. Of the copies of a virtual segment
  the link does lay out, a whole scan's row is the verdict of the copy linked (the first definition
  in link order, `Resolver.kept`), not the best of them: a library member's copy of an inline that
  our source replaces can MATCH where the linked one does not (`HazeTriCache::emitFan`, 1.004).

A whole scan judges what the link links: the sources' objects, the assembled objects `link.order` names
(`stdlib.asm`, `ts_fast.asm`, `mipBlit.asm`, `m_trig.asm`, `types.asm`, .., assembled when stale) and the
runtime library. A module of one code segment none of whose functions has an address is placed
where `link.order` puts it, after the module before it or before the one after it, where all its
functions' bytes are the original's (`Resolver._order_neighbours`: the runtime's CVTFAK.C, CVTFAKW.C,
TZDATA.C, _tzset.ASM, too short for the content search). A virtual code segment judged REF that
matched code refers to at another address where its bytes are and it MATCHes is there
(`Resolver._other_copy`: the image keeps two `$vsn` sets of one shape, `@SimGame@3$vsn` at
0x0059dcfc beside EarthSiegeGame's at 0x00403684).

The `.text` line counts the bytes the scan claims (`match.claimed`): the MATCH functions, a run of
fewer than four `nop`s between two claimed bytes (alignment), the import thunks with the two bytes
that end each DLL's group (stamped), and the zeros after the last thunk. `scripts/test_link.py`
checks that every claimed byte besides the functions is the original's in the linked image, taken
back by its module's distance, and that no byte of an open function is claimed: the percentage is
the share of `.text` that is the original's in the linked image, layout aside, and what is left
is the open functions (`state/gaps.tsv`). The `image` line, and `image` in `state/progress.json`,
is the last `ssm image` of the last `ssm link` when that link linked the very objects scanned
(`link.json` records each object's SHA-1): the bytes of `.text` and `.data` that differ at the
modules' original addresses with the open functions at their original size, and as linked, and the
whole file's differing bytes; otherwise the line says why it is not measured. `rounds/merge.sh`
links and measures before its scan.

`state/functions.tsv` is keyed by original address, so renaming or moving a function changes
nothing the gate sees. A function with no address (`LOST`, `EXTRA`) is keyed by module and symbol.
Several functions can share one address (a template instantiated for many types, a duplicate
body); the gate asks only that an address that was matched is still matched by something.
