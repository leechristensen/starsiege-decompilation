# The studio's other programs

Programs Dynamix built besides the game and the master server, kept here unchanged as originals to
build byte for byte. None carries debug data (no debug directory, nothing after the last section; the
two Microsoft-built ones name a `.pdb` that was not distributed). Found 2026-12-15 and 2026-12-16.

| file | bytes | sha256 | compiler | from |
|---|---|---|---|---|
| `extract.exe` | 92,160 | `eb92982cd518768135e41ad57b11c404787e44fa7fb0e9075336e66ebc7bef76` | Borland C++ 5.3 | CD |
| `vt.exe` | 120,320 | `5c4b525ff16ef792ccde86c25125072587a61855ac99bc29f9dd20f7f4bf5b55` | Borland C++ 5.3 | CD |
| `vtList.exe` | 94,720 | `fdfe7b81fc40660ec09bf0949df19ee3a067eedbca0b474aaca338f4406ff7e8` | Borland C++ 5.3 | CD |
| `texTable.exe` | 125,952 | `daf7fa978139099258208d9b326072472936d2b90f67bcb5b15eedb08ae52bb7` | Borland C++ 5.3 | CD |
| `InfiniteSpawn.exe` | 64,512 | `0512672ffa1927bc19c043fc6046d83ff7aef1bfeefd6c2d50a55fd90c6b3b92` | Borland C++ 5.3 | CD |
| `Launch.exe` | 54,784 | `50f54c6f26de505995433ca18f7860088ef04426aebd51452a2370b0e7cef41f` | Borland C++ 5.3 | CD |
| `RemapArt.exe` | 125,952 | `6f84bc418a611f3943143cebe3c2ad8a0bf6ed00ccfefb280dd363487b4d626c` | Borland C++ 5.02 | CD |
| `RemapSkins.exe` | 82,432 | `faa8230787495db9cc906606959ed8bd59feecb5b82968d06be9a200c253a02b` | Borland C++ 5.02 | ATR 2 |
| `BaBuild.exe` | 82,944 | `25450738e21e689d49c114a08bc42b75e7f825d9a9ddeca327955c0367f389a9` | Borland C++ 5.3 | pack |
| `picaNew.exe` | 152,576 | `45e3bc3e68ae2a7d9c5cf94210cafcee4cf8ffd0f4938fcb0296949997de152a` | Borland C++ 5.3 | pack |
| `mpMerger.exe` | 281,600 | `64fe842eae98e432f2b765d7c89b912f4df17f760a6e764e4541fd21b342c065` | Borland C++ 5.3 | pack |
| `VMerge.exe` | 105,472 | `0c52c49e013ba46a8dbedc14876430fca561375b13c74d2f2c1bf67c097c039d` | Borland C++ 5.3 | pack |
| `zedBuild.exe` | 161,792 | `ebbaaedf742eeb9072b8aae51688ee6835920295a3f71568b79850bdf9c37cbc` | Borland C++ 5.3 | pack |
| `zedlight.exe` | 180,224 | `92b222d2c3ad701c9b0f2f1b2e25517a37bc12e232eba889add9a114913a3d6b` | Borland C++ 5.3 | pack |
| `zedShape.exe` | 118,784 | `bb88a737322f62398db691f947724878c76c075cd0ffa2ef7cdf5c7779d176e5` | Borland C++ 5.3 | pack |
| `Zed.exe` | 1,933,364 | `21f3f27709189d3c12c877f0b4c4c03c1a25299c890bbb40a8f8f93df788476e` | Visual C++ 6.0, debug | pack |
| `matilda2.exe` | 634,939 | `dee13ffe25a0d4a1b16bfd7861507cd9359c7dbc9e87bceab049b8a30522d2fd` | Visual C++ 6.0, debug | pack |

`remapart.cpp` (19,084 bytes, sha256 `60b18f8aed9d45c2bb4963a7efe9bee14af7e1a7f1db0f22ac7c74b090261c07`)
is the studio's source of `RemapArt.exe` as found (its header names it `ESRemap.cpp`; its window title,
"Starsiege Artwork Remapper", is the binary's): Starsiege Players' download index, search `remapart`,
dated 2013-10-05 there. `<tribes>` does not have it. The tree builds it from `src/tools/RemapArt/code/remapart.cpp`
(the tools' own files are in `src/tools/<tool>/`, in no version; README.md, "Versions") and the engine version
`src/1999-02_remapart`. `RemapArt.exe` has no compile date (no `__DATE__` string; Borland's PE time stamps are not
dates), so the version takes the month of the 1.000 retail disc that carries it (the game's compile date there,
Feb 20 1999): no later, and its engine predates 1.000's.

Built byte for byte (README.md): `extract.exe`, `vtList.exe`, `vt.exe` ("The volume tools"), `RemapArt.exe`,
`InfiniteSpawn.exe` and `BaBuild.exe` ("RemapArt, InfiniteSpawn and BaBuild", 2026-12-16). RemapArt's `.rsrc` is two icon groups (ids 1 and 2),
each the 32x32 image of the game's `starsiege.ico`, the same bytes, as the game's own `.rsrc` has them; InfiniteSpawn's is `<tribes>`'s `spawnit.rc`
and `spawnit.ico` and the linker's `DVCLAL`; BaBuild's is the `DVCLAL` alone. Also `zedShape.exe` and `Launch.exe`
("zedShape, zedBuild and zedLight", "Launch"; each `.rsrc` the `DVCLAL` alone), and `zedBuild.exe` and `zedlight.exe`
once the stamp sets their 2 and 6 compiler operands, immediates bcc32 fills from its own heap (`_vector_new_ldtc_`'s
destructor mode with no destructor, which the runtime never reads to any effect; `reference/LINK.md`, "Compiler operands", 2026-12-16). `RemapSkins.exe` too (`--build remapskins`,
README.md "RemapSkins"; "RemapSkins and the 1998 engine" below), from a July 1998 engine and its own code written
from the binary.
`matilda2.exe` is judged (`--build matilda2`, README.md "matilda2"; HANDOFF.md, "2026-12-16: matilda2, the first
Microsoft target") and linked by the studio's LINK.EXE as its project did (`ssm link`, 2026-12-17), a full link
followed by an incremental one (its history; `reference/MSLINK.md`): byte for byte (2026-12-17), its three files'
earlier text as the studio's May 1998 build of it shows (`src/tools/Matilda/earlier/README.md`) and g_font's
`.bss` order through a stand-in declaration (`src/1999-02_matilda2`; `src/darkstar/README.md`). `Zed.exe` is
judged and linked the same way (`--build zed`, README.md "Zed"; "Zed" below): every symbol at the original's
address (itrbasiclighting's `.bss` through two stand-in declarations, `src/darkstar/README.md`), every DLL's
import order the original's, and byte for byte (2026-12-18) through a link history whose earlier text is a
stand-in: its last full link's objects had fewer discarded COMDAT copies, which the `.textbss` reserve counts;
`THRED.cpp` and a stand-in `THREDView.cpp` are compiled again for it (`src/tools/Zed/earlier/README.md`,
`reference/MSLINK.md` section 7). The studio's debug builds of 5.3 (2026-12-16; README.md, "The studio's debug builds"; "The debug
builds" below): `texTable.exe`, `mpMerger.exe`, `VMerge.exe` and `picaNew.exe`, each byte for byte.

The zed tools and matilda2 link the engine's Tribes branch, not Starsiege's: the tree builds them from
`src/darkstar`, `<tribes>/darkstar`'s engine sources with the few changes the bytes ask for (its README.md lists
them; HANDOFF.md, "2026-12-16 (later): the Tribes branch as src/darkstar"). BaBuild, from the same tools pack, links
Starsiege's engine (`StringTable`'s destructors, `StreamIO::writeString`, `AbstractTaggedClass::create` are
Starsiege's forms there) and is built from `1999-06_1.003`.

## Zed

`Zed.exe` (the pack's, Visual C++ 6.0; not `<tribes>/darkstar/Toolbin`'s, which is 5.0's) is built from
`<tribes>/darkstar/Tools/zed`, as its strings say: its own files' `THIS_FILE` names are
`D:\darkstar\Tools\zed\X.cpp`, its PDB `D:\darkstar\Tools\zed\Debug\Zed.pdb`, the engine's `code\x.cpp`.
The tree has them in `src/tools/Zed` (the `.cpp`, `.h`, `resource.hm`, `THRED.rc` and `res/`; not the project
files, the help or the CREP sources). The flags are `<tribes>`'s `Thred.mak` debug set, read for VC6 (`/ZI` for its
`/Zi`: every function's frame is 0x40 larger and saves ebx, esi and edi; `/GB`, `/GR` and no `/Gm /Gi /Fr`, which do
not change code), the same defines for the engine's files as for Zed's, `stdafx.h` precompiled for Zed's (README.md,
"Zed"). The binary is a revision of Zed's files earlier or later than `<tribes>`'s in eight places, each the least
change the bytes ask for (`git log -- src/tools/Zed` has the steps):

- `THREDDoc.h`, `THREDDoc.cpp`: `CTHREDDoc::ResetSelectedBrushes`, the first half of `ClearSelections` (the current
  brush back to the regular one, adjustment mode off, every brush's `BRUSH_SELECTED` cleared and its selection
  links reset). The binary has a function there, at 0x004686b0 between `SetCurrentLight` and
  `ResetSelectedEntities`, that `CLight::onSelect` alone calls; the name is ours. The constructor also sets
  `BuildOptions.m_geometryScale` and `LightOptions.m_geometryScale` to 0.03125 (it stores 0x3d000000 at both
  after `ShapeInfo.m_linkedInterior`).
- `ITRBuildOpt.cpp`: `m_geometryScale = 0.03125f` where `<tribes>` has 0.
- `Light.cpp`: `CLight::onSelect` resets the selected brushes and entities too, after the lights; `onInspect`, on
  write, reads the light's name into a local `CString` first (a virtual call at +0x1c, `getName`, whose result
  nothing reads) and ends by setting the tree item's text to the new name.
- `LightView.cpp`: `CLightView::Enable`'s else arm, `CLightViewTree::Rebuild` (with no root) and
  `CLightView::Rebuild` first destroy the property sheet (`CItemBase::propSheet->DestroyWindow()`, the virtual at
  +0x60, and the pointer cleared), before `DeleteAllItems`.
- `THRED.cpp`: `VERSION_LOW` 97 (the binary stores 0x10061; `<tribes>` has 95).
- `ConstructiveBsp.cpp`: `ProcessCacheInfoHere` sets `material_index` to 0 on the node's polygon and the new one
  (the binary stores 0 in both), where `<tribes>` copies the node's ("This is bogus right now..."), in one line,
  `tempnode->Polygon.material_index = Node->Polygon.material_index = 0;` (the same code as two statements): under
  `/ZI` each function's first line is a static, `__LINE__Var`, and the twenty after it in the linked image are one
  line lower than two statements give (2026-12-17, `ssm image`; the chained form is the guess, the count is not).
- `LightView.cpp`: the three property-sheet blocks above are five lines each, no comment and no blank line after:
  `CLightViewTree::Rebuild`'s `__LINE__Var` is 645, two lines above the seven-line blocks' (which two lines is
  not known; no later `__LINE__Var` of the file says).
- `THRED.rc`: no "&Select Brush" item (`ID_BRUSH_ADJUSTMENTMODE`) at the head of the Brush menu (the binary's
  menu 129 has none; its string table still has the command), and `res/thred_pa.bin`, the palette resource
  `IDR_THRED_PALETTE1`, from `<tribes>` (byte for byte the binary's). With them `.rsrc` is the original's.

Not compiled, because nothing of them is in the binary: `Gfxwin.cpp`, `LightDialog.cpp`, `StaircaseDialog.cpp`,
`P_EDGE.CPP` and `ts_pointarray.cpp`, `ts_pointarrayNEW.cpp` (the engine's `Ts3/code/ts_PointArray.cpp` is linked).
Two files, `Matcanvs.cpp` and `MaterialProperties.cpp`, were compiled without `DEBUG`: their copies of the
engine's inlines (`RenderContext::setSurface`, 29 bytes at 0x004462f0) have no `AssertFatal`. Of the engine, one
change: three blank lines fewer in `itrcollision.cpp` (`src/darkstar/README.md`).

The text changes above are all older than the binary's last full link (Apr 8 1999, 22:03:44 UTC by its debug
directory): without them `CLight::onInspect`, `onSelect`, `CLightView::Enable`, `Rebuild` and
`CLightViewTree::Rebuild` would have smaller rooms than the image gives them. What changed between that full link
and the last, incremental one (22:04:25) is not known: `THRED.cpp` was compiled again (its about box's
`__TIME__`), and at least one other object then had more discarded COMDAT copies than at the full link, which only
the `.textbss` reserve shows (`reference/MSLINK.md`, section 7). `ssm link` stands in for it with
`src/tools/Zed/earlier/THREDView.cpp` (`DrawSolid` not yet calling the inline `PointArray::addPoint`), the one
change of one function of one file not calling one inline that fits the sum and the room; that README says what is
evidence and what is not.

## The debug builds

`texTable.exe`, `mpMerger.exe`, `VMerge.exe` and `picaNew.exe` are 5.3 builds of `<tribes>/darkstar/makes/BORLAND.MAK`'s
debug set: every `AssertFatal` is in, `-Od` (mpMerger, VMerge, picaNew) or `-O2` after it (texTable), the type
descriptors of `-x`. An assert pushes `__FILE__` and `__LINE__`, so the file names are the studio's include path
(`BUILTINS.MAK`'s `INCdir = inc;$(PhoenixInc)`, a build's `studio` key in `ssm.json`) and the lines are the
text's: each change below is what the pushed lines and the data say.

- **texTable** (`--build textable`, May 1999; static runtime, `c0x32.obj`). Flags `CPPFLAGS`, `dbCPPFLAGS`, then
  `optCPPFLAGS` (`.. -v -vi- -pc -DDEBUG -x -Od -k -O2 -vi`): without the last two the inlines are out of line where
  the binary has them expanded. Headers as `D:\Phoenix\Inc\x.h` (the binary's strings). `TexTable.cpp` is
  `<tribes>`'s unchanged. The engine is Starsiege's branch (`grd.h`, `StringTable`'s destructors, `writeString`,
  `PERSIST.CPP`'s lookups in their Starsiege forms) at a revision before 1.003: `src/1999-05_textable`, parent
  `1999-06_1.003`, twelve files, each the least change that puts the pushed lines and the data where the binary has
  them (`reference/versions/1999-05_textable..1999-06_1.003.diff`): `GFXFont::isValidChar` absent (1.003 added it;
  g_font's later asserts 26 lines up), `resManager.cpp`'s four `heapcheck` asserts present (the binary pushes their
  lines and "Heap corrupt"), and in `PERSIST.CPP`, `PERSIST.H`, `stringTable.cpp`, `ts_material.cpp/.h`,
  `blkstrm.cpp`, `filrstrm.cpp`, `filwstrm.cpp`, `g_barray.cpp` and `streamio.cpp` lines fewer above the asserts
  (comments and blank lines the reimplementation added; the asserts' pushed numbers).
- **mpMerger** (`--build mpmerger`, February 1999; static runtime). Flags `CPPFLAGS` and `dbCPPFLAGS` with the make
  file's `-Jg -x`, no `optCPPFLAGS` (with them 55 rows DIFF). Headers as `e:\fear\darkstar\inc\x.h`. The engine is
  `src/darkstar` unchanged (Tribes' `writeString` with `maxLen`, its heap check in a local). Of `<tribes>`'s
  `Tools/mpMerger`, `main.cpp` has one blank line fewer above `main` (the first assert pushes 0x73, the text gave
  0x74; which of the two blank lines after the anonymous namespace is unknown). `lzhuff.cpp` is a hand line in
  `link.order`: the binary has `StreamIO::write(UInt8)` and `read(UInt8*)` after `filwstrm.cpp`'s code, where the
  first module that defines them, `lzhuff.cpp`, puts them.
- **picaNew** (`--build picanew`, November 1998; the runtime DLL), byte for byte. The tool's files, its
  `lpng` and `zlib`, are `<tribes>`'s `Tools/picanew` unchanged. zlib and libpng are compiled as C with the make
  file's `CCFLAGS` (no `-5`) and its `-H= -Hu`, with `-vi- -pc -x` and without `-v` and `-DDEBUG` (`ssm.json`'s
  `cflags`; `-5` and, in zlib, `-DDEBUG` change the code, `-v` only the frames below, which then fit at no
  length), and with no precompiled header of `ssm`'s own for a variant (`bcc.pch`; `scripts/test_link.py`). The
  engine is `src/1998-11_picanew` (parent `darkstar`), nine
  files, each the least change the bytes ask for:
  - `g_bitmap.h`, `g_bitmap.cpp`: no `CacheInfo`, `sm_currSequenceNumber` or their accessors (the binary's `new
    GFXBitmap` asks 0x50 bytes, ours was 0x60; its getters read `bitDepth` at +0xc);
  - `PERSIST.CPP`: no `Base::getClassName` (its assert string is not in the data; `typeid(*this).name()` in place);
  - `base.cpp`: `Phoenix_Assert::process` writes and logs the FATAL line after the message box, not before;
  - `filwstrm.cpp`, `filstrm.h`: `FileWStream`'s constructors take no `assertIfInvalid` and `open` has no
    writable-directory check (neither string is in the data; the object is 4 bytes shorter);
  - `streamio.cpp`, `streamio.h`: no string functions (`writeString`, `readString`, `readSTString`,
    `writeCharString`, `readCharString`): a 5.3 unit keeps every literal in its `_DATA`, used or not, and none of
    their asserts' strings is there;
  - `g_pal.cpp`: `write( const char * )` opens the file with `CreateFile` and a `FileWStream` on the handle.
  **The compiler's directory** (`studio.borland`, `C:\Apps\Borland\CBuilder3`: the length is the bytes', the name
  ours). libpng's `png_handle_hIST` (a frame of 0x28 bytes) and `png_do_bgr` (4) came out as the same instructions
  at other stack offsets (frames of 0x14) while bcc32 was given its headers as `C:\BC5\INCLUDE`. Borland C++ 5.3
  places a local array or struct of 1 to 3 bytes by an alignment mask it reads from a byte of the type's record
  that it never sets: what the 16-byte heap block held before, here most often a link the preprocessor left
  between the two arguments of the `png_debug( 1, "in png_do_bgr\n" )` that opens every libpng function. Which
  block that is follows from bcc32's allocations, and of the input only the code and the paths of the files it
  opens reach that heap. Six such records in three libpng files each hold the original's bytes to one value or a
  few; with the compiler's `INCLUDE` named by 33 characters all six come out, at no other length from 4 to 200,
  and the file is the original. `reference/BCC32-53-FRAMES.md` has the mechanism as read from `BCC32.EXE`, the proof
  by setting the byte in the compiler's memory, the search, what the studio's make rule adds (`-Hu` is needed; a
  precompiled header in use is excluded) and what is not known (the directory's name).
  Linked (`ssm --build picanew link`: nothing unresolved; the runtime's members the search cannot place,
  `vdelldtc.cpp`, `vnewldtc.cpp`, `xxa.cpp`, `pureerr.cpp`, `setargv2.c`, are hand lines, and `fmode.c`, `xinitcvt.c`,
  `xsetenvp.c` have no code), the file is the original's 152,576 bytes (2026-12-17; until then every differing byte
  was those two functions': 3 in `png_handle_hIST`, `png_do_bgr` 4 bytes longer and everything after it 4 later).
- **VMerge** (`--build vmerge`, May 1998; the runtime DLL, `-D_RTLDLL`, `CW32MTI.LIB`), byte for byte: 534 MATCH,
  nothing open, and linked (`ssm --build vmerge link`: nothing unresolved, every runtime member named) the file is
  the original, 105,472 bytes, sha256 `0c52c49e...c039d` (2026-12-17; "The image" below says what closed it, and
  "The alphas" what the two parts of its source that the link discards rest on).
  Headers as `e:\darkstar\inc\x.h`; `vmerge.cpp` is `<tribes>`'s unchanged. Its engine is `src/1998-05_vmerge`
  (parent `1998-07_remapskins`, below: `avar`'s buffer of 256 bytes, VMerge's and RemapSkins' alike, picaNew's 1024,
  and `GFXBitmap` without `pBitsBase` in both), each file the least change the pushed lines and the data ask for:
  - `PERSIST.H`, `PERSIST.CPP`: the persistent registry before its later additions (the asserts' lines), and no
    `DataFieldManager` (its global, its three functions, `CoreTypes`: they stood last, after every assert; with
    them `_BSS` was 3072 bytes longer than the original's);
  - `tVector.h`: the asserts' lines (one line more at its head) and its inlines out of line; `reserve`, `resize`,
    the constructor and the destructor `inline`, as RemapSkins has the last two (5.3 makes a unit's template
    instances, inline ones, before its `_STCON0_` and the others after it: the original has `resize`'s and
    `reserve`'s strings before `persist.h`'s, in the order its other instances are made; this put `palMap`'s
    `_STCON0_` right and `tagDictionary`'s data in order; and `vmerge.cpp` lays out `~Vector<char*>`, `<int>` and
    `<VolumeItem>`, which its type descriptors name: out of line they are other modules' and 25 instances were
    out of their place in their module, 3 after);
  - `resManager.h`, `resManager.cpp`, `tagDictionary.h`, `tagDictionary.cpp` (in Core in 1998: `code\tagDictionary.cpp`,
    `version.json` removes `console`'s): the first alpha's code for what the link discards, the rest from the binary
    ("The alphas" below); `gfxRes.cpp`: written from the binary, below;
  - `filstrm.h`, `filstrm.cpp`, `lzhstrm.h`, `lzhwstrm.cpp`: the Core streams before their later members
    (`VolumeRWStream` 4 bytes shorter; the asserts 3 and 6 lines up); `filstrm.cpp` and `filwstrm.cpp` (picaNew's
    otherwise) without `#include "resManager.h"`, a blank line in its place: `resManager.h` includes `coreRes.h`,
    whose `.dat` and `.sdt` raw data types put both strings in every unit that includes it, and the original has
    them in `resManager.cpp`'s data alone;
  - `volstrm.h`, `volstrm.cpp`: `FindMatch` with no case flag (`findMatches( pFM )`, `findMatch( str )`,
    `isMatch( exp, str )` comparing the bytes as they are, with no closing end-of-string test), the asserts 7
    lines up; `isMatch` on `char *` (both of the binary's `strchr` calls go to the runtime's `strchr(char *, int)`,
    0x00412af1, not the `const char *` overload at 0x00412aec);
  - `streamio.cpp`, `streamio.h`: picaNew's, no string functions. (That none of their strings is in the data is
    weaker evidence than it was taken for: ilink32 lays out a 5.3 unit's own `_DATA` only when something it keeps
    refers to it, and VMerge's map has nothing of `streamio.cpp`'s but its exception tables and `StreamIO`'s virtual
    table, 88 bytes, with or without the string functions. The image is the same either way.)
  - `g_bitmap.cpp`: `read` without the `delete [] pBits` RemapSkins has before its `new`, `create` and
    `readMSBitmap` as the binary allocates; one blank line above `read( StreamIO * )`'s comment, whose text is
    unknown (the asserts' lines);
  - `g_barray.cpp`: one blank line fewer above `read`, 11 more above `write` (the asserts 322 to 377, 515, 550;
    the studio's text there is unknown);
  - `g_pal.cpp`: no `next_pal_ID`, no `PALETTE_VERSION`, no `isAllowed`, no additive or subtractive palette
    types; `notePaletteChanged` between the constructor's separators; no `#include "resManager.h"` (a blank line;
    the `.dat` and `.sdt` strings, as `filstrm.cpp`);
  - `g_font.cpp`: no `FONT_LOWERCAPS` offset, no assert in `getStrWidth`, and in `getCharInfo` `int
    lookupTableIndex = index - charTableLookupOffset;` as one declaration (below);
  - `bitstream.h`, `bitstream.cpp`: the `BitStream` of early 1998, with `writeString` and `readString` and no
    Huffman tables, written from the first Alpha Tech Release's executable (below, "The alphas").
  `link.order`: `tagDictionary.cpp` after `m_qsort.cpp`, `palMap.cpp` after `g_bm.asm`, `gfxRes.cpp` after
  `g_pal.cpp`, `stringTable.cpp` and `registry.cpp` out (nothing of them is linked; the link is the same without
  `registry.cpp`), `bitstream.cpp` a hand line after `base.cpp`; the runtime's members the search cannot place are hand lines where the binary has them
  (`vdelldtc.cpp`, `vnewldtc.cpp`, `__strchr.ASM`, `xxa.cpp`, `pureerr.cpp`, `setargv2.c`; `fmode.c`, `xinitcvt.c`,
  `xsetenvp.c` have no code). Its `.rsrc` is the 5.3 linker's `DVCLAL` alone.

  The 1998 files written from the binary (`resManager.cpp` and `tagDictionary.cpp`: the discarded functions are since the alpha's, "The alphas"). A 5.3 unit keeps every literal in its `_DATA`, in source order, while
  the link keeps only the functions something reaches; so each file has two kinds of function:
  - **byte-verified** (MATCH, the link keeps them): `resManager.cpp`'s `_STCON0_`/`_STDES0_` (`forcelink =
    gfxResTypes`, the `.dat` and `.sdt` raw data types), `ResourceType::typeof` (assert on 138),
    `ResourceManager::add` and `remove` (340, 341, 347; 369) and the lower bound they share,
    `ResourceTypeVector::lowerBound`, a member of a class of its own over `VectorPtr<ResourceType*>` (the binary's
    type descriptors name it), defined before `typeof` (the binary has it there, first of the module's code), with `resManager.h`'s `ResourceType` (no list of its own: its constructor calls `ResourceManager::add`,
    its destructor `remove`); `tagDictionary.cpp`'s `_STCON0_`/`_STDES0_` (`TaggedClass` 'TGD2', the ascii id
    function, the `.ttag` and `.btag` types), the constructor and destructor, `clear`, `verify` (95, 107, 123),
    the id function, `read`, `write` (206), `readLine` and the ascii test (not `static`: the binary has them among
    the virtual segments, after the module's other functions), `readAscii` (307, 312, 317), `compare`, `sort`,
    `addEntry`, `addDefine` and `addString` (416, 433); `gfxRes.cpp` whole (`GFXBitmap::load( stream, 0 )`: no
    palette in May 1998);
  - **verified in the first alpha, and by VMerge's data** (the link discards them): every other function of
    `resManager.cpp`, 39 of them, and `resManager.h`'s classes. Their code, the asserts compiled out, is the first
    Alpha Tech Release's byte for byte; their asserts' strings and the `tVector.h` strings their `Vector` calls
    leave are VMerge's `_DATA` to the byte ("The alphas" below);
  - **verified in the first alpha, and by VMerge's data** as well (2026-12-17): `tagDictionary.cpp`'s other
    twelve, `TagDictionary::writeHeader`, `find`, `idToString`, `idToDefine`, `lowerBound`, `findIDs` (whose
    `Vector<int>::push_back` the link takes from here), `findStrings`, `findDefines`, `defineToId`, `match` and
    `merge` (the three `Vector::reserve` instances the data has after `findIDs`'s); "The alphas" below.
  Blank lines keep the byte-verified functions' asserts on their lines where the text between is unknown (54
  after `removeVolume` and 15 between `add` and `remove` in `resManager.cpp`, whose other functions stand where
  the alpha has them; 26, 5, 5, 26,
  19, 25 and 5 in `tagDictionary.cpp`; 13 above `GFXObsoleteFont` in `g_font.cpp`). `readAscii`'s line buffer is
  65,808 bytes, the frame the binary gives.

  `GFXFont::getCharInfo` (byte-verified, 2026-12-17). Every instruction was the original's, but ours reset the
  exception context (`mov word [ebp-0x18],8`) at the end of the `if (bmp)` block, of the missing branch and of the
  function, where the original does not. Under `-x` the function-static `GFXBitmap bitmap` (a destructor) leaves
  context 8 current, and each block that encloses the later `delete bitmap.pPalette` (a class with a destructible
  member: a context of its own) restores it at its end, unless a declaration with an initialiser, or any loop,
  follows the static at function level: then the function's body is past that context and nothing is restored.
  `int lookupTableIndex; .. lookupTableIndex = index - charTableLookupOffset;` gives the three resets, `int
  lookupTableIndex = index - charTableLookupOffset;` none: 780 bytes, MATCH. (mpMerger's and texTable's later text
  has the `FONT_LOWERCAPS` if/else there, so a bare declaration, and their binaries have the resets.) Measured with
  small functions beside it: a label, an empty block or `;` change nothing; `do { } while (0);` ends the context as
  the initialiser does. One blank line after `int charTableIndex;` keeps the later asserts on their lines.

  The image (`ssm --build vmerge image`, 2026-12-17): identical. After `getCharInfo` two causes were left. Each was
  first closed by text that gave the bytes without being the studio's (a stand-in file, a reading of the data);
  both are now the code of the game's first alpha ("The alphas" below). What VMerge itself shows of each:
  - **`StreamIO::write(UInt8)` and `read(UInt8*)`** (48 bytes). The binary has them at 0x00402458 and 0x00402470:
    after `base.obj`'s last section (its type descriptor of `Phoenix_Assert`, the unit's end) and before
    `blkstrm.obj`'s first (`BlockStream`'s constructor); its only callers are `LZHuffman`'s `flush`, `getBit` and
    `getByte` and `PaletteMap`'s `read` and `write`, later modules. 5.3 emits an out-of-line copy of an inline in
    every unit that calls it, and ilink32 keeps the copy of the first definer in library order with nothing else
    of that member when nothing else of it is referred to. Checked by building the libraries as the make files
    did (`TLIB` over the build's own objects in a private prefix, then `ilink32 c0x32.obj vmerge.obj, .., core.lib
    gfxio.lib ..`): the layout is the library's member order, not the order members are pulled in (Core's members
    reversed reverse the layout); and a member after `base` that defines the two inlines and nothing the link
    needs is pulled for them alone and puts them at 0x00402458 and 0x00402470, `blkstrm` at 0x00402488, `lzhuff`
    48 bytes shorter: the binary's layout. So the Core library of May 1998 had, between `base.obj` and
    `blkstrm.obj`, a member whose functions called `write(UInt8)` and then `read(UInt8*)`, with no static object
    (a pulled member's static constructor is kept, and there is none there) and nothing else VMerge reaches.
    Not `base.cpp` itself (the two follow its type descriptors) nor `blkstrm.cpp` (they precede its first
    function, and a header's function would be `vmerge.cpp`'s); and no Core file of `<tribes>`'s later text
    defines them there (its `bitstream.cpp` calls neither and has a static `HuffmanProcessor`, which would be
    kept). Until the alpha was read, a file of two invented functions under a name of ours, `streamByte.cpp`,
    stood in for it.
  - **`resManager.cpp`'s `_DATA`** (564 bytes). After the unit's own asserts the binary has 21 `tVector.h` asserts'
    strings where ours had 10. 5.3 writes them as it makes the instances, at the unit's end: first the functions
    of `Vector<T>` the unit's own functions call directly, in the order of their first call; then, level by
    level, those the ones before call (a `VectorPtr<T>` wrapper has no string and is one level: what it calls
    comes a level later). Read so, the binary's list is `reserve begin end increment last pop_back operator[]`
    (called directly) `| end begin resize resize insert erase push_front last decrement | insert erase |
    increment | resize resize`: a `Vector<X>`, `X` no pointer, called directly for `reserve`, `begin`, `end`,
    `increment`, `last` and, last of all, `operator[]`; `VectorPtr`'s `insert` (`add`), `erase` (`remove`),
    `push_front` and `last` in that order; `pop_back` `Vector<void*>`'s, called directly after `VectorPtr`'s `last`
    and before the first `operator[]`. `Vector<void*>::insert(iterator, ..)` at 0x0040d120, which the link keeps,
    refers to the first `insert` string of the list. Counter-checks (each compiled, the data compared): another
    order of two of the functions puts `operator[]`'s string before `pop_back`'s; `decrement()` for `pop_back()`
    moves `decrement`'s string up and drops one; no `reserve` drops its string alone. The first text that gave
    this data was a reading: it had the volume list right (a `Vector<VolumeListEntry>` reserved to
    `MaxVolumeListEntries`) and the rest wrong, as the alpha shows: the `VectorPtr<ResourceObject*>` is not a queue
    of unlocked resources that `purge` empties but the queue of resources a loader thread is to load, the linked
    timeout list it had dropped is there, and `operator[]` is `findMatches`'s, the file's last function.
  With both, every module is at the original's address, `.text` and `.data` are the original's as linked, and the
  6 bytes after the `_INIT_`/`_EXIT_` records followed by themselves (a `--no-stamp` link differs in the stamped
  fields alone: headers 97, `.idata` 41, `.rsrc` 12 bytes).

  The alphas (2026-12-17). Two executables of the game itself are older or little younger than VMerge, both
  Borland C++ 5.02 release builds that link the whole Core library: the first Alpha Tech Release's (`es3.exe`,
  1,667,072 bytes, sha256 `f163cf3d...7342`) and the second's (`Starsiege.exe`, 2,357,248 bytes, sha256
  `5fa15839...9792`, "Jul 21 1998" in its strings; "Where they came from", ATR 2). The linker of both writes the
  COFF time stamp as a DOS date and time, date in the low word: 0x6b8a2455 is Feb 21 1998 13:28:20, 0xadb424f9 Jul
  25 1998 21:45:40. VMerge (May 22 1998) lies between them. A function of the tree is compared with them as with
  any original: compiled by 5.02 with the game's flags (no `DEBUG`: the asserts are out) and judged by `ssm`
  against the alpha as a build of its own (a scratch `ssm.json`, not in the repository; nothing of an alpha is
  run). Core's members, by their code in each (found by searching for the 1998 versions' objects):

      first alpha   base 0x466b74, registry 0x466f2c, threadBase 0x467530, m_qsort 0x467688, timer 0x4676dc,
                    bitstream 0x467824, tagDictionary 0x467b64, blkstrm 0x469d1c, filrstrm, filstrm, filwstrm,
                    lzhuff, lzhrstrm, lzhwstrm, memstrm, rlerstrm, rlewstrm, resManager 0x46ca0c, a dictionary of
                    resources 0x46e034, streamio 0x46e718, volstrm 0x46e9c8
      second alpha  base 0x4d1804, registry 0x4d1bbc, threadBase 0x4d21c0, m_qsort 0x4d2310, timer 0x4d2364,
                    bitstream 0x4d24a0, stringTable 0x4d298c, blkstrm 0x4d2c90, .., resManager 0x4d58ec,
                    streamio 0x4d78b8, volstrm 0x4d7c14, PERSIST 0x4da4c8

  (The member order is not VMerge's library's, which has `m_qsort` and `tagDictionary` after `PERSIST`.)
  - **`bitstream.cpp`** (proven for February, likely for May). In the first alpha the member between `base` and
    `blkstrm` that writes and then reads one byte through `StreamIO` is `bitstream.cpp`: `BitStream::writeString`
    (0x0046785c: the length as a `BYTE`, `write( BYTE( len ) )`, then the characters) and `readString`
    (0x004678a0: `read( &len )`), which `<tribes>`'s later text has no more. No other function between
    `base` and `blkstrm` there calls the two, the file has no static object (the Huffman tables came later), and
    `streamio.cpp` there has no string functions, as VMerge's. `src/1998-05_vmerge/Core/code/bitstream.cpp` and
    `inc/bitstream.h` are written from it: `<tribes>`'s text less its error and length checks, `setBuffer`,
    `getBytePtr`, `clear`, `getCurPos` and `readFlag` out of line, the two string functions; all 16 functions are
    the alpha's byte for byte, 0x00467824 to 0x00467b63, the whole member. In VMerge's link order it is the hand
    line `streamByte.cpp` was, and gives the same file. By July the string functions were `StreamIO`'s (the
    second alpha: `StreamIO::writeString` 0x004d7b68, `readString` 0x004d7bb8, non-virtual, as RemapSkins'
    engine has them) and `BitStream` had gained functions for floats and normals. Not known: whether May's file
    already had any of July's additions. VMerge cannot say, since nothing of the member is linked but the two
    inlines; the February text is the earliest that has what VMerge needs and is what the tree holds.
  - **`resManager.cpp`** (proven for February; for May the data agrees throughout). The alpha's resource manager,
    0x0046ca0c to 0x0046dbf0, 43 functions and the static constructor and destructor, is written out in
    `src/1998-05_vmerge/Core/code/resManager.cpp` and `inc/resManager.h` and every one is the alpha's byte for
    byte (45 MATCH). It is a `ThreadBase`: two `Lock`s, two event handles, a `VolumeList` (a
    `Vector<VolumeListEntry>`, an entry 0xb94 bytes: the count of its users, a `VolumeRStream`, the file name and
    the search path, 256 characters each), a `VectorPtr<ResourceObject*>` of resources waiting to be loaded
    (`lockResource` queues one and sets the event when the caller does not block; `threadProcess` takes `last()`,
    `pop_back()` and loads it), a dictionary of every resource by name and by id (a member of its own after
    `resManager` in the alpha, not written: nothing of it is in VMerge), the unlocked resources on a linked list
    ordered by the time they expire, and `purge` walking it. A resource (`ResourceObject`, 0x24 bytes) is the
    list's link, an id, a name, its type and manager, the lock count, the data and the timeout.
    The same text with the asserts gives VMerge: the six functions its link keeps are unchanged and MATCH, and the
    unit's `_DATA` is the original's, all of it: the 14 assert strings of the discarded functions in the alpha's
    function order (`construct`, `destruct`, the two `open` asserts, `MaxVolumeListEntries exhausted`,
    `removeVolume`'s two, `loadResource`, `pending`, `unlock`, the two `load`s' "lock: unknown resource type",
    `purge`), the two empty strings (`ResourceObject`'s `name = ""`, and `strcpy( fileName, "" )` in the `open`
    that takes a search path alone), the exception tables, and the 21 `tVector.h` strings in the order above:
    `reserve` is `VolumeList`'s constructor, `begin` and `end` its destructor, `increment` and `last`
    `VolumeList::alloc`, `push_front` the queue, `VectorPtr`'s `last` and `Vector<void*>::pop_back`
    `threadProcess`, `operator[]` `findMatches`, the last function. Nothing was fitted to the data: the alpha's
    functions in the alpha's order, each assert in the function its words and its place among the strings point
    to, gave it at the first compile. That is the evidence that May's file had February's functions, in
    February's order, calling the same vectors.
    One function shows the method's limit and its use: `ResourceManager::add( ResourceType * )` tests `itr !=
    typeList->end()` around its third assert in VMerge (byte-verified there), and neither alpha has the compare
    (5.02 leaves it in when the `if` is compiled with an empty body), so the test stands under `#ifdef DEBUG`: the
    simplest form all three binaries allow.
    Of the 45, 40 are also the second alpha's byte for byte (with RemapSkins' engine headers and the `.sdt` raw
    data type, which February's `coreRes.h` has not and VMerge's has). July's differ in the destructor (it also
    deletes the type list), `VolumeList`'s constructor (`MaxVolumeListEntries` 100, where February's is 20),
    `openStream` by name, `add( type, name, resource, extraLock )` and `findMatches`, and it has one function
    more.
    Not known, and not claimed: May's `MaxVolumeListEntries` (the text has February's 20; nothing in VMerge
    depends on it) and which of the five functions that changed by July had changed by May (the text has
    February's; VMerge's data has no string or instance more or fewer than February's functions give, which
    excludes a change that added or dropped an assert or a `Vector` member's first call, and no other); the asserts' conditions
    (their strings and order are the binary's; `construct`'s, `unlock`'s and `purge`'s are `<tribes>`'s), and
    which function had the "pending" assert (between `loadResource`'s and `unlock`'s stand `lockResource`, the
    function that puts an unlocked resource on the timeout list and the one that queues a load: "lock count not
    ZERO" fits the second of the three, which the text therefore calls `pending`); the names no
    assert or type descriptor gives (`VolumeList`, `ResourceLink`, `ResDictionary`, `findVolume`, `openStream`,
    `lockResource`, `queue`, `setPurgeTime`, the members; `addVolume`, `removeVolume`, `load`, `lock`, `unlock`,
    `find`, `purge`, `getSize`, `findMatches` are `<tribes>`'s names for what they do there, `pending` and
    `loadResource` the asserts'); and the text that stood where blank lines now keep the kept functions' asserts
    on their lines.
  - **The flags.** The first alpha imports the runtime DLL (`cw3230mt.DLL`: `_chartype` through its import slot,
    0x005a09d0), so it is compared with the game's flags and `-D_RTLDLL`. Only `readAscii`'s `isspace` depends on
    it in the three files; `bitstream.cpp` (16), `resManager.cpp` (45) and, against the second alpha,
    `resManager.cpp` (40 of 45) give the same verdicts with it as without.
  - **`tagDictionary.cpp`** (proven for February; for May the data agrees throughout). The alpha's member,
    0x00467b64 to 0x00469854, is the whole file, 28 functions with the static constructor and destructor, all
    byte for byte (the 16 VMerge keeps among them; the `_STCON0_` with February's `coreRes.h`, which has no
    `.sdt` type). In the alpha's order, after `addString`: `find( id )` (0x00468ca4: `lowerBound`, then the id
    compared), `idToString` and `idToDefine` (each under the lock, `find`, the offset into its vector),
    `lowerBound` (0x00468d74: the STL lower bound over `sorted`, no lock), `findIDs` (0x00468dc4), `findStrings`
    and `findDefines` (0x00468efc, 0x00469034: each entry's string or define named as a local and given to
    `match`), `defineToId` (0x0046916c: a walk over `sorted` with `strcmp`, not a lookup), `match` (0x004691e0:
    a static member, `<tribes>`'s DOS-style wild cards as they are there) and `merge( const TagDictionary & )`
    (0x00469278: `reserve` for the entries, the sorted list and twice for the strings, the second time with the
    defines' sizes, as the binary has it; each entry of the other added with `addEntry`, then the sorted list
    rebuilt as `readAscii` does). `writeHeader` (0x004687ac) is `<tribes>`'s in its strings and locals
    (`buff`, `exclude`, `tempBuf`; `sizeof( TAG_ASCII_HEADER ) - 1`; no `/ 4` on the tick count), over the
    sorted entries, with `buff` as large as `readAscii`'s line, 65,808 bytes. The lookups are `const` and use
    `Vector`'s `const` `begin`/`end`, which have no assert: so they add no string, and VMerge's `_DATA` for
    the unit is the original's as before, the three `reserve` instances (`TagEntry`, `TagEntry*`, `char`) now
    `merge`'s. Replaced: the reading's binary search, `reserve( int, int, int )` and its lookups over `entries`.
    Not known: whether May's file still had `findStrings`, `findDefines`, `match` and `merge` (VMerge's data
    neither needs nor excludes them; the text has February's), and the names no string gives (`lowerBound`,
    `merge`, the locals). The second alpha's tag dictionary is another class, `<tribes>`'s hash table
    (`addEntry`'s "Error: id %d already defined to a tag.", no `.ttag` type), so it says nothing of May's.

## RemapSkins and the 1998 engine

`RemapSkins.exe` (Borland C++ 5.02, release, July 1998; `--build remapskins`, byte for byte) is the game team's
remapper for the skins, a relative of `RemapArt.exe`: `src/tools/RemapSkins/code/remapskins.cpp`, nine functions
written from the binary (no source found): a window of class `SSRemaper` titled "Starsiege Skin Remaper" with a
progress bar, a "Time remaining:" line, the file being remapped and a Quit button; `findBitmaps` collects `*.bmp`
with `findfirst`, `processBitmaps` loads each, remaps it to `skins.ipl` (`GFXPalette::load`, the allowed colours
0 to 254) and writes it back. Its engine is the version `src/1998-07_remapskins` (parent `1998-11_picanew`; with
the remapart branch as its parent `filwstrm`, `g_bitmap`, `g_pal` and `stringTable` differed more):
- `stringTable.h`, `stringTable.cpp`: the old `DataChunker` (one list of blocks, no free list, no heap check in
  the destructors), no `lookup`, `insert` setting a result and breaking out of its loop, no `stringTable` of its
  own (the tool defines it);
- `streamio.h`, `streamio.cpp`: the string functions not virtual (`.data`'s stream vtables 8 bytes shorter each),
  `writeString` with no `maxLen` (`if(len > 255) len = 255;`), the char-string pair before them. VMerge and
  picaNew, of the tools' tree, have none of them: this is the game's own tree of that summer;
- `tVector.h`: `Vector`'s constructor, destructor and `resize` inline (the 5.02 release build expands them);
- `base.cpp`: `avar`'s buffer of 256 bytes (`.bss` 0x300 bytes shorter; VMerge's is 256 too, picaNew's 1024);
- `g_bitmap.h`, `g_bitmap.cpp`: VMerge's `GFXBitmap` (no `pBitsBase`), `read` deleting `pBits` before its `new`;
- `g_pal.cpp`: picaNew's without the additive and subtractive palette types.
The build mounts the game's `res` directory (`starsiege.rc`, the two icons RemapArt has too) as `res/`: its version
chain, through `darkstar`, has no `game/`.

## Where they came from

- **CD**: the installer cabinet `SETUP/DATA1.CAB` (InstallShield 5, 775 files) of Sierra's later
  Starsiege CD, archive.org item `Starsiege (USA) (v1.02)`, which ships game version 1.004. The
  `Starsiege.exe` read from the same cabinet the same way is `reference/exe/Starsiege_1004_dynamix.exe`,
  which checks the extraction. `InfiniteSpawn.exe`, `Launch.exe` and `RemapArt.exe` are also on the
  1.000 retail disc, the same bytes; the other four are not, and Sierra's patches name them.
- **ATR 2**: `Starsiege/Skins/RemapSkins.exe` in the second Alpha Tech Release, `starsiege_atr2.exe`
  (30,930,432 bytes, sha256 `0451d434dd60aa4d189e4cc8579ea9f94f17b87a6b93236f4860315d3713bea1`, a zip
  self-extractor, "ATR 2 (July 31 1998)" in Starsiege Players' index).
- **ATR 1**: `es3.exe` (1,667,072 bytes, sha256 `f163cf3dff7c66d4f00f94d482292aeeed2a09cc701a4b6359c4d9579ddd7342`,
  linked Feb 21 1998), the game's executable in the first Alpha Tech Release, `starsiege_atr1.exe` (16,026,112
  bytes, sha256 `5d9dad5eeb3cb3326489b72a2962a8262376d0608ce2681d2e3107aca71feeaf`, InstallShield 5 cabinets in a
  self-extractor, "ATR 1" in Starsiege Players' index). Not a build of this tree: read as evidence for the 1998
  Core library ("The alphas" above), as the second release's `Starsiege/Starsiege.exe` (2,357,248 bytes, sha256
  `5fa15839...9792`) is.
- **pack**: `starsiege_tools_v3.1.zip` (19,511,976 bytes, sha256
  `97487874a817c1de5938313d814434c43c6415ce3794204ac06d1a58e337cf6c`) in Starsiege Players' index, a
  community collection. Its `readme.txt` (dated 1999-04-08) is the studio's own tools release for
  Tribes ("a collection of the tools which we used in the production of Tribes"): engine tools, which
  read and write Starsiege's files as well. Taken from it: `BaBuild/BaBuild.exe`, `Textures &
  Palettes/picaNew.exe` and `mpMerger.exe`, `VolumeTools/VMerge.exe`, `ZEDTools/zedBuild.exe`,
  `zedlight.exe`, `zedShape.exe` and `Zed.exe`, `Matilda/matilda2.exe`. The pack's `VXTool/` holds the
  CD's `extract.exe`, `vt.exe` and `vtList.exe` byte for byte, its `RemapArt/` the CD's `RemapArt.exe`.
  Not taken: its other builds of the volume tools (`VolumeTools/`, `Vt.exe`), a second, later set of
  `zedBuild`, `zedLight`, `zedShape` and `Map2Zvl.exe` (`Worldcraft_Tools/bin`, the Quake map converter
  for Tribes), the 3D Studio MAX plug-ins, and the community's own programs.

The studio's later tree keeps its own builds of many of these, other revisions, in
`<tribes>/darkstar/Toolbin` (tracked there; `BaBuild.exe`, `VMerge.exe`, `picaNew.exe` and
`mpMerger.exe` among them, the last three the same bytes as the pack's).

## Which compiler built which

Three compilers, told apart by what each leaves in the file:

- **Borland C++ 5.02**, the game's: the runtime's string `Borland C++ - Copyright 1996 Borland Intl.`,
  as in `<bc5>/LIB/c0x32.obj` and `c0w32.obj`. Every build of the game found (the two Alpha Tech
  Releases, the demo, 1.000 to 1.004), the master server, `RemapArt.exe` and `RemapSkins.exe`.
- **Borland C++ 5.3**, the compiler of C++Builder 3.0 (1998): the string reads `Copyright 1998`, and
  the linker still writes version 2.25. The tools were distributed with its runtime DLL,
  `cw3240mt.dll` (920,576 bytes, sha256 `1ebd990cb3519be0b1c0c873d17de03de028843f5d24009967a88ed9c30073df`,
  "Borland C++ Builder 3.0", in the pack and in `<tribes>/darkstar/Toolbin`), which is byte for byte
  `BIN/CW3240MT.DLL` of the C++Builder 3 Professional CD (archive.org item
  `borland-cpp-builder-3-professional`, the ISO's sha1 `b4956fc9762d278aed6b47c85bcb9d8cd277c772`; the
  CD carries the installed tree under `IMAGE/BORLAND/CBUILDER`, so nothing is installed). Its files:

      d0a4999ac473be77e454626c2653463c1269bfe1556a4019e0ad55eea6d37e60  BIN/BCC32.EXE     Borland C++ 5.3 (745,472 bytes)
      1036d07fc7444551ba931c48f3266b746484421629be1bc73bf02684532ab06c  BIN/ILINK32.EXE   Turbo Incremental Linker 3.0
      b0f84d13ba8e059741835506bb854d0004f1907197d429ac6928d338c8dce927  BIN/ILINK32.DLL
      dfd0e573e4669d45c0f09fbf5c6a05f46bbededda405f2ad0590c878686f3a0f  LIB/C0X32.OBJ
      1d1e8969376880df532ba942c9f985e09f1af46c06167b0357904ef5ead46f13  LIB/C0W32.OBJ
      58d2ba6263a5199a3896bfc738a5879c47cdfde71fdbb865516010be0fad3e59  LIB/CW32MT.LIB
      b5b683d3229d46114b33c7d6929bb92fcefd125ae77e9773f40362ee78315182  LIB/IMPORT32.LIB

  With the game's compiler the tools do not come out (measured 2026-12-16 on `extract.exe`: its own
  `main` matches, 17 KB of the runtime is not in `<bc5>/LIB/cw32mt.lib`, and 27 of the engine's Core
  functions differ in a way no source form or option of 5.02 gives: a member loaded to a register
  and tested where 5.02 compares memory, a loaded value read again). With this one they do: `extract.exe`,
  `vtList.exe` and `vt.exe` are built byte for byte (2026-12-16; README.md, "The volume tools"), the engine's
  sources unchanged, from the tree above as `<bcb3>` (its `INCLUDE/` and the rest of `BIN/` and `LIB/` as the
  CD has them).
- **Microsoft Visual C++ 6.0**, debug builds: `Zed.exe` and `matilda2.exe`. Linker version 6.0, the
  imports `MFC42D.DLL` and `MSVCRTD.dll` (the debug MFC and C runtime), and a Rich header whose C and
  C++ objects are of compiler build 8168, Visual C++ 6.0 as first released (12.00.8168). The older
  builds in `<tribes>/darkstar/Toolbin` are Visual C++ 5.0's (`Zed.exe`, linker 5.10, build 7303, with
  `MFC42D.DLL` 4.21.7303 beside it; `matilda2.exe`, linker 5.0) and `matilda.exe` Visual C++ 4.2's.

The studio's tree says the same of its Microsoft tools: `<tribes>/darkstar/Tools/MakeFile.mak` builds the
Borland tools and leaves three out under the comment "requires MSVC++ IDE" (`Matilda`, `Mcu`, `zed`);
those have Developer Studio projects in place of the studio's make files (`Tools/zed/Thred.mdp`,
`Tools/Matilda/matilda2.mdp` and the generated `matilda2.mak`, `Tools/Mcu/Mcu.mak`; the exporter's
`3DMax/PB3Dexp/pb3dexp.mdp`). They link the engine built by the Microsoft compiler: `makes/BUILTINS.MAK`
loads `makes/MSVC.MAK` when `COMPILER` is `m` (`cl.exe`, `/Zp4 /GR`, debug `/Od /Zi /MDd`), the engine's
make files copy the `.pdb` files for that case, and `matilda2.mak` links `dmcore.lib`, `dmts3.lib`,
`dmgfx.lib`, `dmgfxio.lib`, `dmdgfx.lib`, `dmitr.lib` and `dmgrd.lib`, the debug Microsoft libraries,
with `/MTd /Zi /Od /Gm /Gi` (the file here imports the runtime DLLs, so its build used `/MDd`). So
`Zed.exe` and `matilda2.exe` are expected to hold the engine as Visual C++ compiled it, without
optimisation. The rebuild of that tree on this machine has no Microsoft compiler (its README lists adding one
as open), so nothing there builds them. Measured on `matilda2.exe` (2026-12-16): it is so, and more exactly
Matilda `/GB /Zp4 /MDd /GR /GX /ZI /Od` with `/Gd` (not the make file's `/Gz`) and the engine `MSVC.MAK`'s
`/Zp4 /GR /Od /Gd /Zi /MDd`, not optimised and not compiled with /Gy. The compiler is Visual Studio 6.0's,
`<vc6>` (`VC98/` and `MSDEV98/`; the files' hashes are in README.md, "What it needs").
