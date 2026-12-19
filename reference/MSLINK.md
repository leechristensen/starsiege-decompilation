# LINK.EXE 6.00's incremental link, and what it keeps of a program's history

What Microsoft's linker (Visual C++ 6.0's `LINK.EXE` 6.00.8168, `VC98/BIN`, sha256 `08d3a4c9...57e7`) does with
`/incremental:yes /debug`, the flags `matilda2.exe` and `Zed.exe` were linked with, and why an incrementally linked
image is a function of the links before it as well as of its objects (2026-12-17). `ssm link` for the two
Microsoft builds is written from these rules (`ssm/mslink.py`: `room`, `group_end`, `textbss`, the link history;
`ssm/msproj.py`: the project's builds). Each statement says how it is known: **read** (from LINK.EXE's
disassembly; the addresses are in that file), **observed** (under `winedbg --gdb` at those addresses, in the
real links), **measured** (small programs compiled and linked, their maps and bytes read; nothing linked is
run). The probes are `reference/mslink/probes.py` (`rooms`, `pad`, `relink`, `stamps`, `textbss`, `dups`, `libfull`,
`bss`, and `sum BUILD`, the observation of a build's own sum);
`scripts/test_coff.py`'s `test_rules` checks mslink.py's statement of them against the values below.

## In short

- A full incremental link lays out each function of a command-line object in a room of its size and a quarter
  more, ends each code group with a pad of about a quarter of its code plus 4 KB, and reserves an
  Edit-and-Continue area (`.textbss`) of half the code. A later link keeps all three and writes each changed
  function into the room it has.
- So the image keeps the sizes of the functions at the last full link. `matilda2.exe` has four functions whose
  room is that of a size 10 to 13 bytes smaller than theirs: an earlier text, linked in full thirteen minutes
  before the last link. With a stand-in for it (`src/tools/Matilda/earlier/`, whose README bounds the class of
  texts that give the same image), `ssm link` runs the two links and every function's address and room is the
  original's.
- An object is relinked only when both its file time and its COFF time stamp changed.
- `.textbss` counts duplicate COMDATs the link discards (at their own size, no quarter), and a relink keeps the
  full link's: `Zed.exe`'s is 0x200 smaller than a full link of its final objects gives, a full link 41 seconds
  before the last one. Its sum was 0x277 to 0x476 bytes smaller then; the one object the image names as rebuilt
  after it, `THRED.obj`, can take at most 0x70 off (section 7), so other objects changed too, and nothing in the
  image says which. Reproduced through a stand-in (2026-12-18): `THREDView.cpp`'s `DrawSolid` not yet calling the
  inline `addPoint` (`src/tools/Zed/earlier/`), the one change of its shape that fits; Zed is the original byte for
  byte.
- Not the linker's: the order of a translation unit's `.bss` is cl's, a hash of the symbols' names, and a
  guard's name carries a counter that each static data member declared before it advances. The 3 REF of
  matilda2 and 5 of Zed were that order, and a counter one or two higher gives the original's layout exactly.
  Zed's `g_font.cpp` matches with the count matilda2's lacks one of, so the headers differed between the two
  builds: stand-in declarations (`src/darkstar/README.md`) make both MATCH; which ones the studio had is not
  known.

## 1. The room of a function (measured)

A function of a command-line object (one COMDAT section, `/ZI` implies `/Gy`) is laid out at a multiple of 16,
and the next contribution of the group at the next multiple of 16 after its size and a quarter of it:

    room(s) = (s + s / 4 + 15) / 16 * 16          (integer division)

`probes.py rooms`: 17 functions of 16 to 1016 bytes, every room as the formula, `s = 128` (160) and `129` (176)
on either side of a step. A library member's function gets no quarter: its size to 16 (21 -> 32, 66 -> 80). In
matilda2's and Zed's links every function of the projects' objects has the room of its size, but the four
below. The sizes a room comes from: `mslink.sizes_for_room` (688: 539..551; 720: 564..576; 1184: 936..947; 1664:
1320..1331). `ssm image` lists a function whose room differs from the original's with that range.

## 2. The end of a code group (read, observed, measured)

After laying out a group of a code section (`.text`, `.text$x`), the full link pads it (0x0044143b..0x0044152f,
code groups, kind 0x20):

    pad = 25 (A - B) / 100 + 0x1000 - B            (none if that is not positive)

with `A` the group's laid-out size, the last contribution's quarter included, and `B` its contributions' quarters
(`s / 4` each) and a part that does not depend on the sizes (in `probes.py pad` a constant 15; in the first toy 25
for five functions; 6 more per function of 16 bytes). Data groups use 20% and 0x100, or 10% and 0x200
(0x004414e3, 0x00441503); they were not needed. The next group starts at the next multiple of its alignment
(`.text$x`: 16, measured). Observed in matilda2's first link: `.text` `A` 0x41910, `B` 0x2d76, the group ending
at 0x4f680, which is where the original's `.text$x` starts (0x00450680); a full link of the final objects gives
`A` 0x41950 (four rooms 16 bytes larger), `B` 0x2d82 (their quarters 12 more). `probes.py pad`: one function of
116..131 bytes before a fixed one, the group's end as the formula at every size, falling by one or two bytes
while the room stays and jumping at the room's step.

So a group's end depends on its functions' quarters as well as on their rooms: one quarter fewer in
matilda2's four functions puts `.text$x` 16 bytes later, up to twelve more leave it.

## 3. The Edit-and-Continue reserve (read, observed, measured)

`.textbss`, the room for functions an Edit-and-Continue session adds, follows the last code group. Its size
(0x004426d0) is half a sum taken over the image's section `.text`, both its groups (`.text` and `.text$x`), and
no other (0x004092d0: each group aligned, each contribution of non-zero size aligned to its own alignment and
its size field added; the total rounded up to the file alignment, 0x200), or 0x10000 when that sum is at most
0x20000. The size field is a command-line function's `s + s / 4`, a library member's `s`, and a duplicate COMDAT
the link discards its own `s`, no quarter (its characteristics carry 0x800, LNK_REMOVE; a zero-size
contribution is not aligned). Observed (`probes.py sum zed`: LINK.EXE under gdb at 0x004093e5 and 0x00442708,
each contribution with its module, the running total checked against LINK.EXE's at every step): Zed's 5,096
contributions, 1,125 of them discarded copies (85,559 bytes), sum 0xf5c77 -> 0xf5e00 -> 0x7af00, its map's
`.textbss`. Measured (`probes.py textbss`): an inline function's second copy, which the link discards, counts
(0x16000 with one copy, 0x16600 with two); and a relink that adds that copy keeps 0x16000: the reserve is the
last full link's. `probes.py dups`: a discarded copy of 3,000 bytes adds 0x600 to the reserve (its own size;
with its quarter it would be 0x700 or more), and it does not count in the group's pad (2): the group's end
moves by the calling function's own room alone.

## 4. What a later link does (measured)

- **Which objects it takes as changed**: only an object whose file time (in whole seconds) AND whose COFF
  header's time stamp both differ from those of the link before. `probes.py relink`: the four combinations;
  only the one with both changed is relinked. A rebuilt object normally has both; a copy made in the same second
  or with the old stamp is left as it was, silently. `ssm link` gives each later build's objects a file time two
  seconds after the newest of the link before, msproj.py starts each build in a later second (so the stamps
  differ), and a link that changes nothing is named.
- **A changed function** is written at its old address, in its room, and the rest of the room is int3 (`probes.py
  relink`: a function from 216 to 206 bytes, 66 bytes of 0xcc after it): nothing of the earlier code survives.
  One that no longer fits is moved to the end of its group, into the pad (observed once, in a scratch probe: the
  first function grown past its room laid out after the group's last function, at the next multiple of 16).
- **The rooms, the groups' ends and `.textbss`** are the full link's (above).
- **A changed library makes the next link a full one** (`probes.py libfull`: a member rebuilt and the library
  written again; the next link sets the debug directory's stamp, which only a full link does). So a link that is
  incremental had the libraries of the full link before it.
- **Relinking an unchanged object leaves no trace**: Zed's final objects linked in full, then `THRED.obj`, and then
  `THREDDoc`, `Light`, `LightView` and `MainFrm`, each with a new COFF stamp and file time, linked incrementally
  (the PDB's age 1, 2, 3): the image is the full link's byte for byte outside the stamped fields (2026-12-17, a
  scratch script). What a relink leaves is only what the object changed.
- **The time stamps** (`probes.py stamps`): a full link sets the COFF header's and the debug directory's to its
  time, an incremental one the COFF header's alone; the PDB's signature is the time its first link created it,
  and every link that writes it, full or incremental, adds 1 to its age and keeps the signature (a full link over
  an existing PDB too). They are the stamp's fields (`mslink.fields`).

## 5. The order of each DLL's imports (measured): wine's `qsort` is not Microsoft's

**The symptom.** Linked under wine, every DLL's import thunks came out with the original's NAMES in another
ORDER: 664 bytes of Zed's `.idata` (544 of matilda2's) and, through them, every operand that reaches an import
slot (1,888 bytes of Zed's `.text`). No option, object order or library order changed it.

**The cause.** LINK.EXE 6.00 does not order a DLL's imports itself: it calls `qsort`, imported from
MSVCRT.dll, with a comparator that compares the DLLs and calls the thunks of one DLL EQUAL. A quicksort leaves
equal keys in an order that is the algorithm's own, so the import order is a property of the C runtime the
linker runs with, not of the linker or its input. On the studio's machine that was Microsoft's MSVCRT.DLL, whose
`qsort` is the C runtime's QSORT.C as Visual C++ 6.0 shipped it (the middle element swapped to the front, no
median of three, a selection sort for 8 elements or fewer, which rotates three equal elements `a b c` to `b c
a`). Under wine it is wine's builtin msvcrt, a different quicksort (a median of three, another partition): the
same LINK.EXE, the same inputs, another order. Any Microsoft tool that sorts through MSVCRT's `qsort` with ties
(CL.EXE, C1.DLL, C1XX.DLL and MSPDB60.DLL import it too) can differ the same way under wine.

**The fix: the right `qsort`, no tool changed** (`ssm/mscrt.py`). The machine has no Microsoft MSVCRT.DLL, but
the compiler tree has the same function: LIBC.LIB's member `build\intel\st_obj\qsort.obj`. `mscrt.stage`
makes a directory (`<work>/mscrt`) that stands for the tools' `VC98\BIN`:

    LINK.EXE, LIB.EXE, ..   links to the tree's files, untouched
    VCQSORT.dll             LIBC.LIB's qsort.obj, extracted by LIB.EXE and linked by LINK.EXE, exporting `qsort`
    WINECRT.dll             wine's own 32-bit msvcrt.dll, copied under another name
    MSVCRT.dll              no code: an export table forwarding every name wine's msvcrt exports to WINECRT,
                            and `qsort` to VCQSORT (`mscrt.forwarder_dll`; LINK's .def syntax makes no
                            forwarders under wine)

`mscrt.tool` starts a tool from there with `WINEDLLOVERRIDES=msvcrt=n,b`, so the MSVCRT.dll beside it is loaded
(native first; otherwise the builtin wins) by the tool and by every module of the process that imports MSVCRT:
one runtime state, wine's, and one function, Microsoft's. With it every DLL's import order is the original's in
both programs (`ssm image`: "order equal" for all 5 of matilda2's DLLs and all 7 of Zed's), and `.idata` is equal.
The link history (section 1-3) had first been suspected for this; it was not the cause.
`scripts/test_coff.py` checks the stage (the forwarder's exports, `qsort` resolved to VCQSORT).

## 6. Not the linker: cl's `.bss` order (measured)

cl 12.00.8168 lays out a translation unit's uninitialised statics in an order that is neither declaration nor
name order, and that changes when a symbol's decorated name changes (`probes.py bss`): a hash of the names. A
function's static with a constructor has a guard byte named `?$S<n>@<scope>@..`, and `<n>` is a counter of the
unit's generated names, which every static data member declared in a class before it advances (a static member
function does not; an anonymous `enum` does not; `cl /E` bisection: headers' classes advance it by their static
members). So the same function, compiled after one header more or less, can put its guard elsewhere.

- **matilda2, `Dgfx/code/g_font.cpp`** (3 REF: `getCharInfo`, `$E16`, `$E25`). Ours: `bitmap` +0x130, its guard
  `$S21` +0x190, `missingInfo` +0x198, the file's guards `$S17` +0x1a0, `$S26` +0x1a1. The original: `missingInfo`
  +0x190 and the three guards at +0x198, +0x199, +0x19a (seven bytes less, so every later `.bss` symbol 8 bytes
  earlier: the `.data` VirtualSize and 32 bytes of operands in `.text`). With 1, 3, 6, 7, 9, 12 or 13 static data
  members declared after `resManager.h` (of 1..14 tried), all six symbols the original places are at its
  offsets; with 2, 4, 5, 8, 10, 11, 14 not.
- **Zed, `Interior/code/itrbasiclighting.cpp`** (5 REF). The guard of `lightSurface`'s static `map` is at +0x484 in
  ours, at +0x28 (after `line`) in the original, every symbol from `sg_random` on 8 bytes later. With 2, 4, 5 or
  8 declarations after `m_random.h` (of 0..8) the guard is at +0x28; with 2, all 18 symbols the original places
  are at its offsets (the others not compared beyond the first five).

No header the two units include has a static data member more or fewer in Starsiege's engine than in
`src/darkstar` (counted), so the studio's text that advanced the counter is not known. Zed (April 8) compiles
`g_font.cpp` too, and its `getCharInfo` MATCHes with the count as it is and goes REF with one more
(2026-12-17): matilda2's headers (Feb 23) had a declaration Zed's did not. Stood in for
(`src/darkstar/README.md`): one more static data member in `GFXBitmap` in matilda2's own version,
`src/1999-02_matilda2` (`g_bitmap.h`), and two more in `ITRCollision` (`itrcollision.h`) in `src/darkstar`;
the 8 rows MATCH, matilda2's image is the original's byte for byte and Zed's differs in `.textbss` alone.

## 7. What the two originals say about their history

| | matilda2.exe | Zed.exe |
|---|---|---|
| PDB created (NB10 signature) | Feb 18 1999 23:35:54 UTC | Mar 22 1999 19:29:37 UTC |
| last full link (debug directory) | Feb 23 22:52:59 | Apr 8 22:03:44 |
| last link (COFF header) | Feb 23 23:05:36 | Apr 8 22:04:25 |
| links that wrote the PDB (age) | 4 | 29 |

**matilda2.** Four functions have the room of a smaller size: the three files whose `__FILE__` strings say they
were the last build's (msproj.py) hold them, and they are the four that test what `ResourceManager::load`
returned. Their earlier sizes are bounded by the rooms (1) and by where `.text$x` starts (2); the stand-in gives
550, 574, 947 and 1330 bytes and the class it stands for is in `src/tools/Matilda/earlier/README.md`. Reproduced:
`ssm --build matilda2 link` runs the full link and the incremental one, and every one of the 1822 `.text` symbols,
379 `.rdata`, 351 `.idata`, the 288 thunks and every room are the original's; with g_font's `.bss` (section 6)
the file is the original's byte for byte. The four tests are also what the studio's May 1998 build of matilda2
has (`<tribes>/darkstar/Toolbin/matilda2.exe`; `src/tools/Matilda/earlier/README.md`).

**Zed.** Its about box's `__TIME__` is 15:04:20, local time (22:04:20 UTC if the machine kept Pacific time), after
the full link and five seconds before the last: `THRED.cpp` was compiled again between them. What the image says
about that history (2026-12-17):

- **The reserve, from the file itself.** The original's `.text` raw data is int3 up to 0xf8780 (the end of
  `.text$x`'s pad, as in ours) and zero after it, and its VirtualSize is 0x173480: `.textbss` is 0x7ad00 (ours
  0x7af00), not a group end 0x200 earlier. By (3) the full link's sum was 0xf5801 to 0xf5a00 (LINK.EXE rounds
  `((sum - 1) / 0x200 + 1) * 0x200`), against 0xf5c77 for the final objects: 0x277 to 0x476 bytes smaller.
- **What can make it smaller and leave every byte else.** Every function's room is the room of its final size
  (all 4,549 `.text` symbols at the original's address, `ssm image`), so every kept contribution's size field
  (`align16(s + s / 4)` in the sum) was what it is; the `.text` group ends where it does, so the kept functions'
  quarters summed within -5..+7 of theirs now (`group_end`: B 0x1d910..0x1d91c, ours 0x1d915); the libraries
  were the final ones (a changed library forces a full link, 4); no import and no incremental-link thunk is new
  (each DLL's imports and all 1,966 thunks in the full link's order). What is left is the discarded copies, the
  one part of the sum nothing lays out: the full link's objects had 0x277 to 0x476 bytes fewer of them.
- **Which objects.** `THRED.obj` is the only object the image names as compiled after the full link. Its
  discarded copies are two, 83 bytes (`??_H`, the vector constructor iterator, and `makeVersion`); without them
  the sum is 0xf5c07, which rounds as 0xf5c77 does: `THRED.obj` alone cannot give the original's reserve,
  whatever its earlier text was. So at least one other object changed between the two links, and nothing in the
  image says which: a relink of an object leaves nothing but what it changed (4), its functions' rooms are those
  of their final sizes, and no string, case of `__FILE__` (every `/Yu` file keeps the name as given whichever
  build compiled it), funclet order, data order or import names a build. The text changes known from
  `<tribes>` (`reference/tools/README.md`, "Zed": `Light.cpp`, `LightView.cpp`, `THREDDoc.cpp`) are all older
  than the full link: without them five functions have smaller rooms than the image's. Of Zed's own objects,
  thirteen have enough discarded copies to account for the difference alone (`probes.py sum zed`: TextureView
  626 bytes, MatVuDlg, Entity, Matcanvs, ThredParser, LightView, MaterialProperties, Light, RenderCamera,
  ConstructiveBsp, ThredBrush, THREDView, THREDDoc), and any two of many more together.
- **A header changed? (2026-12-18, tested, no.)** Had one header changed between the links, every file including
  it would have been compiled again, `THRED.cpp` among them, and the change would have to add copies of inlines
  the link discards while leaving every kept copy and room. Each of the 525 discarded `.text` copies of Zed's 57
  objects (42,123 bytes; the libraries' 43,436 cannot change, a changed library forcing a full link) was named
  from the objects, every one matched to the dump's contributions in order, and attributed to the header
  defining it. Dropping every discarded copy of ONE symbol fits the window for 9 symbols: 5 are called from the
  files' own functions (`ThredParser.h`'s `WriteString`, `GetKeyInt`, `ts_material.h`'s `MaterialList::
  getMaterial`, `setDetailLevel`, MFC's `CArray<CEntity>::SetSize`), so a header change alone does not remove
  them; 4 only from other inlines (`Vector<Material>::operator[]`, `Vector<int>::resize`,
  `Vector<TransformedVertex>::resize`, `CArray<CLightEmitter>::SetSize`), the header-only form below. That form,
  ONE inline's body without a call it makes now (so that the callee and what only it kept alive have no copy where nothing else calls them, no kept copy
  lost, the inline's room kept), fits for two pairs of all: MFC's own `CArray<CLightEmitter>::SetAtGrow` calling
  `SetSize` (not the studio's header), and `ts_camera.h`'s `Camera` constructor without `fVisibility.push_back`,
  which compiles 25 bytes shorter (439 to 414), outside its room (slack 3). No header fits.
- **Stood in for.** The smallest change of another shape: ONE function of ONE file whose earlier text did not yet
  call ONE inline, its room kept. Of every such pair in the 57 objects exactly one fits the window: `CTHREDView::
  DrawSolid` (799 bytes, room 1008, band 795..807) without its two calls of `PointArray::addPoint` (nine copies
  fewer, 1,059 bytes: the sum 0xf5817, the reserve 0x7ad00). `src/tools/Zed/earlier/THREDView.cpp` writes them
  `addPoints( 1, &in_point )` (803 bytes; the engine's own function, linked either way) and `ssm.json`'s
  `link.history` compiles it and `THRED.cpp` again for a full link, then relinks the final two incrementally
  (`mslink.earlier_objects`). Measured: the object's `.rdata` is 126 bytes shorter, and the relink lays the final
  one out where the original has it; `ssm image`: `file: identical`. Which file the studio changed, and how, is
  not known.
- `<tribes>`'s `Thred.mak` (Developer Studio 4.2's export, older than the April 1999 project) lists
  `THRED.cpp` first; if the project kept that order, its build compiled `THRED.cpp` first, and the other objects
  may be files compiled after it in the five seconds before the link, or a build between the two links that the
  PDB's age (29) has room for. Neither is evidence of which.
