# Borland C++ 5.3: the frame of a small local aggregate

What decides where Borland C++ 5.3 (C++Builder 3's `BCC32.EXE`, 745,472 bytes, sha256 `d0a4999a...7e60`) puts a
local array or struct of 1, 2 or 3 bytes in a function's frame, why `picaNew.exe`'s `png_handle_hIST` and
`png_do_bgr` came out at other stack offsets than the original's, and what configuration gives the original's
(2026-12-17). Every address is in that `BCC32.EXE`. Each statement says how it is known: **read** (from the
disassembly), **observed** (under `winedbg --gdb`, breakpoints and hardware watchpoints), **forced** (a value written
into the compiler's memory and the object judged) or **compiled** (plain compiles, judged against the original).
The probes are `reference/alloc/probes-2026-12-17/frames53.py`.

## In short

- The offset of such a local is computed with an alignment mask that bcc32 takes from a byte it never sets. The
  byte is in a 16-byte record from bcc32's own heap, which does not clear what it hands out, so the mask is
  whatever the block's previous user left there. A compiler bug; the result is still a working frame.
- The heap's history in a compile is a function of the compiler's input, exactly: the same input gives the same
  byte, on wine as on Windows. A simulator of the heap written from the code reproduces every pointer of a compile
  (0 mismatches in about 2,300 to 2,800 requests per file).
- Of the input, the code under compilation and one thing more reach that heap: the path of every file bcc32
  opens. The paths of the project's files are known from the make files and the originals' strings; the path of
  the compiler's own headers is not.
- `picaNew.exe` has six such records in three libpng files. The original's bytes fix the byte of each to one
  value or a few (`0x09/0x0b`, `0x00`, `0x00/02/04/06`, `0x05`, `0x26/0x27`, `0x00/0x01`). With the compiler's
  `INCLUDE` directory named by 33 characters (the compiler installed in a directory of 25), and with nothing else
  changed, all six come out, and `picaNew.exe` is its original byte for byte. Of the lengths 4 to 200 it is the
  only one: `png_do_bgr`'s comes out at 33 alone, `png_handle_hIST`'s at 19, 33 and 94.
- So the build names the studio's compiler directory, `studio.borland` in `ssm.json`. Its length is what the bytes
  give; its name is not known (no string of any original shows it) and ours stands in for it.

## The mechanism

### home(): the mask (read)

`home()` (0x423697) gives a local its place in the frame. With `rec` the local's record (`rec+8` its back-end type
record, `rec+0xc` the offset it gets) and `ctx` the function's context (`[0x4a8a18]`; `ctx+0x24` the frame cursor):

    42370b  mov dl,[ebx]            ; the record's kind
    423737  mov edx,[esi+4]         ; kind 0:  size = type->size
    42373a  mov cl,[esi+1]          ;          mask = type->byte1
    42371c  mov edx,[esi+4]         ; kind 1:  the same, a size of 3 or a negative one taken as 4
    42371f  mov cl,[esi+1]
    42373f  mov edx,4 ; mov cl,3    ; kinds 2, 3: size 4, mask 3
    423746  cmp edx,4 ; jl +2 ; mov cl,3      ; a size of 4 or more: mask 3
    423777  sub [eax+0x24],edx      ; frame -= size
    42377a  .. not edx ; and [eax+0x24],edx   ; frame &= ~mask
    423786  mov [ebx+0xc],eax       ; rec->offset = frame

(with `ctx+0x48` set, the other branch at 0x423753: `frame &= ~mask; offset = -frame; frame -= size`, the same
mask). So for a type of 1 to 3 bytes the mask is **byte 1 of its back-end type record**. For the scalar types that
byte is a constant of the static table at 0x495708 (0 for `char`, 1 for `short`, 3 for `int`, pointers, `float`).

### The type record of an aggregate (read)

A local's back-end type record is made the first time `home()` meets its type (0x4236cd, when `type->size` is 0),
by 0x409820( type code, size ). That function keeps one chain of records per type code (`0x495c50[code]`); code 21
is an array, code 23 a struct. The static heads of those two chains have size 0 and byte 1 = 0. For a size not in
the chain:

    409845  push 0x10
    409847  call 0x485140           ; 16 bytes from the small heap
    409851  mov [ebx+4],esi         ; +4 = size
    40985e  mov [ebx+8],edx         ; +8 = the chain's head
    40986f  mov byte [ebx],0x0d     ; byte 0 = the kind (0x0e for a struct)
    409897  mov [ecx*4+0x495c50],ebx

Bytes 1, 2 and 3 and the dword at +0xc are never written. (The sibling constructor at 0x409944 clears its record
first; this one does not.) So there is ONE record per (code, size) per compile, shared by every local of that type
and size in the file, made at the first function that has one, and its byte 1 is whatever the 16-byte block held.
It makes no difference how the type is written: `png_byte save[2]`, a `typedef`'d array, a struct of two `char`s,
in C or C++, with or without `-v`, `-O2`, `-Hu` (observed on a test file: one record per (code, size), the same
path each time).

### Who reads the byte (observed)

A hardware watchpoint on the byte, for the whole compile (`frames53.py watch`): after the record is made, the only
accesses are `home()`'s read, once per local of that type (pc 0x42373d). So in C and in C++, with `-v` and without,
at `-Od` and `-O2` (the test file, each of its six records), and in `pngtrans.c` as the build compiles it. The
debug records, the layout of structs and the other locals do not read it. Its only effect is the offset of those
locals, and through the frame cursor the offsets of the locals `home()` places after them and the frame's size.

### The heap (read; the simulator observed exact)

0x485140 is bcc32's own small heap (0x484ea9 allocates, 0x484f9b frees):

- a block is a header of 8 bytes, `[size][segment]`, and the user's bytes; a request takes `(size + 15) & ~7`;
- the segments are `VirtualAlloc( 0, 0x4000, MEM_COMMIT, PAGE_READWRITE )` each (more for a larger request), so
  every segment starts at a multiple of 64K; they are tried newest first, each by its free list in address
  order, first fit; a free block followed by a free block is joined on the way; an exact fit is taken whole,
  otherwise the request is cut from the END of the free block;
- free marks the header (`size | 1`, the next free block) and touches nothing else; a segment wholly free is
  released unless it is the only one; everything is released at the end of a file (0x484e81), so the files of
  one bcc32 run do not see each other's heap;
- **nothing clears a block**, on the way out or in: a block taken from a fresh segment is zero (the system's
  pages), a recycled one holds what its previous user wrote, or, where an earlier block's header stood, that
  header.

`frames53.py sim` replays a compile's trace through this model: it returns bcc32's pointer for every request of
`pngtrans.c`, `pngrutil.c` and `pngrtran.c` (2,276, 2,598 and 2,784 requests as the files were first traced; 0
mismatches).

Most of a compile's memory is elsewhere (a bump allocator at 0x4850e0, the arenas at 0x485bb4). The small heap
sees, per libpng file: a 0x4000-byte buffer and three small records per file opened (0x427da9, 0x427dfb, 0x427e23,
0x427c77), each file's name twice (0x406dc2 asks `( length & ~1 ) + 12`, 0x423886 four more), the source's name
(0x44e09f), an entry per `#if` (0x428ede), the text of a macro call's arguments (0x47e0b4, 0x47f936), a record
per global symbol (0x407fdd, by the name's length; 0x408028), and the type records above.

### Where the byte comes from in libpng (observed)

Every libpng function starts `png_debug( 1, "in png_handle_hIST\n" );`, a macro of two arguments that expands to
nothing. The macro-argument collector (0x47e0b4) takes a block per argument, `[next][saved pointer][text]`, links
each to the one before (0x47e114: `mov [previous],new`), and frees them after the call. The first argument's block
is the size of a type record, so the record for the function's first small array is, most of the time, that block
again, and its first dword is still the pointer to the second argument's block: byte 1 of the record is bits 8 to
15 of the address of the block that held `"in png_handle_hIST\n"`. That address is the base of a segment, a
multiple of 64K, plus an offset the allocation sequence gives. In other cases the block last held the second
argument (next = 0: byte 0), a pointer of another list, or a block header's size field (byte 0 for a block under
256 bytes).

The earlier note (HANDOFF.md, "picaNew's two frames") had the mechanism right and one detail wrong: 0x47e116 is
not the runtime's `free` writing a free-list link, it is the preprocessor linking a macro call's arguments.

## The six records of picaNew, by intervention (forced)

All 19 C files and all 22 C++ files of the build were run with a breakpoint in the constructor: only three files
make an aggregate record of under 4 bytes, six records for eleven locals. For each, byte 1 was set to each of the
256 values in the compiler's memory, right after the record is made (`frames53.py force`), and the object judged
against the original, every function of the file:

| file | record | locals | the original's bytes for |
|---|---|---|---|
| `pngrtran.c` | struct, 3 bytes (`png_color`) | 4, in `png_set_dither` and `png_init_read_transformations` | `0x09`, `0x0b` |
| `pngrtran.c` | array, 2 bytes | 2, in `png_do_read_swap_alpha` | `0x00` |
| `pngrutil.c` | array, 3 bytes | `png_handle_PLTE` | `0x00`, `0x02`, `0x04`, `0x06` |
| `pngrutil.c` | array, 1 byte | `png_handle_sRGB` | `0x05` |
| `pngrutil.c` | array, 2 bytes | `png_handle_hIST` | `0x26`, `0x27` |
| `pngtrans.c` | array, 2 bytes | 2, in `png_do_bgr` | `0x00`, `0x01` |

With `0x26` or `0x27` forced, our `pngrutil.c` gives the original's bytes for all 29 of its functions; with `0x00` or
`0x01`, our `pngtrans.c` for all 15. Nothing else in the two functions depends on anything else. A set has more than
one value where a bit of the mask cannot change the offset (the cursor is already a multiple of it).

The original's own values are not the "intended" zeros: three of the six are recycled pointers' bytes (`0x09/0x0b`,
`0x05`, `0x26/0x27`). The studio's compiler ran into the same bug, and the bytes record where its heap blocks
were.

## What reaches the heap (compiled, traced)

With the build's command line as the base (`-Hu`, the library's `inc` and `e:\darkstar\inc`, each file alone):

- **No effect** on any of the six: `-y`, `-N`, `-vi` or no `-vi-`, no `-x`, no `-v-`, the `-n` directory, `-Ti`,
  another directory in `-I` after the ones that hold the headers, `-L` of any length, `-D` options of any length
  (`-DDEBUG` among them), `-w-`, `-H= -Hu` for `-Hu`, a `BCC32.CFG` in place of the command line's `-I` and `-L`, a
  response file, the directory bcc32 itself is run from, several files in one run in any order (the heap is
  released between files), a precompiled header image in the compiler's `BIN` that does not match.
- **Change the code**, so not the studio's: `-5` and `-O2` (155 and 200 of libpng's 243 functions of another
  size), and `-DDEBUG` in zlib (16 functions, and one function more; nothing in libpng). BORLAND.MAK as
  `<tribes>` has it gives C files `-5` and, in a debug build, `-v -vi- -pc -DDEBUG -x`: the studio's 1998 rule was
  not that one in `-5` and `-DDEBUG`.
- **`-v`** changes no instruction, only the heap (the debug records are made there): with it, three of the seven
  functions that have a small local are of another size and nothing else moves. So the code alone does not say
  whether the studio compiled with `-v`; the six bytes do (below): with `-v` they come out at no length.
- **`-Hu` itself**: one 20-byte record more, for the image file it tries to open (and a buffer taken and freed).
  It is needed: at 33 characters (below) without `-Hu`, `png_set_dither`, `png_init_read_transformations`,
  `png_handle_hIST` and `png_do_bgr` are not the original's. The make rule's `-Hu` is in the bytes.
- **A precompiled header in use** (the default image `BC32DEF.CSM` made by `-H` over libpng in the make file's
  order, then used with `-Hu`): the six records are made by the same constructor (the image does not carry
  them), but the headers are not read, the heap is nearly unused, and all six land in memory nothing wrote: byte
  0. `png_do_bgr` is then the original's and `png_set_dither`, `png_init_read_transformations`, `png_handle_sRGB`
  and `png_handle_hIST` are not (the last two of another size, which moves ten more functions' calls). The
  original's `0x09/0x0b`, `0x05` and `0x26/0x27` cannot come from a clean heap, so the studio's compile read the
  headers. And its make rule could not have used one: for a library with no `.pch` dependency BORLAND.MAK's rule
  is `-H= -Hu`, and with `-H=` an image that is there and matches is not used (compiled: the result is the one
  without it).
- **The paths of the files opened.** Between a compile with the compiler's `INCLUDE` directory named by 14
  characters and one with 33, the heap's trace differs in 28 requests of 2,276 and in nothing else: the two that
  hold the path of each of the 14 system headers libpng reads (`stdio.h`, `_stddef.h`, `_defs.h`, `_null.h`,
  `_nfile.h`, `sys/types.h`, `setjmp.h`, `string.h`, `mem.h`, `stdlib.h`, `search.h`, `math.h`, `alloc.h`,
  `time.h`). Only the length counts: three directories of 33 characters with other names and letter case give the
  same code, and so does the directory given with a `\` at its end.

## The search

One unknown is left that the heap sees: how long the path of the compiler's headers was on the studio's machine.
Every length from 4 to 200 was compiled (C++Builder 3's headers; `pngrtran.c`, `pngrutil.c`, `pngtrans.c`, each
judged):

| the functions | lengths at which they are the original's, of 197 |
|---|---|
| `png_set_dither`, `png_init_read_transformations` | 50 |
| `png_handle_sRGB` | 75 |
| `png_handle_hIST` | 3: 19, 33, 94 |
| `png_do_bgr` | 1: 33 |
| all of them | 1: 33 |

(14, the length of `C:\BC5\INCLUDE`, is one of 17 that give everything but the last two.) With Borland C++ 5.02's
headers under the 5.3 compiler, lengths 4 to 60: `png_handle_hIST` and `png_do_bgr` at none. With `-v` added
(`dbCCFLAGS` without `-DDEBUG`), lengths 4 to 200: `png_handle_sRGB` and `png_handle_hIST` at none, `png_do_bgr` at
26, 43, 85 and 123; all six at none. So `-v` is out, and the build's `cflags` have none. (The earlier note,
HANDOFF.md "picaNew's two frames", lists "the include path's length (k = 0..60: hIST at some, do_bgr never)" among
what was tried; what was varied there is not recorded. For the compiler's own `INCLUDE` directory it does not
hold: at 33 both come out, here and through `ssm`.)

The model says the same without compiling. `frames53.py model` replays the trace taken at 14 with the 28 requests
resized for another length and follows what the record's block held last: for `png_handle_hIST`'s record it
predicts a match at 19, 33 and 94 and at no other length, for `png_do_bgr`'s at 33 alone, and it agrees with the
compiled result at every length (for `png_handle_hIST`'s at 196 of the 197, with no prediction at one). At 33 `png_do_bgr`'s
record is, for once, not on a macro argument's link but where a 16-byte block's header stood (`0x00000011`: byte
0); `png_handle_hIST`'s holds the link `0x....260c`.

At 33, all 157 functions of libpng and all 27 of zlib are the original's, and so in each of these forms: each file
alone; the compiler run from a tree of that name with the two directories in its `BCC32.CFG`; and BORLAND.MAK's
rule as written, one bcc32 run over the library's files in the make file's order from a response file
(`$(CCFLAGS) -Iinc;e:\darkstar\inc;lib -Tiinc;e:\darkstar\inc;lib -nobj\dbobj -c -H= -Hu code\png.c ..`).

How likely by chance: taking the four groups as independent at the rates above, one length in about 130,000 gives
all of them, 0.15% over the 197 tried; with `png_do_bgr`'s rate taken as loosely as 1 in 32, about 1%. The six
values are three files' heaps agreeing on one number.

## The configuration

`ssm.json`, build `picanew`: `"studio": { .., "borland": "C:\\Apps\\Borland\\CBuilder3" }`. `bcc._map_tree` maps
that directory to the build's compiler tree in the private prefixes, beside `C:\BC5`, and `bcc.tree_options` gives
bcc32 `-I<borland>\INCLUDE -L<borland>\LIB` (it is in the objects' recipe). The C++ files of the build are compiled
the same way and are unchanged (no C++ file of it has such a local). The C files' flags (`cflags`) end `-H= -Hu`,
the make rule's own words for a library without a `.pch`: the code is the same as with `-Hu` alone, and a
precompiled header image that happens to lie in the compiler's `BIN` is then never used.

    bin/ssm --build picanew scan --check       # functions: 563 MATCH  0 REF  0 DIFF  0 LOST  0 EXTRA  (0 open)
    bin/ssm --build picanew link
    bin/ssm --build picanew image              # file: identical (152576 bytes, sha256 45e3bc3e68ae2a7d9c5cf94210cafcee4cf8ffd0f4938fcb0296949997de152a)

What is evidence and what is not:

- **Evidence**: the length. BORLAND.MAK runs `$(BORLAND)\bin\bcc32`, and the make files name no system include
  directory, so bcc32 took it from its `BCC32.CFG`, as the installer writes it: `<directory>\INCLUDE`. Six
  independent bytes in three files fit at 33 characters and at no other length to 200.
- **Not known**: the name. No original's strings show a compiler directory, and no object or library of the
  studio's own 5.3 builds is at hand (an object's dependency records would name it). `C:\Apps\Borland\CBuilder3` is
  25 characters and nothing more; any directory of that length gives the same file. (C++Builder 3's default,
  `C:\Program Files\Borland\CBuilder3`, is 34, and its `INCLUDE`'s 42 is not one of the lengths that fit.)
- **Not excluded**: another input that moves the same requests by the same amounts (headers found through two
  directories of other lengths, say), or a flag outside the make files' sets that reaches the heap as `-v` does,
  with another length. Either would be a different description of the same heap.
- The other Borland C++ 5.3 builds do not say: `extract`, `vtlist`, `vt`, `infinitespawn`, `babuild`, `zedshape`,
  `zedbuild`, `zedlight`, `launch`, `textable`, `mpmerger` and `vmerge` were each compiled with the same directory
  and every function of each is still the original's (2026-12-17, `scan --check` with the key added and taken out
  again). They neither need it nor contradict it, so they keep `C:\BC5`. (zedBuild's `_vector_new_ldtc_` operand
  in `ITRPortal::buildPVS`, `reference/LINK.md`, "Compiler operands", moves with it, 0x01f20878 to 0x01f30878, but not to the
  original's 0x018d0918: what leaves that garbage was not looked into here.)

One side effect: the scan's debug twin of `pngtrans.c` (the same file with `-v`, for the functions' exact
boundaries) has another heap history, so its `png_do_bgr` is 4 bytes longer than the object's and the scan says
`boundaries inferred, not exact .. in 1 files`. The verdicts do not depend on it.

## Does the byte depend on the system?

Not in what was found. The values are (a) zero from fresh pages, (b) bits 8 to 15 of a pointer into the small
heap, whose segments start at multiples of 64K on every Windows (`VirtualAlloc`'s granularity) and on wine, so the
bits are the offset inside the segment, which the allocation sequence gives, or (c) a block header's size. None
is an address the system chooses. The check is the result: a compile under wine in 2026 gives the six bytes of a
compile under Windows in 1998.

## If the directory is ever doubted: what a set-aside would have to check

Not implemented, and not needed while the configuration above stands. Were these frames to be set aside as the
`_vector_new_ldtc_` operands are, the differing bytes are executed stack offsets, so "wild" is not enough; the
check would have to show that the original's function is OUR function with another value of the one byte:

1. the object is Borland C++ 5.3's and the function has a local whose type is an aggregate of 1 to 3 bytes
   (from the `-v` twin's records, or by running the compile under the debugger as `frames53.py types` does);
2. the differing bytes are only the frame's size (`add esp,-N` or `push ecx` forms, with the length change they
   bring) and `[ebp-N]` displacements; every opcode, register, immediate and relocated operand is equal, in
   order;
3. there is one value of the mask per (code, size) record of the FILE that, put through `home()`'s arithmetic
   over the function's locals in bcc32's order (`ssm alloc --frame` has them), gives exactly the original's
   offsets for every function of the file that has such a local, the ones that already match included; or, the
   stronger and simpler form, the compile is repeated with the byte forced (`frames53.py force`) and the
   function is then the original's byte for byte;
4. the row says so and names the value (`frame laid out by an unset byte: mask 0x26`), and the stamp, if any,
   replaces the function's bytes only when 3 holds.

A function 4 bytes longer or shorter moves everything after it, so a stamp could not be a few bytes at fixed
places as the operands' is: the link would have to be made with the forced object. That is a different kind of
step from the stamp, and a reason to prefer the configuration.
