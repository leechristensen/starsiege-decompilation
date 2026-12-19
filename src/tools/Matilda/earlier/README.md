# Matilda: the text before the last build

These three files are not what `matilda2.exe` is judged against. They are a revision no source tree keeps: the
text of `gfxPreviewWind.cpp`, `matilda2Dlg.cpp` and `Mledit.cpp` as it was at the last FULL link of `matilda2.exe` (Feb 23 1999, 22:52:59 UTC by the debug directory's stamp), thirteen
minutes before the three files were changed, compiled again and linked incrementally into the image we have
(23:05:36, the COFF header's stamp). The real, final text is `../code/`; `ssm.json`'s `msvc.project` names this
directory as the first build's `texts` (`ssm/msproj.py`, `ssm/mslink.py`, "The link history";
`reference/MSLINK.md` has LINK.EXE's rules used below and how each was established).

Each file is `../code/`'s with one kind of line changed, at the four places the code tests what
`ResourceManager::load` returned:

    gfxPreviewWind.cpp:196   if (obj && obj->resource) {         here:  if (obj->resource) {
    matilda2Dlg.cpp:380      if (!obj || !obj->resource) {       here:  if (!obj->resource) {
    matilda2Dlg.cpp:762      if (!obj || !obj->resource) {       here:  if (!obj->resource) {
    Mledit.cpp:683           if(!obj || !obj->resource) strcat   here:  if(!obj->resource) strcat

## What is evidence

- **These four lines, in the studio's own earlier build.** `<tribes>/darkstar/Toolbin/matilda2.exe` is an older
  build of the same program (Visual C++ 5.0's LINK 5.00, May 12 1998, a debug build whose `__FILE__` strings are
  `E:\darkstar\Tools\Matilda\Code\..`; read, never run). The project calls `ResourceManager::load` (0x0040fce9
  there, `this` = `rm` at 0x0045aca8) at exactly four places, the same four functions, and at each one the
  result is stored and its `resource` (+0x1c) tested at once, with no test of the pointer itself:
  `gfxPreviewWind::Refresh` 0x00402dcf `mov [ebp-0x34],eax; mov edx,[ebp-0x34]; cmp dword [edx+0x1c],0; je`
  (the `else` clears the surface), `CMatilda2Dlg`'s two at 0x00404cc2 and 0x00406490 (`cmp dword [reg+0x1c],0;
  jne`, then `MessageBox`), `MaterialListEdit::szNameOfMaterial` 0x00409434 (`cmp dword [edx+0x1c],0; jne`, then
  `strcat( .., " *not in matlist dir*" )`). That is this directory's text, `if (obj->resource)` and
  `if (!obj->resource)`, line for line.
- **Why the last build added `obj &&` / `!obj ||`.** The May 1998 `load` (0x0040fce9) returns NULL only for a
  NULL name: a name the dictionary lacks is added (an entry made from the name, `this+0x6c`'s insert) and
  loaded, so the pointer was never NULL. The Feb 1999 `load` the image links (`src/darkstar/Core/code/
  resManager.cpp`, MATCH at 0x00410591) returns NULL when `find` finds nothing and when the entry is neither
  a file nor a volume block. The tests of `obj` are the guard that change asks for; the four functions that
  grew are the four that call `load`, and nothing else in the sixteen files grew.
- **An earlier text existed, in exactly these three files.** A full incremental link (LINK.EXE 6.00) gives each
  function of a project object the room `size + size / 4`, the next function at a multiple of 16; a later
  link keeps the rooms and writes a changed function into its own. Four functions of the original have 16 bytes
  less room than their size gives: `gfxPreviewWind::Refresh` (560 bytes, room 688), `CMatilda2Dlg::
  OnEditasTexture` (583, 720), `CMatilda2Dlg::OnDblclkMaterialList` (960, 1184) and `MaterialListEdit::
  szNameOfMaterial` (1343, 1664). Every other function of the sixteen files has the room of its size.
  Independently, the image's `__FILE__` strings say the last build compiled `gfxPreviewWind.cpp`,
  `matilda2Dlg.cpp` and `Mledit.cpp` and nothing else: `matilda2Dlg.cpp`'s is in lower case, which under `/ZI`
  with the project's one automatic precompiled header (`/YX"stdafx.h"`) happens only when it is compiled right
  after `gfxPreviewWind.cpp` with no `matilda2.cpp` between them (`ssm/msproj.py`).
- **The four functions are the four that call `rm.load`**, one call each, and no other function of the project
  calls it.
- **Their sizes then, from the rooms**: the sizes whose room is the original's are Refresh 539..551,
  OnEditasTexture 564..576, OnDblclkMaterialList 936..947, szNameOfMaterial 1320..1331.
- **Their sizes then, closer, from where the original's `.text` group ends.** The full link pads the group to
  `A + 25 (A - B) / 100 + 0x1000 - B`, with `A` its laid-out size and `B` its contributions' quarters (`size /
  4` each, and a part that does not depend on the sizes); `.text$x` follows at a multiple of 16. Read out of
  this history's first link: `A` 0x41910, `B` 0x2d76, the group's end 0x4f680 exactly, the original's `.text$x`
  at 0x00450680. One quarter fewer moves the end to 0x4f681 and `.text$x` 16 bytes later; up to twelve more
  keep it. The four quarters' sum (848 here) must therefore be at least 848, and the rooms allow at most 849
  (each at the top of its range): Refresh 544..551, OnEditasTexture 572..576, OnDblclkMaterialList 940..947,
  szNameOfMaterial 1324..1331, and at most one of them in the lower quarter of its range (544..547, 572..575,
  940..943, 1324..1327).

## What is not

- **The text itself.** Any earlier text of the three files that compiles to the same sections in the same order
  with the same data sizes, every other function the size it has now, and those four functions inside the
  sizes above, links to the same final image, byte for byte: the first link's layout depends on the earlier
  objects through the rooms, the group's end (`A` and the quarters) and the `.textbss` reserve (which counts the
  rooms of these functions, none of them the last of its group), and the last link writes the final objects'
  bytes into that layout, int3 after a function in its room. That is LINK.EXE's rule, read from the linker and
  measured (`reference/MSLINK.md`); it is why the earlier text need only be right in what reaches the layout.
- **That nothing else changed between May 1998 and Feb 23 22:52.** The older binary is another compiler and an
  older text elsewhere; what it shows is these four tests. That they were still so at the full link is what
  the rooms and the end of `.text` say (above), not a line-by-line proof: any text in the class gives the same
  image. This text gives 550, 574, 947 and 1330 bytes (quarters 848; `.data` and `.rdata` the same sizes, the
  `THIS_FILE` string in the case of a file that used the precompiled header). The other one-line reading, the
  final text without the test of `obj->resource` (`if (obj)`, `if (!obj)`), gives 548, 571, 944 and 1329
  (quarters 847): the rooms come out right and `.text$x` 16 bytes late, so it is not what was there; the May
  1998 build has it the other way round as well.
- **How many links there were.** The original's PDB, made on Feb 18 (its signature), counts four links that
  wrote it; this history has two (the count is one of the stamp's fields). The others were before the full
  link, or between it and the last: a link whose functions fit their rooms leaves nothing in the image.
