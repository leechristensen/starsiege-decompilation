# The master server: `mstrsvr.exe`

The studio's master server: game servers send it heartbeats, clients ask it for the list of servers
(`Scripts/master.cs` names the masters, officially `ss1m1.masters.dynamix.com:29000` and its two
siblings; the client's side is `src/engine/Sim/code/netCSDelegate.cpp`). It did not ship with the
game. This copy was passed around for community-run masters (its readme explains how to set one up;
the MiniMaster's readme dates the official masters' first outage to January 2002):

| file | bytes | sha256 |
|---|---|---|
| `mstrsvr.exe` | 17,920 | `d356d75cdbc91e4e1c3e75a69d81792602fa57a54ac831d9026689aea00c8a6f` |
| `mstrsvr.cfg` | 1,041 | `98137796bcdf45bf43b573172ad8dc1da4e6b9269b925a50b0c69121b0f83808` |

## Where it came from

`master_server.zip` (151,394 bytes, sha256
`34c804d7755f74cfefefa324d5ecdcb31e155b0f57330b20e41d7e9f4fb19f27`), in the Starsiege Players'
download index, `https://install.starsiegeplayers.com/` (found by the index's search for
`master_server`; the file is dated 2018-10-25 there, its four members 2018-10-24), fetched
2026-12-15. The zip holds `mstrsvr.exe` and `mstrsvr.cfg`, kept here unchanged, a `readme.txt` on
setting up a community master (not kept), and `cw3230mt.dll`, Borland C++ 5.02's runtime DLL, byte
for byte `<bc5>/BIN/cw3230mt.dll` (not kept; the program needs it beside it to run). `mstrsvr.cfg`
is the configuration as distributed (port 29000, a placeholder name and message); the studio's own
is `<tribes>/darkstar/Tools/MasterServer/exe/mstrsvr.cfg`. No other copy and no other build of the
program was found (archive.org's catalogue and its mirror of the publisher's FTP site, the Wayback
Machine's captures of the community's sites, 2026-12-15).

Why it is taken to be the studio's, and Starsiege's:

- its source is in the studio's tree: `<tribes>/darkstar/Tools/MasterServer` (its make file carries the
  studio's copyright line; `code/mstrsvr.cpp`, `servcmd.cpp`, `servlist.cpp`, `servlog.cpp`), a later revision of the same four
  units, and those sources, taken back to this revision (below), compile and link to this file byte
  for byte with the game's compiler and linker;
- it speaks the game client's protocol: packets of version `0x10` with the 8-byte header `version,
  type, packet_num, packet_tot, key, id`, which `src/engine/Sim/inc/netCSDelegate.h` declares with
  the comment that the struct shadows the master server's, the same in 1.003 and 1.004; nothing in
  it asks which game is calling;
- it is set up for Starsiege: the distributed configuration listens on port 29000, the port
  `Scripts/master.cs` names, and the readme speaks of `master.cs` and of "the infinite spawn tool
  that comes with Starsiege".

## The build

The sources are `src/tools/MasterServer/{code,inc}` (the view's `tools/MasterServer`; the studio's tree had them as
`Tools\MasterServer` beside the engine's libraries), built as `bin/ssm --build mstrsvr CMD`: `scan`,
`link` and `image` end in `file: identical` (README.md, "The master server"). The
studio's make file builds it as a console program against the runtime DLL (`CONSOLE`, `DYNAMIC`,
`OPT`): the engine's compiler flags with `-D_RTLDLL -x`, linked `-Tpe -ap c0x32.obj` with
`import32.lib cw32mti.lib`. Of the make file's four programs only `mstrsvr.exe` has an original here;
`testgame`, `testspy` and `parse` are left out.

## What this revision is

`<tribes>/darkstar/Tools/MasterServer` is a later revision of the same four units. The binary's
differs from it in these places, each read from the original's code:

- `ServCmd::get_input` has no `Sleep(5)` in its polling loop: the program takes a whole processor,
  which is what the community's MiniMaster was written to avoid;
- `process_socket` reads `GetTickCount()` at each use (the later source reads it once, into `time`),
  sets `addr_len` again before each `sendto`, prints the `Sending N packets out of M` line the later
  source has commented out, and does not reset the list's fill index;
- a heartbeat from a server waiting for verification does not time the verification list out, and
  `GAMESVR_REPLY` is taken without the later checks of the game type byte and of the per-address
  server limit;
- `ServerList::UpdateServer` returns nothing (later: `bool`, true when the last beat is under 200 ms
  old), and `ServerList::TimeoutList` tests `time - timeout > cur->beat` and steps to `cur->next`
  after deleting `cur` as well (later: `time - cur->beat > timeout`, with an `else`).
