# Task note: the 1.000 build

The same tree is to build retail 1.000 (Dynamix, 1999; `reference/exe/Starsiege_1000_dynamix.exe`, sha256 `42569d34...a8a298`).
Everything in `rounds/build-1004.md` holds, with these differences:

- `bin/ssm --build 1000 CMD ...`; state `builds/1000/state/`, link order `builds/1000/link.order` (a copy of 1.003's until
  `ssm --build 1000 link --derive-order`), its own scratch. `functions` is set to `""` on purpose: an omitted key would
  inherit 1.003's function starts.
- 1.000 exists only as Dynamix's release (no Starsiege Players edit), so the build carries glLoader.cpp's
  `-DSTARSIEGE_DYNAMIX` in its own `file_flags`: the `ssp` and the `dynamix` config build it alike, and
  `scripts/ssm_config.py` leaves its `exe` alone (it rewrites only a build whose exe is the release's ssp file).
- Guards are `#if STARSIEGE_VERSION == 1000` / `!= 1000`, never ordered: the default build defines no macro (0), so
  `< 1003` would be true in 1.003 as well. Keep each conditional as small as the change; never two copies of a function.
- Markers: `//@1000 0xVA` on a line of its own; `//@ 0xVA` and `//@1004` are other builds' and are not touched.
- Gate before every commit: `bin/ssm scan --check` and `bin/ssm --build 1004 scan --check` stay 0 open, +0 -0;
  `bin/ssm --build 1000 scan --check` shows the gain. `rounds/merge.sh` already loops over every build in `builds`.
- Not yet: a CI row and `reference/exe/verify.py` for 1000 (the image is not identical yet; verify.py's
  "which other target is it" loop would open a Starsiege_1000_ssp.exe that does not exist: skip missing files there).

Baseline (this branch's first commit): 14971 MATCH 214 REF 665 DIFF 195 LOST 194 EXTRA (1268 open), .text 82.20%.
Of 690 DIFF rows (589 addresses), 309 were layout and 280 code (`scripts/build_changes.py`). The most common layout pair
by far was a SimGui::Control vtable 8 bytes shorter (0x10c -> 0x104, 0x100 -> 0xf8, 0xd4 -> 0xcc, ...): 1.000's Control
has two scroll virtuals, not four. Writing that one header change took the build from 1263 to 798 open.
