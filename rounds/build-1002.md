# Task note: the 1.002 build

The tree builds 1.003 and 1.004 byte for byte. It now builds 1.002 as well (Apr 10 1999, two months before 1.003;
Dynamix's own `reference/exe/Starsiege_1002_dynamix.exe`, 3,453,952 bytes, sha256 `00177f0d...52bc`), byte for
byte: 14775 MATCH, 0 open, `file: identical`. Read `AGENTS.md` first: everything there holds, with what follows on
top.

## The version

- `bin/ssm --build 1002 CMD ...` is every `ssm` command against 1.002's original. Its state is `builds/1002/state/`,
  its link order `builds/1002/link.order` (derived with `bin/ssm --build 1002 link --derive-order`, then the hand
  lines it names), its scratch its own.
- The build compiles the version `src/1999-04_1.002/`, whose parent is `1999-06_1.003`: whole copies of the files
  whose 1.002 text differs, nothing else, and in `version.json` the files 1.003 has and 1.002 does not (the mission
  editor's four game files and their headers, `move.cpp`, `lsTexTable.cpp`). A copy's text is the parent's except
  for the change itself; a line an `AssertISV` passes keeps its number (blank lines, never `#line`). Never change a
  1.003 or 1.004 file for 1.002, and write no version conditional.
- The change is the studio's, not a compiler puzzle: `bin/ssm --build 1002 diff FILE NAME` is our 1.003 text against
  1.002's bytes. Write the earlier form a programmer had (a command not yet added, a test not yet there, an older
  helper); names from `<tribes>`, the shipped scripts, or what the code does, with the evidence in the comment.
- `<tribes>` is the only Tribes text to use.
- RemapArt's engine (`src/1999-02_remapart`) hangs off 1.002 since 2026-12-16 (it shares 1.002's `PERSIST.CPP` and
  `g_font.cpp`). texTable's (`1999-05_textable`, a debug build) stays on 1.003: its copies of those two differ in
  comments, which move its asserts' lines.

## Gates

    bin/ssm --build 1002 scan --check --base START     # 0 open, +0, -0
    bin/ssm --build 1002 link; bin/ssm --build 1002 image     # file: identical

and, for any file another build reads, every other build as README.md lists them (0 open, +0, -0, identical).

## What the 1.002 bytes showed (2026-12-16)

- **Virtual scroll steps.** 1.002's `Control` has two virtuals more, `scroll_Line_H`/`scroll_Line_V` (slots 0xbc,
  0xc0), which the older pixel `ScrollCtrl` calls on the content's last child; the lists override them as inlines
  in their class bodies (`ssShellControls.h`, `ssGuiActiveList.h`), which ilink32 lays out in the first module that
  defines each. `GuiTextList`'s override is its `.cpp` function 1.003 calls `getRowHeight`; the relocation table's
  order said so (`ssm image --relocs`: "its own segment and Control::scroll_Line_V are one target").
- **`simInput.cpp`'s key table** is spelled out (lower, upper, name) as `<tribes>` has it, with no name for the
  keypad's decimal; 1.003 left it zero for the `defineKey` script calls. `altHeldEventCount` sits before it.
- **`stdlib.asm`** has no `__ftol` of its own yet (the runtime's `ftol.ASM` is linked) and no `.data`; it needs a
  `.code` line before its `segment virtual`, or TASM32 5.2 crashes under wine (the link now says so).
- **simVolumetric's five frames** (drawCube, write, packUpdate, inspectRead, inspectWrite): `home()` aligns a class
  home under 4 bytes (a `BitSet16` temporary) by the type record's byte +1, which under `-v` holds whatever the
  compiler's state left there: a gap of 0x30 bytes in 1.002, 0x70 in 1.003, moved by any declaration or function
  earlier in the unit (and other under `-S`, so `alloc --frame` shows another value). No source form gives it; one
  stand-in member in 1.002's `bitstream.h` (`hasError`; 1.003's copy has two) does, as for 1.003.
- **Link order:** `ts_template.cpp` after `ts_shadow.cpp`, `stdlib.asm` after `netPacketStream.cpp`,
  `darkstar/Dgfx/code/g_contxt.asm` after `b_blit.asm` (its `_DATA`, `_gfxPDC`, follows b_blit's; its one byte of code takes
  no room).

## The last two

Nothing is open. The two functions that were, and what each took (HANDOFF.md, "2026-12-16 (later): 1.002's last
two", has the mechanism):

- `SimGui::ScrollCtrl::read` (0x005cc298): the original keeps the format's fifth flag, which 1.002's class has no
  member for, in a stack home (`mov [ebp-0xa],dl`); a `bool` local's store is dropped (3 bytes short, and every
  module after it 4 bytes early). The flag is read into a scratch byte, `BYTE temp; sio.read((bool *)&temp);`,
  declared right before the read, as `Control::read` has its `BYTE temp2;`. Among the forms that keep the store
  (`UInt8`, an array of one, a one-member struct, `volatile`) the choice is by the programmer's style; the bytes do
  not tell them apart.
- `SimGui::HudMtrWeapDisplay::onPreRender` (0x00520804): the function declares all eight layout values `onRender`
  does, `baseline` and `headerGap` unread. They emit no code and fill the optimizer's 32-slot expression list,
  so the sum after them gets no slot and `m_extraCount` is read again (`imul esi,[eax+0x2e8]`); the sum itself is
  1.003's, `( rowGap + rowHeight ) * ( size + 1 ) + rowGap`. 1.003 and 1.004 match with the two or without.
