"""Borland C++ 5.3's frame of a local array or struct of 1 to 3 bytes (reference/BCC32-53-FRAMES.md): the probes.

Run from the repository's root with the build named, e.g.

    SSM_BUILD=picanew PYTHONPATH=. python3 reference/alloc/probes-2026-12-17/frames53.py types tools/picanew/lpng/code/pngtrans.c

FILE is a source's path under the build's view (the module's name and its extension).

    types FILE                       each aggregate type record bcc32 makes (0x409820): type code, size, address, the
                                     dword its block held when it was taken, and byte 1 of it, the alignment mask
    watch FILE CODE SIZE             every access to byte 1 of that record during the compile (two runs)
    force FILE CODE SIZE V [V..]     the byte set to V in the compiler's memory; the functions of the object that
                                     are then not the original's (state/'s addresses, relocated operands apart)
    trace FILE OUT [--borland DIR]   the small heap's trace: M size caller / R pointer / F pointer caller, T (a type
                                     record made), ARG (a macro argument's block), FREEALL
    sim TRACE                        the heap simulated from a trace: every pointer it returns against bcc32's
    model TRACE_A LEN_A TRACE_B LEN_B [LO HI]
                                     two traces of one file with the compiler's INCLUDE directory LEN_A and LEN_B
                                     characters long; trace A replayed for every length LO..HI: where each record
                                     of 1 to 3 bytes lands and what the block held last

All addresses are Borland C++ 5.3's BCC32.EXE (745,472 bytes, sha256 d0a4999a..7e60).  Everything runs in the
build's private prefixes (ssm/alloc.py's); nothing is written outside the checkout's scratch."""
import bisect, collections, os, re, shutil, sys

from ssm import alloc, bcc, omf, pe
from ssm.config import Config

MALLOC, MALLOC_RET, FREE, FREE_ALL = 0x484ea9, 0x484ece, 0x484f9b, 0x484e81
RECORD_NEW, RECORD_DONE, ARG_NEW, HOME_READ = 0x40984c, 0x409894, 0x47e0b4, 0x42373d

T_GDB = r"""
break *0x40984c
commands
silent
printf "T %d %d %x %08x\n", $edi & 0xffff, $esi, $eax, *(int*)$eax
continue
end
"""
TRACE_GDB = r"""
break *0x484ea9
commands
silent
printf "M %x %x\n", *(int*)($esp+4), *(int*)($esp+0xc)
continue
end
break *0x484ece
commands
silent
printf "R %x\n", $eax
continue
end
break *0x484f9b
commands
silent
printf "F %x %x\n", *(int*)($esp+4), *(int*)($esp+0xc)
continue
end
break *0x484e81
commands
silent
printf "FREEALL\n"
continue
end
break *0x47e0b4
commands
silent
printf "ARG %x len %d next-of %x\n", $eax, $ecx, *(int*)($ebp-0xc)
continue
end
""" + T_GDB


def config():
    cfg = Config()
    cfg.sync_view()
    return cfg


def gdb(cfg, rel, text, tag, k=0):
    out = os.path.join(cfg.work, "frames53-" + tag)
    shutil.rmtree(out, ignore_errors=True)
    lines, produced, log = alloc.run(cfg, os.path.join(cfg.src, rel), alloc._prefix(cfg, k), "-c", out,
                                     text + "\ncontinue\n", timeout=3600)
    return lines, produced


def records(lines):
    return [(int(p[1]), int(p[2]), int(p[3], 16), int(p[4], 16)) for p in (l.split() for l in lines) if p[:1] == ["T"]]


def types(cfg, rel):
    lines, _ = gdb(cfg, rel, T_GDB, "types")
    for code, size, at, was in records(lines):
        print("(%d,%d) at 0x%x  held %08x  byte 1 = 0x%02x%s" % (code, size, at, was, (was >> 8) & 0xff,
                                                               "   <- the mask of its homes" if size < 4 else ""))


def watch(cfg, rel, code, size):
    lines, _ = gdb(cfg, rel, T_GDB, "watch")
    at = [r[2] for r in records(lines) if r[:2] == (code, size)]
    if not at:
        sys.exit("no record (%d,%d) in %s" % (code, size, rel))
    lines, _ = gdb(cfg, rel, T_GDB + r"""
awatch *(unsigned char*)0x%x
commands
silent
printf "ACC %%x\n", $pc
continue
end
""" % (at[0] + 1), "watch")
    seen, before, after = False, collections.Counter(), collections.Counter()
    for p in (l.split() for l in lines):
        if p[:1] == ["T"] and int(p[3], 16) == at[0]:
            seen = True
        elif p[:1] == ["ACC"]:
            (after if seen else before)[p[1]] += 1
    print("record (%d,%d) at 0x%x: accesses to byte 1 before it is made (the block's earlier users), by pc: %s"
          % (code, size, at[0], dict(before)))
    print("after it is made: %s   (0x%x is home()'s read of the mask)" % (dict(after), HOME_READ))


def functions(path):
    m = omf.load(path)[0]
    out = {}
    for s in m.sections:
        if not s.is_code:
            continue
        pubs = sorted((off, n) for n, (sec, off) in m.publics.items() if sec is s)
        for i, (off, n) in enumerate(pubs):
            end = pubs[i + 1][0] if i + 1 < len(pubs) else s.size
            out[n] = (bytes(s.data[off:end]), sorted(f[0] - off for f in s.fixups if off <= f[0] < end), end - off)
    return out


def judge(cfg, rel, obj):
    """The object's functions that are not the original's at state/'s address (a relocated operand's four bytes
    apart; a function followed by one that starts elsewhere in the original is of another size)."""
    mod = os.path.splitext(rel)[0]
    where = {}
    for l in open(os.path.join(cfg.state, "functions.tsv")):
        p = l.rstrip("\n").split("\t")
        if len(p) >= 5 and p[0].startswith("0x") and p[3] == mod:
            where[p[4]] = int(p[0], 16)
    img = pe.Image(cfg.exe)
    starts = sorted(where.values())
    bad = []
    for name, (code, fx, n) in sorted(functions(obj).items()):
        va = where.get(name)
        if va is None:
            continue
        i = bisect.bisect_right(starts, va)
        room = starts[i] - va if i < len(starts) else None
        mask = {b for f in fx for b in range(f, f + 4)}
        o = img.bytes_at(va, n)
        if (room is not None and not (n <= room < n + 4)) or any(code[j] != o[j] for j in range(n) if j not in mask):
            bad.append(name)
    return bad


def force(cfg, rel, code, size, values):
    for v in values:
        lines, obj = gdb(cfg, rel, r"""
break *0x409894
commands
silent
if ($edi & 0xffff) == %d && $esi == %d
printf "FORCE %%02x\n", *(unsigned char*)($ebx+1)
set *(unsigned char*)($ebx+1) = %d
end
continue
end
""" % (code, size, v), "force")
        was = [l.split()[1] for l in lines if l.startswith("FORCE")]
        bad = judge(cfg, rel, obj) if obj else ["(no object)"]
        print("(%d,%d) byte 1 = 0x%02x (was 0x%s): %s" % (code, size, v, was[0] if was else "?",
                                                         "every function the original's" if not bad else "differ: " + " ".join(bad)),
              flush=True)


# ---- the small heap (0x484ea9 malloc, 0x484f9b free), as read from the code

class Seg:
    def __init__(self, base, size, wr=None):
        self.base, self.size = base, size
        self.free = size - 0x18
        self.blocks = {base + 0x14: [size - 0x18, True]}     # header address -> [size, free]
        self.flist = [base + 0x14]                           # the free list: address order
        self.wr = wr                                         # hook: a header's size field written


class Heap:
    """A block is [size][segment] and the user's bytes; a request takes (size + 15) & ~7.  The segments (64K
    reservations of 0x4000 bytes, or the request's size) are tried newest first, each by its free list in address
    order, first fit; a free block followed by a free block is joined on the way; an exact fit is taken whole,
    else the request is cut from the block's END.  free marks the header and nothing else; a segment wholly free
    is released when it is not the only one.  Nothing is ever cleared."""

    def __init__(self, wr=None):
        self.segs, self.owner, self.wr = [], {}, wr

    def add(self, base, n):
        self.segs.insert(0, Seg(base, 0x4000 if n <= 0x3fe8 else (n + 0x117) & ~0xff, self.wr))

    def malloc(self, req):
        n = (req + 0xf) & ~7
        for s in self.segs:
            if s.free >= n:
                p = self._take(s, n)
                if p is not None:
                    return p
        return None                                          # a new segment: the caller gives its base (add)

    def _take(self, s, n):
        i = 0
        while i < len(s.flist):
            b = s.flist[i]
            while s.blocks[b][0] < n:
                nxt = b + s.blocks[b][0]
                nb = s.blocks.get(nxt)
                if nb is None or not nb[1]:
                    break
                s.blocks[b][0] += nb[0]
                del s.blocks[nxt]
                s.flist.remove(nxt)
                if s.wr: s.wr(b, s.blocks[b][0] | 1)
            size = s.blocks[b][0]
            if n <= size:
                s.free -= n
                if size == n:
                    s.blocks[b][1] = False
                    s.flist.pop(i)
                    if s.wr: s.wr(b, size)
                    self.owner[b] = s
                    return b + 8
                s.blocks[b][0] = size - n
                nb = b + size - n
                s.blocks[nb] = [n, False]
                if s.wr: s.wr(b, (size - n) | 1); s.wr(nb, n)
                self.owner[nb] = s
                return nb + 8
            i += 1
        return None

    def free(self, p):
        b = p - 8
        s = self.owner.pop(b)
        s.free += s.blocks[b][0]
        if s.size - 0x18 == s.free and len(self.segs) > 1:
            self.segs.remove(s)
            return
        s.blocks[b][1] = True
        if s.wr: s.wr(b, s.blocks[b][0] | 1)
        bisect.insort(s.flist, b)


def read(path):
    ev = []
    for l in open(path, errors="replace"):
        p = l.split()
        if p[:1] == ["M"] and len(p) == 3:
            ev.append(["M", int(p[1], 16), int(p[2], 16), None])
        elif p[:1] == ["R"] and ev and ev[-1][0] == "M" and ev[-1][3] is None:
            ev[-1][3] = int(p[1], 16)
        elif p[:1] == ["F"] and len(p) == 3:
            ev.append(["F", int(p[1], 16)])
        elif p[:1] == ["T"]:
            ev.append(["T", int(p[1]), int(p[2]), int(p[3], 16), int(p[4], 16)])
        elif p[:1] == ["ARG"]:
            ev.append(["ARG", int(p[1], 16), int(p[5], 16)])
        elif p[:1] == ["FREEALL"]:
            ev.append(["FREEALL"])
    return [e for e in ev if not (e[0] == "M" and e[3] is None)]


def replay(ev, resize=None):
    """The trace's requests through the simulated heap -> (pointers that are not bcc32's, the type records: code,
    size, address, what its first dword was written by last: `arg` (a macro argument block's link to the next
    argument, the value), `header` (a block's size field), `fresh` (never written), `unknown`).  resize(i, e) gives
    another size for request i; the segments then get the trace's bases in the order they were made."""
    mem = {}
    hp = Heap(lambda a, v: mem.__setitem__(a, ("header", v)))
    bases = []
    for e in ev:
        if e[0] == "M" and (e[3] & ~0xffff) not in bases:
            bases.append(e[3] & ~0xffff)
    used, sim, bad, out = 0, {}, 0, []
    for i, e in enumerate(ev):
        if e[0] == "M":
            size = resize(i, e) if resize else e[1]
            p = hp.malloc(size)
            while p is None:
                hp.add(bases[used] if used < len(bases) else bases[-1] + 0x10000 * (used - len(bases) + 1), (size + 0xf) & ~7)
                used += 1
                p = hp.malloc(size)
            bad += resize is None and p != e[3]
            sim[e[3]] = p
            nxt = ev[i + 1] if i + 1 < len(ev) else [None]
            if nxt[0] == "T":
                out.append((nxt[1], nxt[2], p, mem.get(p, ("fresh", 0))))
                mem[p + 4] = mem[p + 8] = ("unknown", 0)
            else:
                for a in range(p, p + ((size + 0xf) & ~7) - 8, 4):
                    mem[a] = ("unknown", 0)
                if nxt[0] == "ARG":
                    mem[p] = ("arg", 0)
                    if nxt[2] and nxt[2] in sim:
                        mem[sim[nxt[2]]] = ("arg", p)
        elif e[0] == "F":
            if e[1]:
                hp.free(sim.pop(e[1]))
        elif e[0] == "FREEALL":
            hp = Heap(hp.wr)
    return bad, out


def model(path_a, len_a, path_b, len_b, lo, hi):
    a, b = read(path_a), read(path_b)
    if [e[0] for e in a] != [e[0] for e in b]:
        sys.exit("the two traces are not of one file")
    # the requests that hold a system header's path: 0x406dc2 asks (length & ~1) + 12, 0x423886 four more
    paths = {}
    for i, (x, y) in enumerate(zip(a, b)):
        if x[0] == "M" and x[1] != y[1]:
            tag = 4 if x[2] == 0x423886 else 0
            for parity in (0, 1):
                length = x[1] - tag - 12 + parity
                if ((length + len_b - len_a) & ~1) + 12 + tag == y[1]:
                    paths[i] = (length, tag)
    print("%d requests depend on the directory's length (%d paths)" % (len(paths), len(paths) // 2))
    for d in range(lo, hi + 1):
        def resize(i, e):
            if i in paths:
                return ((paths[i][0] + d - len_a) & ~1) + 12 + paths[i][1]
            return e[1]
        _, recs = replay(a, resize)
        print("%3d  %s" % (d, "  ".join("(%d,%d) %s%s" % (c, z, kind, " %02x" % ((v >> 8) & 0xff) if kind in ("arg", "header", "fresh") else "")
                                         for c, z, at, (kind, v) in recs if z < 4)))


def main(argv):
    if len(argv) < 2 or argv[0] not in ("types", "watch", "force", "trace", "sim", "model"):
        sys.exit(__doc__)
    if argv[0] == "sim":
        ev = read(argv[1])
        bad, recs = replay(ev)
        print("%d requests, %d pointers that are not bcc32's" % (sum(e[0] == "M" for e in ev), bad))
        for c, z, at, (kind, v) in recs:
            print("(%d,%d) at 0x%x: its first dword last written as %s%s" % (c, z, at, kind, " 0x%x" % v if kind != "unknown" else ""))
        return
    if argv[0] == "model":
        return model(argv[1], int(argv[2]), argv[3], int(argv[4]), int(argv[5]) if len(argv) > 5 else 4,
                     int(argv[6]) if len(argv) > 6 else 64)
    cfg = config()
    if "--borland" in argv:
        i = argv.index("--borland")
        cfg.raw.setdefault("studio", {})["borland"] = argv[i + 1]
        del argv[i:i + 2]
    rel = argv[1]
    if argv[0] == "types":
        types(cfg, rel)
    elif argv[0] == "watch":
        watch(cfg, rel, int(argv[2]), int(argv[3]))
    elif argv[0] == "force":
        force(cfg, rel, int(argv[2]), int(argv[3]), [int(v, 0) for v in argv[4:]])
    elif argv[0] == "trace":
        lines, _ = gdb(cfg, rel, TRACE_GDB, "trace")
        with open(argv[2], "w") as f:
            f.write("\n".join(l for l in lines if l.split()[:1] and l.split()[0] in ("M", "R", "F", "T", "ARG", "FREEALL")) + "\n")
        print("%d events -> %s" % (len(lines), argv[2]))


if __name__ == "__main__":
    main(sys.argv[1:])
