# Zed: a stand-in for the text before the last build

`THREDView.cpp` here is not what `Zed.exe` is judged against, and it is not known to be the studio's text. It
stands in for whatever Zed's objects were at the last FULL link of `Zed.exe` (Apr 8 1999, 22:03:44 by the debug
directory's stamp), 41 seconds before the last, incremental link (22:04:25, the COFF header's). The real, final
text is `../THREDView.cpp`; `ssm.json`'s `link.history` names this directory and the two files the last build
compiled again (`ssm/mslink.py`, `earlier_objects`; `reference/MSLINK.md`, sections 3, 4 and 7).

It is `../THREDView.cpp` with one kind of line changed, twice, in `CTHREDView::DrawSolid`:

    THREDView.cpp:4719, 4733   pairs[i].fVertexIndex = rc->getPointArray()->addPoint(in_point);
                        here:  pairs[i].fVertexIndex = rc->getPointArray()->addPoints(1, &in_point);

(`PointArray::addPoints( int, const Point3F * )` is the engine's own, in `dmts3`, linked either way.)

## What is evidence

- **That the full link's sum was smaller.** LINK.EXE 6.00 reserves `.textbss` as half the sum of the `.text`
  contributions at the last full link, a discarded duplicate COMDAT counted at its own size, and an incremental
  link keeps it (`reference/MSLINK.md`, 3 and 4). The original's `.text` VirtualSize is 0x173480: the full link's
  sum was 0xf5801..0xf5a00, against 0xf5c77 for the final objects, 0x277..0x476 bytes smaller. Every room, the
  group ends, the imports and the thunks are the final link's, so what differed is the discarded copies alone.
- **That `THRED.cpp` was compiled after the full link.** Its about box's `__TIME__` (15:04:20 local) is between
  the two links. So `THRED.cpp` is in `rebuilt` with its own text. Its own discarded copies (83 bytes) cannot
  make the difference (the sum would be 0xf5c07 at most), so at least one other file was compiled again.

## What is not

- **Which other file, and what its text was.** Nothing in the image names it: a relinked object leaves only
  what it changed, and the rooms are the final sizes'. This file is chosen as the smallest change of one kind:
  ONE function of ONE file whose earlier text did not yet call ONE inline function, so that the inline and what
  only it kept alive had no copy in that object, the function's room staying what it is. Of every such
  (function, inline) pair of Zed's 57 objects, exactly one gives a sum in the window: `DrawSolid` without
  `PointArray::addPoint` (803 bytes for 799, the same room of 1008; nine discarded copies, 1,059 bytes, fewer:
  `addPoint`, `Camera::transformProject`, `Vector<TransformedVertex>`'s `resize`, `increment`, `operator[]` and
  `size`, `TransformStack`'s conversion, `RenderContext::getCamera`, `Vector<TMat3F>::last`), which takes the
  sum to 0xf5817 and the reserve to the original's 0x7ad00. The `addPoints( 1, &in_point )` wording is ours: any
  text of `DrawSolid` with no call to `addPoint` and of 795..807 bytes leaves the same sum and rooms (this one
  measured: its object's `.rdata` is 126 bytes shorter, and the incremental link lays the final one out as the
  original has it).
  Changes of other shapes (two files, two inlines, a header) were not enumerated beyond this; one header-only
  change of one inline (a call removed from it, its room kept) fits nowhere among the studio's headers
  (2026-12-18: of every such pair two fit the sum; one is MFC's own `CArray::SetAtGrow`, the other `ts_camera.h`'s
  `Camera` constructor without its `push_back`, compiled 25 bytes shorter, outside its room).
- That nothing else of Zed's sources differed at the full link: a change that leaves the rooms, the data and
  the discarded copies as they are leaves no trace.
