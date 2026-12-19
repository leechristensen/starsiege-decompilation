# src/darkstar: the engine's Tribes branch

The studio's tools of early 1999 that link the engine were built from the branch that became Tribes, not from
Starsiege's: zedShape, zedBuild and zedLight (Borland C++ 5.3, March 2 1999), matilda2 (Visual C++ 6.0, Feb 23
1999) and Zed (Visual C++ 6.0). This directory is that engine, taken from `<tribes>/darkstar/` (the later text of the same branch) and
kept as its own tree: a version with no parent (`version.json`), so `diff -r` against `<tribes>/darkstar` shows
exactly what the bytes made different. No Starsiege file is read by a build of it. Every other Borland build
reads its assembler sources: the game's versions have none of the engine's `.asm` modules, so every build that
is not of this tree sees it, mounted, as `darkstar/` in its view and assembles the modules it links from here
(README.md, "Versions", "The engine's assembler sources").

What it holds, under `<tribes>`'s own directory names and spellings: the source directories of each engine
library those builds compile from or include, `Core/{code,inc}`, `Dgfx/{code,inc,glide}`, `Interior/{code,inc}`,
`Ml/{Code,Inc}`, `Ts3/{code,Inc}`, `console/{code,inc}`, and of `Terrain` the one file the game links from
it, `Terrain/Code/mipBlit.asm` (text only: `.cpp`, `.h`, `.asm`, `.inc`, the console's
`.l` and `.y`; no libraries, objects or binaries), each library's make file and `makes/BORLAND.MAK` and
`makes/MSVC.MAK`, where the builds' flags come from. Left out: `Interior/code/itrbuild.cpp`, `itrlight.cpp` and
`zedSParse.cpp`, the zed tools' own files, which are `src/tools/Zed*/code` (byte for byte `<tribes>`'s).

A build names it with `"version": "darkstar"` (matilda2 names its child, below); its view is this tree with `tools/` mounted beside it, so a module
is `Core/code/base`, `Ts3/code/ts_material`, and a file still compiles from its library directory as
`code\x.cpp`. matilda2's `msvc.drive` maps `D:\darkstar` to the view itself (`"root": ""`). The assembler
modules the zed tools link (`g_bm.asm`, `m_base.asm`, `m_dot.asm`, `m_matf.asm`) are this tree's, assembled by
Turbo Assembler 5.2 with BORLAND.MAK's flags (their link orders name `Dgfx/code/g_bm.asm`, ..); each object is
the studio's library member byte for byte in code, data and fixups, and so is every other module a build links
from here (`ts_fast.asm`, the Dgfx rasterisers, `types.asm`, `m_trig.asm`, `mipBlit.asm`). matilda2 and Zed
assemble this tree's `.asm` sources, unchanged, with MASM 6.11d, the studio's assembler: its objects are linked
as written (16-byte sections under `.486`, no external for an unused `EXTERNDEF`, neither of which 6.11 does).

## Files that differ from `<tribes>`'s

Each is `<tribes>`'s file with the least change the bytes ask for; the rest are `<tribes>`'s unchanged.

- `Core/code/PERSIST.CPP`, `Core/inc/PERSIST.H`: `AbstractClass::convertClassName` without `__cdecl`. The zed
  tools are compiled `-pr` (register calls), and with `<tribes>`'s `__cdecl` here and on `m_qsort` zedShape lost
  31 addresses (`m_qsort` and `VolumeStream::sortDictionary`, `convertClassName`'s neighbours in PERSIST.CPP, and
  every `TaggedClass` instance and static constructor laid out after them); without both, all of it matches.
- `Core/code/m_qsort.cpp`, `Core/inc/m_qsort.h`: `m_qsort` without `__cdecl` (above).
- `Interior/code/itrcollision.cpp`, `Interior/inc/itrcollision.h`: no `hitSolidNode` (the member, its three
  stores and the containment test after `polyBSP.box`; the box collide returns `collisionList->size() != 0`).
  zedLight's `ITRCollision` constructor, `collide`, `collideLine`, `pickSurface`, `findSurface` and
  `ITRPolyBSPClip::collide` lay out the class without it.
  And three blank lines fewer in `collide( const Box3F & )` (after its `AssertFatal`, after `radius = ..`, after
  `stepHeight = 0;`): Zed's `collideBox` passes its asserts on lines 778 and 795 where `<tribes>`'s text has them
  three lower. Which three lines above them the studio's text lacked is not known; zedLight, which compiles
  the file too, is its original byte for byte either way (checked: scan, link and image).
- `Ts3/code/ts_material.cpp`: `Material::write` writes the whole `fParams` and `MaterialList::version` returns 4
  (`<tribes>` writes the parameters less `fUseDefaultProps` and returns 3, "so old show tool can work"): zedLight's
  `Material::write` and `MaterialList::version`.
- `Ts3/code/ts_PointArray.cpp`: no `gPointArrayHack` (the two globals and their blank line at the top, the four
  tests in `drawPoly`). matilda2's asserts in the file pass lines 3 lower than `<tribes>`'s (94 for 97 .. 587 for
  590), and its `drawPoly` has none of the hack's code.
- `Dgfx/inc/g_surfac.h`: one blank line fewer (of the two after `getClientRect`'s declaration). matilda2's asserts
  in the header's inlines pass 241, 266, 272 and 283 where `<tribes>`'s text has them one line lower; the
  original's text had one line fewer somewhere above line 241, and which one is not known.
- `Interior/inc/itrcollision.h`: two static data members more in `ITRCollision`, `nodeCount` and `nodeMax`,
  declared after `polyBSP` and defined nowhere (a STAND-IN). What the bytes ask is the count, not these names:
  cl 12.00.8168 orders a unit's `.bss` by a hash of the decorated names, and a function static's guard,
  `?$S<n>`, carries a counter every static data member declared before it advances (`reference/MSLINK.md`,
  section 6). With two more before `itrbasiclighting.cpp`'s code, Zed's guard of `lightSurface`'s `map` sits
  after `line` and all of the unit's `.bss` is at the original's offsets (its 5 REF MATCH; tried in `tplane.h`
  as well, which works, and in `itrlighting.h`, which costs two of `itrlighting.cpp`'s). Why here: the header
  is one this branch already holds at an earlier revision for Zed (no `hitSolidNode`, above), no other unit
  the Microsoft builds compile changes with it, and the Borland builds do not see a declaration nothing
  defines. Which two the studio's April 1999 headers had is not known.

## Its child: `src/1999-02_matilda2`

matilda2 (Feb 23 1999) compiles `1999-02_matilda2`, a version whose parent is this tree, of one file:
`Dgfx/inc/g_bitmap.h` with one static data member more in `GFXBitmap`, `sm_driverSequenceNumber`, declared
where a blank line was (the asserts below keep their lines) and defined nowhere, as `currentDriverSeqCount`
already is in both revisions (a STAND-IN for the count: one more such declaration in `g_font.cpp`'s headers, or
3, 6, 7, 9, 12 or 13, puts its `.bss` at the original's offsets; matilda2's 3 REF MATCH and its image is the
original's byte for byte). It cannot be in this tree: Zed (April 8 1999) compiles `g_font.cpp` from the same
headers and its `getCharInfo` MATCHes with the count as it is here and is REF with one more, so the headers
differed between the two builds. `GFXBitmap` is the class of the chain that was changing then (its cache info
and sequence numbers are in this tree and not in `1998-11_picanew`).
