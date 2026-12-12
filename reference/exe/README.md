# Every released Starsiege.exe

`Starsiege_1003_ssp.exe` is the target: the executable `ssm` and the CI build are measured against
(sha256 `7dde1c9c...c185b`). The others are kept to say what that target is and to check it.

| file | version | built | sha256 | how it was obtained |
|---|---|---|---|---|
| `Starsiege_1000_dynamix.exe` | 1.000 | Feb 20 1999 | `42569d34...` | retail Disc 1, `data1.cab` (archive.org, Dynamix PC CD Image Collection: `Starsiege (USA) (Disc 1) (Buddy)`) |
| `Starsiege_1002_dynamix.exe` | 1.002 | Apr 10 1999 | `00177f0d...` | 1.000 + Sierra's `s1to1002.exe` |
| `Starsiege_1003_dynamix.exe` | 1.003 | Jun 7 1999 | `6063265a...` | 1.002 + `s1002to1003usa.exe`; 1.000 + `s1000to1003usa.exe` gives the same file |
| `Starsiege_1004_dynamix.exe` | 1.004 | Aug 13 1999 | `a77e83e2...` | 1.003 + `s1003to1004_usa.exe`; the same file is on Sierra's later CD (`Starsiege (USA) (v1.02)`, `OEM_Source_Files`) |
| `Starsiege_1003_ssp.exe` | 1.003, edited | Jun 7 1999 | `7dde1c9c...` | Starsiege Players' `Starsiege - Update (SSP 7-1-2021).zip`, `Starsiege.exe` |
| `Starsiege_1004_ssp.exe` | 1.004, edited | Aug 13 1999 | `59f6d94e...` | the same zip, `Starsiege_1004.exe` |

Full hashes are in `SHA256SUMS`. There was no 1.001: Sierra's 1.002 patch upgrades from 1.000.

The patches are Sierra's RTPatch updates, from install.starsiegeplayers.com
(`Disc Images/Starsiege/Patches/`) and, for 1.003 to 1.004, from archive.org's `ftp.sierra.com`
backup. They were applied under wine in a network-less container, and each reported its own
verification as passed. The 1.002 and 1.003 patches in the archive.org backup have their ends zero-filled
and do not apply.

## The Starsiege Players edit

The community's builds differ from Dynamix's in 46 bytes: two copies of one name in the table of
OpenGL entry points the game looks up, Dynamix's `wglGetDefaultProcAddress` written over as
`glGetTexLevelParameteriv` (presumably a compatibility fix). The rest is Dynamix's, byte for byte.
Both builds come from the same sources. `src/engine/Dgfx/code/glLoader.cpp` selects the name in its
`wgl` name table: the edited one by default, Dynamix's with `-DSTARSIEGE_DYNAMIX` for that file
(the ssm config's `file_flags`), with that config's `exe` set to `Starsiege_1003_dynamix.exe`.
`python3 scripts/ssm_config.py ssp|dynamix --bc DIR --wine-template DIR` writes either config. Each
build is then identical to its own original, and since only that file's flags differ, the two share
every other object. The table's second copy is not in the source: it is in
`p_scane.asm`'s `_DATA` that no record writes, where ilink32 left a copy of an earlier buffer. The
link stamp sets those bytes from the configured original, so it follows the choice of `exe`.

## Checking

    python3 reference/exe/verify.py [--target ssp|dynamix] [BUILT.exe]

checks every hash, that each SSP file differs from Dynamix's only by that edit, and, given a built
executable, that it is the target's 1.003 byte for byte. The CI workflow builds both variants and
runs it on each linked image.
