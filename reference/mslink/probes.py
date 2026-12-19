"""Probes of LINK.EXE 6.00's incremental link and of cl 12.00.8168's .bss order (reference/MSLINK.md).

    PYTHONPATH=. python3 reference/mslink/probes.py rooms|pad|relink|stamps|textbss|dups|libfull
    PYTHONPATH=. python3 reference/mslink/probes.py bss BUILD FILE 'AFTER-LINE' [N]
    PYTHONPATH=. python3 reference/mslink/probes.py sum BUILD        (after `bin/ssm --build BUILD link`)

Each compiles small C files with the build tree's CL.EXE (`vc6`, README.md "What it needs") and links them with
its LINK.EXE (run as `ssm link` runs it: mscrt.py's qsort, WINEPRELOADRESERVE) in a private wine prefix under
the matilda2 build's scratch (`<work>-probes`), never running what it links.  The functions are `__asm nop` runs,
so their sizes are what the probe says.  Each prints what it measured and checks it against the rule as
mslink.py states it (`room`, `group_end`, `textbss`); `bss` prints a file's .bss order with N static data members
declared after a line (the generated-name counter shifted by N), and needs nothing but cl; `sum` links the build's
last `ssm link` stage again in full with LINK.EXE under winedbg's gdb proxy and prints the `.text` sum the
Edit-and-Continue reserve is half of, and per module the discarded COMDAT copies it counts.
"""
import collections
import os
import re
import shutil
import struct
import subprocess
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from ssm import bcc, coff, config, mscrt, mslink, msvc   # noqa: E402

FL = ["/nologo", "/c", "/ZI", "/Od", "/W3"]
LINK = ["/nologo", "/incremental:yes", "/debug", "/subsystem:console", "/entry:main", "/nodefaultlib",
        "/out:t.exe", "/map:t.map", "/pdb:t.pdb"]


class Lab:
    def __init__(self, build="matilda2"):
        os.environ["SSM_BUILD"] = build
        self.cfg = config.Config()

        class C:
            pass
        c = C()
        c.work, c.wine_template, c.bc, c.raw = self.cfg.work + "-probes", self.cfg.wine_template, self.cfg.bc, {"toolchain": "msvc"}
        c.masm = getattr(self.cfg, "masm", None)
        self.work = c.work
        self.prefix = bcc.prefix_up(c, 0)
        msvc.map_tree(self.cfg, self.prefix)
        self.env = dict(msvc.env(self.prefix), WINEPRELOADRESERVE=mslink.RESERVE)
        self.link, e = mscrt.tool(self.cfg, self.prefix, "LINK.EXE")
        self.lenv = dict(self.env, **e)

    def dir(self, name, drive=True):
        """A fresh directory, and the prefix's D: on it (not for a compile from the studio's drive)."""
        d = os.path.join(self.work, name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        if not drive:
            return d
        dd = os.path.join(self.prefix, "dosdevices", "d:")
        if os.path.lexists(dd):
            os.unlink(dd)
        os.symlink(d, dd)
        return d

    def run(self, exe, args, cwd, env=None):
        r = subprocess.run(["wine", exe] + args, cwd=cwd, env=env or self.env, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, errors="replace", timeout=900)
        return r.returncode, r.stdout + r.stderr

    def cl(self, d, *files, flags=()):
        for f in files:
            rc, t = self.run("C:\\VC6\\VC98\\BIN\\CL.EXE", FL + list(flags) + [f], d)
            assert rc == 0, t[-600:]

    def lib(self, d, out, *objs):
        rc, t = self.run("C:\\VC6\\VC98\\BIN\\LIB.EXE", ["/nologo", "/out:" + out] + list(objs), d)
        assert rc == 0, t[-600:]

    def linkrun(self, d, objs):
        rc, t = self.run(self.link, LINK + list(objs), d, self.lenv)
        assert rc == 0, t[-600:]
        return t

    def down(self):
        subprocess.run(["wineserver", "-k"], env=self.env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)


def nops(prefix, sizes):
    return "".join("void %s%d(void){ %s }\n" % (prefix, k, " ".join(["__asm nop"] * n)) for k, n in enumerate(sizes))


def write(d, name, text):
    with open(os.path.join(d, name), "w") as f:
        f.write(text)


def main_c(d, names, extra=""):
    write(d, "m.c", "".join("void %s(void);" % n for n in names) + extra +
          "\nint main(void){ %s return 0; }\n" % "".join("%s();" % n for n in names))


def sizes(d, *objs):
    out = {}
    for o in objs:
        for (s, off, size, n) in coff.load(os.path.join(d, o))[0].procs:
            out[n] = size
    return out


def read_map(d):
    pub, groups = {}, {}
    for l in open(os.path.join(d, "t.map"), errors="replace"):
        m = re.match(r"\s*0001:([0-9a-f]{8})\s+([0-9a-f]{8})H\s+(\S+)\s+CODE", l)
        if m:
            groups[m.group(3)] = (int(m.group(1), 16), int(m.group(2), 16))
        m = re.match(r"\s*[0-9a-f]{4}:[0-9a-f]{8}\s+(\S+)\s+([0-9a-f]{8})\s", l)
        if m:
            pub[m.group(1)] = int(m.group(2), 16)
    return pub, groups


def stamps(path):
    b = open(path, "rb").read()
    pe = struct.unpack_from("<I", b, 0x3c)[0]
    n, so = struct.unpack_from("<H", b, pe + 6)[0], struct.unpack_from("<H", b, pe + 20)[0]
    rva = struct.unpack_from("<I", b, pe + 24 + 96 + 6 * 8)[0]
    off = None
    for k in range(n):
        vs, va, rs, ro = struct.unpack_from("<IIII", b, pe + 24 + so + 40 * k + 8)
        if va <= rva < va + rs:
            off = rva - va + ro
    ptr = struct.unpack_from("<I", b, off + 24)[0]
    return {"coff": struct.unpack_from("<I", b, pe + 8)[0], "debug": struct.unpack_from("<I", b, off + 4)[0],
            "sig": struct.unpack_from("<I", b, ptr + 8)[0], "age": struct.unpack_from("<I", b, ptr + 12)[0]}


def code_at(d, va, n):
    b = open(os.path.join(d, "t.exe"), "rb").read()
    pe = struct.unpack_from("<I", b, 0x3c)[0]
    so = struct.unpack_from("<H", b, pe + 20)[0]
    vs, sva, rs, ro = struct.unpack_from("<IIII", b, pe + 24 + so + 8)
    o = va - 0x400000 - sva + ro
    return b[o:o + n]


def probe_rooms(lab):
    """A command-line object's functions of many sizes and a library member's: each one's room to the next."""
    d = lab.dir("rooms")
    A = [0, 1, 3, 10, 20, 30, 40, 47, 48, 49, 60, 100, 112, 113, 200, 500, 1000]
    write(d, "a.c", nops("fa", A))
    write(d, "b.c", nops("fb", [5, 50, 500]))
    main_c(d, ["fa%d" % k for k in range(len(A))] + ["fb%d" % k for k in range(3)])
    lab.cl(d, "a.c", "b.c", "m.c")
    lab.lib(d, "b.lib", "b.obj")
    lab.linkrun(d, ["m.obj", "a.obj", "b.lib"])
    pub, _ = read_map(d)
    sz = sizes(d, "a.obj", "b.obj", "m.obj")
    fn = sorted((pub[n], n) for n in sz if n in pub)
    bad = 0
    for (va, n), (vb, _) in zip(fn, fn[1:]):
        want = mslink.room(sz[n]) if n.startswith("_fa") or n == "_main" else (sz[n] + 15) // 16 * 16
        print("  %-6s size %5d room %5d  %s" % (n, sz[n], vb - va, "ok" if vb - va == want else "RULE SAYS %d" % want))
        bad += vb - va != want
    print("rooms: %s" % ("as mslink.room says (a library member's: its size to 16)" if not bad else "%d differ" % bad))
    return not bad


def probe_pad(lab):
    """One function's size swept over 116..131 bytes, the next fixed: where the .text group ends."""
    d = lab.dir("pad")
    write(d, "m.c", "void fa0(void); void fx(void);\nint main(void){ fa0(); fx(); return 0; }\n")
    write(d, "x.c", nops("fx", [62]).replace("fx0", "fx"))
    lab.cl(d, "m.c", "x.c")
    rows = []
    for n in range(100, 116):
        write(d, "a.c", nops("fa", [n]))
        lab.cl(d, "a.c")
        for f in ("t.exe", "t.ilk", "t.pdb"):
            if os.path.exists(os.path.join(d, f)):
                os.unlink(os.path.join(d, f))
        lab.linkrun(d, ["m.obj", "a.obj", "x.obj"])
        pub, groups = read_map(d)
        sz = sizes(d, "a.obj", "m.obj", "x.obj")
        fx = pub["_fx"] - 0x401000
        rows.append((sz["_fa0"], fx + sz["_fx"] + sz["_fx"] // 4, groups[".text"][1],
                     sum(s // 4 for s in sz.values())))
    # B = the quarters and a part that does not depend on the sizes: one constant for every row, if there is one
    fits = [c for c in range(0, 400) if all(mslink.group_end(a, q + c) == e for s, a, e, q in rows)]
    c = fits[0] if fits else next(c for c in range(0, 400) if mslink.group_end(rows[0][1], rows[0][3] + c) == rows[0][2])
    bad = 0
    for s, a, e, q in rows:
        ok = mslink.group_end(a, q + c) == e
        bad += not ok
        print("  fa0 %4d bytes: group laid out to %#x, ends %#x  %s" % (s, a, e, "ok" if ok else "RULE SAYS %#x" % mslink.group_end(a, q + c)))
    print("pad: %s (B = the quarters + %d)" % ("as mslink.group_end says" if not bad else "%d differ" % bad, c))
    return not bad


def _relink_case(lab, d, coff_new, mtime):
    """a.c's one function (100 nops) linked in full, then 110 nops and an incremental link: the object's COFF
    stamp the same or another, its file time the old object's or three seconds later -> relinked?"""
    write(d, "a.c", nops("fa", [100, 200]))
    lab.cl(d, "a.c")
    for f in ("t.exe", "t.ilk", "t.pdb"):
        if os.path.exists(os.path.join(d, f)):
            os.unlink(os.path.join(d, f))
    lab.linkrun(d, ["m.obj", "a.obj"])
    first = stamps(os.path.join(d, "t.exe"))
    p = os.path.join(d, "a.obj")
    mt, st = os.path.getmtime(p), struct.unpack_from("<I", open(p, "rb").read(), 4)[0]
    write(d, "a.c", nops("fa", [110, 190]))
    time.sleep(1.1)
    lab.cl(d, "a.c")
    b = bytearray(open(p, "rb").read())
    struct.pack_into("<I", b, 4, st if not coff_new else st + 7)
    open(p, "wb").write(b)
    t = mt if mtime == "old" else mt + 3
    os.utime(p, (t, t))
    time.sleep(2)
    lab.linkrun(d, ["m.obj", "a.obj"])
    pub, _ = read_map(d)
    code = code_at(d, pub["_fa0"], 160)
    fa1 = code_at(d, pub["_fa1"], 272)
    return code.count(b"\x90") == 110, first, stamps(os.path.join(d, "t.exe")), fa1


def probe_relink(lab):
    d = lab.dir("relink")
    main_c(d, ["fa0", "fa1"])
    lab.cl(d, "m.c")
    seen = {}
    for coff_new in (False, True):
        for mtime in ("old", "+3s"):
            r, first, last, fa1 = _relink_case(lab, d, coff_new, mtime)
            seen[(coff_new, mtime)] = r
            print("  COFF stamp %-8s file time %-4s -> %s" % ("changed" if coff_new else "the same", mtime,
                                                         "relinked" if r else "left as it was"))
            if r:
                tail = fa1.rstrip(b"\xcc")
                print("    fa1 216 -> 206 bytes in its room of 272: %d bytes int3 after it" % (len(fa1) - len(tail)))
    ok = seen == {(False, "old"): False, (False, "+3s"): False, (True, "old"): False, (True, "+3s"): True}
    print("relink: %s" % ("an object is taken as changed only when its COFF stamp and its file time both changed"
                          if ok else "another rule: %s" % seen))
    return ok


def probe_stamps(lab):
    d = lab.dir("stamps")
    main_c(d, ["fa0"])
    write(d, "a.c", nops("fa", [10]))
    lab.cl(d, "m.c", "a.c")
    lab.linkrun(d, ["m.obj", "a.obj"])
    s1 = stamps(os.path.join(d, "t.exe"))
    time.sleep(2)
    write(d, "a.c", nops("fa", [12]))
    lab.cl(d, "a.c")
    os.utime(os.path.join(d, "a.obj"), None)
    lab.linkrun(d, ["m.obj", "a.obj"])
    s2 = stamps(os.path.join(d, "t.exe"))
    time.sleep(2)
    os.unlink(os.path.join(d, "t.ilk"))
    lab.linkrun(d, ["m.obj", "a.obj"])
    s3 = stamps(os.path.join(d, "t.exe"))
    for tag, s in (("full", s1), ("incremental", s2), ("full, the PDB kept", s3)):
        print("  %-20s coff %d debug %d signature %d age %d" % (tag, s["coff"], s["debug"], s["sig"], s["age"]))
    ok = (s1["coff"] == s1["debug"] == s1["sig"] and s1["age"] == 1 and s2["coff"] > s1["coff"]
          and s2["debug"] == s1["debug"] and s2["sig"] == s1["sig"] and s2["age"] == 2
          and s3["debug"] == s3["coff"] > s2["coff"] and s3["sig"] == s1["sig"] and s3["age"] == 3)
    print("stamps: %s" % ("a full link sets the COFF and debug stamps, an incremental one the COFF stamp; the PDB "
                          "keeps its first signature, every link adds 1 to its age" if ok else "another rule"))
    return ok


def probe_textbss(lab):
    """40 functions of 3,500 nops (a reserve above the 0x10000 floor) and an inline of 3,000 in d1.cpp, and in
    d2.cpp or not: does a duplicate copy the link discards count; does an incremental link recompute it?"""
    d = lab.dir("textbss")
    dup = "inline void dup(void) { %s }\n" % " ".join(["__asm nop"] * 3000)
    write(d, "big.c", nops("big", [3500] * 40))
    write(d, "d1.cpp", dup + 'extern "C" void d1(void) { dup(); }\n')
    write(d, "d2.cpp", dup + 'extern "C" void d2(void) { dup(); }\n')
    write(d, "d2v1.cpp", 'extern "C" void d2(void) { }\n')
    main_c(d, ["big%d" % k for k in range(40)] + ["d1", "d2"])
    lab.cl(d, "big.c", "d1.cpp", "d2v1.cpp", "m.c")
    time.sleep(1.1)
    lab.cl(d, "d2.cpp")

    def link(objs, fresh=True):
        if fresh:
            for f in ("t.exe", "t.ilk", "t.pdb"):
                if os.path.exists(os.path.join(d, f)):
                    os.unlink(os.path.join(d, f))
        lab.linkrun(d, objs)
        return read_map(d)[1][".textbss"][1] & ~0xf

    shutil.copy(os.path.join(d, "d2v1.obj"), os.path.join(d, "dd.obj"))
    one = link(["m.obj", "big.obj", "d1.obj", "dd.obj"])
    time.sleep(2)
    shutil.copy(os.path.join(d, "d2.obj"), os.path.join(d, "dd.obj"))
    os.utime(os.path.join(d, "dd.obj"), None)
    inc = link(["m.obj", "big.obj", "d1.obj", "dd.obj"], fresh=False)
    two = link(["m.obj", "big.obj", "d1.obj", "dd.obj"])
    print("  full link, one copy of the inline: .textbss %#x" % one)
    print("  the second copy, incremental:      .textbss %#x" % inc)
    print("  full link, two copies:             .textbss %#x" % two)
    ok = two > one and inc == one
    print("textbss: %s" % ("a discarded duplicate counts; an incremental link keeps the full link's reserve" if ok
                           else "another rule"))
    return ok


def _fresh(d):
    for f in ("t.exe", "t.ilk", "t.pdb"):
        if os.path.exists(os.path.join(d, f)):
            os.unlink(os.path.join(d, f))


def probe_dups(lab):
    """An inline of N nops in d1.cpp and, or not, in d2.cpp (the link keeps d1's): does the discarded copy count
    in .textbss with its quarter or at its own size, and does it count in the .text group's pad?"""
    d = lab.dir("dups")
    ok = True
    for n in (300, 3000):
        dup = "inline void dup(void) { %s }\n" % " ".join(["__asm nop"] * n)
        write(d, "big.c", nops("big", [3500] * 40))
        write(d, "d1.cpp", dup + 'extern "C" void d1(void) { dup(); }\n')
        write(d, "d2.cpp", dup + 'extern "C" void d2(void) { dup(); }\n')
        write(d, "d2v1.cpp", 'extern "C" void d2(void) { }\n')
        main_c(d, ["big%d" % k for k in range(40)] + ["d1", "d2"])
        lab.cl(d, "big.c", "d1.cpp", "d2.cpp", "d2v1.cpp", "m.c")
        got = {}
        for v in ("d2v1", "d2"):
            _fresh(d)
            lab.linkrun(d, ["m.obj", "big.obj", "d1.obj", v + ".obj"])
            got[v] = read_map(d)[1]
        sz = sizes(d, "d2.obj", "d2v1.obj")
        grow = mslink.room(sz["_d2"]) - mslink.room(sz["_d2"] - 5)       # d2's own room, a call more
        end = got["d2"][".text"][1] - got["d2v1"][".text"][1]
        res = (got["d2"][".textbss"][1] & ~0xf) - (got["d2v1"][".textbss"][1] & ~0xf)
        print("  inline of %4d bytes: the .text group ends %+d bytes (d2's own room %+d); .textbss %+#x" % (
            n, end, grow, res))
        ok = ok and abs(end) < 16
        if n == 3000:
            # half of the copy, rounded to the file alignment's half: its own size gives 0x600, its room 0x700+
            ok = ok and res == 0x600
    print("dups: %s" % ("a discarded copy counts in .textbss at its own size (no quarter) and not in the group's pad"
                        if ok else "another rule"))
    return ok


def probe_libfull(lab):
    """A library member changed between two links: incremental or full (the debug directory's stamp)?"""
    d = lab.dir("libfull")
    write(d, "a.c", nops("fa", [100]))
    write(d, "b.c", "void fb0(void){ __asm nop }\n")
    main_c(d, ["fa0", "fb0"])
    lab.cl(d, "a.c", "b.c", "m.c")
    lab.lib(d, "b.lib", "b.obj")
    _fresh(d)
    lab.linkrun(d, ["m.obj", "a.obj", "b.lib"])
    one = stamps(os.path.join(d, "t.exe"))
    time.sleep(2.2)
    write(d, "b.c", "void fb0(void){ __asm nop __asm nop }\n")
    lab.cl(d, "b.c")
    lab.lib(d, "b.lib", "b.obj")
    lab.linkrun(d, ["m.obj", "a.obj", "b.lib"])
    two = stamps(os.path.join(d, "t.exe"))
    full = two["debug"] != one["debug"]
    print("  debug stamp %#x -> %#x, age %d -> %d" % (one["debug"], two["debug"], one["age"], two["age"]))
    print("libfull: %s" % ("a changed library makes the next link a full one" if full else "another rule"))
    return full


# run by gdb (its python) against LINK.EXE 6.00: each contribution the `.text` sum adds, at 0x004093e5 (esi: the
# contribution's size field; esi-4 its characteristics; esi+16 its module, whose first two words point at its
# name), and at 0x00442708 the sum (eax) and the modules' names
GDB_SUM = """python
import struct
inf = gdb.selected_inferior()
mods = set()
def rd(a, n):
    try:
        return bytes(inf.read_memory(a, n))
    except Exception:
        return None
def reg(r):
    return int(gdb.parse_and_eval("$" + r)) & 0xffffffff
def word(a):
    return struct.unpack("<I", rd(a, 4))[0]
class Contribution(gdb.Breakpoint):
    def stop(self):
        esi = reg("esi")
        mod = word(esi + 16)
        mods.add(mod)
        print("C %x %x %x %x" % (word(esi), word(esi - 4), mod, reg("edi")))
        return False
class Sum(gdb.Breakpoint):
    def stop(self):
        print("SUM %x" % reg("eax"))
        for q in sorted(mods):
            w = rd(q, 8)
            for p in (struct.unpack("<2I", w)[::-1] if w else ()):
                b = rd(p, 200) if p > 0x10000 else None
                if b and b[0]:
                    print("N %x %s" % (q, b.split(b"\\0")[0].decode("latin1")))
                    break
        return False
Contribution("*0x004093e5")
Sum("*0x00442708")
end
continue
"""


def observe_sum(build):
    """The build's last `ssm link` stage linked again in full, LINK.EXE under winedbg's gdb proxy: every
    contribution the `.text` sum adds (0x004093e5: its size field, its characteristics, its module) and the sum
    (0x00442708); per module, the discarded copies (characteristics 0x800, no quarter) and what the sum would be
    without them.  Nothing linked is run."""
    import pty
    import select
    import tempfile
    os.environ["SSM_BUILD"] = build
    cfg = config.Config()
    src = os.path.join(mslink.link_dir(cfg), "d")
    if not os.path.isdir(src):
        print("sum: no stage; run `bin/ssm --build %s link` first" % build)
        return False
    work = cfg.work + "-probes"
    stage = os.path.join(work, "sum-stage")
    shutil.rmtree(stage, ignore_errors=True)
    shutil.copytree(src, stage, symlinks=True)
    o = mslink.opts(cfg)
    proj = os.path.join(stage, *mslink._drive_as(cfg)[1], *[x for x in re.split(r"[\\/]", o["project"]) if x])
    base = os.path.splitext(o.get("output", "out.exe").replace("\\", "/"))[0]
    for ext in (".exe", ".ilk", ".pdb", ".map"):
        p = os.path.join(proj, *(base + ext).split("/"))
        if os.path.exists(p):
            os.unlink(p)
    prefix = mslink.prefix_up(cfg)
    dd = os.path.join(prefix, "dosdevices", mslink._drive_as(cfg)[0] + ":")
    if os.path.lexists(dd):
        os.unlink(dd)
    os.symlink(stage, dd)
    env = msvc.env(prefix)
    link_exe, e = mscrt.tool(cfg, prefix, "LINK.EXE")
    env.update(e, WINEPRELOADRESERVE=o.get("reserve") or mslink.RESERVE)
    script = GDB_SUM
    master, slave = pty.openpty()
    p = subprocess.Popen(["winedbg", "--gdb", "--no-start", link_exe, "@link.rsp"], cwd=proj, env=env,
                         stdin=subprocess.DEVNULL, stdout=slave, stderr=slave)
    os.close(slave)
    buf, port, t = b"", None, time.time()
    while port is None and time.time() - t < 60 and p.poll() is None:
        if select.select([master], [], [], 1)[0]:
            buf += os.read(master, 4096)
            m = re.search(rb"target remote localhost:(\d+)", buf)
            port = m and m.group(1).decode()
    fd, path = tempfile.mkstemp(suffix=".gdb", dir=work)
    with os.fdopen(fd, "w") as f:
        f.write(script)
    g = subprocess.run(["gdb", "-batch", "-nx", "-ex", "set pagination off", "-ex", "set architecture i386",
                        "-ex", "target remote localhost:%s" % port, "-x", path],
                       capture_output=True, text=True, errors="replace", timeout=3000)
    try:
        p.wait(timeout=60)
    except subprocess.TimeoutExpired:
        p.kill()
    os.close(master)
    os.unlink(path)
    subprocess.run(["wineserver", "-k"], env=bcc._env(prefix), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)
    rows, names, total = [], {}, None
    for l in g.stdout.splitlines():
        f = l.split()
        if l.startswith("C "):
            rows.append((int(f[1], 16), int(f[2], 16), int(f[3], 16), int(f[4], 16)))
        elif l.startswith("N "):
            names[int(f[1], 16)] = f[2].split("\\")[-1]
        elif l.startswith("SUM "):
            total = int(f[1], 16)

    def run(skip=None):
        edi = 0
        for size, ch, mod, _ in rows:
            if skip is not None and mod == skip and ch & 0x800:
                continue
            a = 1 << (((ch >> 20) & 0xf) - 1) if (ch >> 20) & 0xf else 16
            edi = ((edi + a - 1) // a * a if size else edi) + size
        return edi
    s = run()
    print("sum: %d contributions, %#x (rounded by LINK.EXE: %#x, the reserve %#x); the running totals %s" % (
        len(rows), s, total or 0, mslink.textbss(total or 0),
        "agree with LINK.EXE's" if all(r[3] == x for r, x in zip(rows, _running(rows))) else "DIFFER from LINK.EXE's"))
    per = collections.Counter()
    for size, ch, mod, _ in rows:
        if ch & 0x800:
            per[mod] += size
    for mod, n in sorted(per.items(), key=lambda kv: kv[1]):
        print("  %-28s discarded copies %6d bytes; the sum without them %#x" % (names.get(mod, "%x" % mod), n,
                                                                              run(mod)))
    return total is not None


def _running(rows):
    edi, out = 0, []
    for size, ch, mod, _ in rows:
        out.append(edi)
        a = 1 << (((ch >> 20) & 0xf) - 1) if (ch >> 20) & 0xf else 16
        edi = ((edi + a - 1) // a * a if size else edi) + size
    return out


def probe_bss(build, rel, after, n):
    """FILE compiled with N static data members declared after the line AFTER (cl's generated-name counter
    moved by N): its .bss symbols in order."""
    lab = Lab(build)
    cfg = lab.cfg
    src = os.path.join(cfg.src, *rel.split("/"))
    text = open(src, errors="replace").read()
    assert text.count(after + "\n") == 1, after
    out = {}
    for k in range(n + 1):
        probe = "struct SsmProbe { %s };\n" % "".join("static int x%d;" % i for i in range(k)) if k else ""
        vd = lab.dir("bss-%d" % k, drive=False)
        name = os.path.basename(src)
        write(vd, name, text.replace(after + "\n", after + "\n" + probe))
        cwd, args, nm = msvc.command(cfg, src, vd, at=(vd, name))
        rc, t = lab.run("C:\\VC6\\VC98\\BIN\\CL.EXE", args, cwd)
        assert rc == 0, t[-600:]
        obj = bcc._find(vd, os.path.splitext(name)[0] + ".obj")
        raw = open(obj, "rb").read()
        ns = struct.unpack_from("<H", raw, 2)[0]
        names = [raw[20 + 40 * i:20 + 40 * i + 8].rstrip(b"\0").decode() for i in range(ns)]
        want = [i + 1 for i, x in enumerate(names) if x == ".bss"]
        rows = sorted((val, nm_) for i, (nm_, val, sec, typ, cls, aux) in coff._symbols(raw).items()
                      if sec in want and cls in (2, 3) and nm_ != ".bss")
        out[k] = rows
        print("%2d: %s" % (k, "  ".join("%#x %s" % (v, re.sub(r"@.*", "", s)[:24]) for v, s in rows)))
    lab.down()
    return out


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what == "bss":
        probe_bss(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 8)
        return 0
    if what == "sum":
        return 0 if observe_sum(sys.argv[2] if len(sys.argv) > 2 else "zed") else 1
    lab = Lab()
    ok = True
    try:
        for name, f in (("rooms", probe_rooms), ("pad", probe_pad), ("relink", probe_relink),
                        ("stamps", probe_stamps), ("textbss", probe_textbss), ("dups", probe_dups),
                        ("libfull", probe_libfull)):
            if what in (name, "all"):
                ok = f(lab) and ok
    finally:
        lab.down()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
