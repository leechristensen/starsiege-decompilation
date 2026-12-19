"""The C runtime the studio's Microsoft tools ran with, in the one respect that reaches the bytes: `qsort`.

LINK.EXE 6.00 (and CL.EXE, C1.DLL, C1XX.DLL, MSPDB60.DLL) import `qsort` from MSVCRT.dll.  LINK sorts with it
arrays whose comparator calls many elements equal (the import thunks of one DLL are equal to each other), and a
quicksort leaves equal elements in an order that is the algorithm's own.  Visual C++ 6.0's (the C runtime's
QSORT.C: the middle element swapped to the front, no median of three, a selection sort for 8 elements or
fewer, which rotates three equal elements a b c to b c a) is not wine's msvcrt's (a median of three, another
partition), so under wine the same LINK.EXE writes each DLL's imports in another order than on the studio's
machine: the same names, 664 bytes of Zed's `.idata` and 1888 of its `.text`, the operands that reach an import (measured 2026-12-17:
with the runtime's own qsort every DLL's import order is the original's, in Zed and in matilda2).

The machine has no Microsoft MSVCRT.DLL, but the compiler tree has the same function: LIBC.LIB's member
`build\\intel\\st_obj\\qsort.obj` is QSORT.C as Visual C++ 6.0's runtime was built.  `stage(cfg, prefix)` makes
a directory (`<work>/mscrt`) that stands for the tools' `VC98\\BIN` on such a machine:

  LINK.EXE, CL.EXE, ..   links to the files of the tree's VC98/BIN, untouched
  VCQSORT.dll            LIBC.LIB's qsort.obj, extracted by LIB.EXE and linked by LINK.EXE, exporting `qsort`
  WINECRT.dll            wine's own msvcrt.dll (the prefix's 32-bit one), copied under another name
  MSVCRT.dll             no code: an export table that forwards every name wine's msvcrt exports to WINECRT,
                         and `qsort` to VCQSORT (written here, `forwarder_dll`; LINK 6.0's .def syntax makes no
                         forwarders under wine)

A tool started from that directory with `WINEDLLOVERRIDES=msvcrt=n,b` (`tool(cfg, prefix, "LINK.EXE")`) loads
the MSVCRT.dll beside it (wine looks in the program's directory first; a native-first override is needed,
else the builtin wins), and with it every other module of the process that imports MSVCRT (MSPDB60.DLL, wine's
own DLLs): one runtime state, wine's, and one function that is Microsoft's.  Nothing of the tools is changed.
"""
import fcntl
import hashlib
import os
import shutil
import struct
import subprocess

from . import bcc, image

VERSION = 1
QSORT_MEMBER = "build\\intel\\st_obj\\qsort.obj"
BASE = 0x6A100000


def exports(path):
    """The names a PE DLL exports, in its name table's order."""
    p = image.PE(path)
    rva, size = p.dirs[0]
    if not rva:
        return []
    _, _, _, _, _, _, nfun, nnames, _, names, _ = struct.unpack_from("<IIHHIIIIIII", p.mem, rva)
    return [p.cstr(struct.unpack_from("<I", p.mem, names + 4 * k)[0]) for k in range(nnames)]


def forwarder_dll(path, name, forwards, base=BASE):
    """Write a 32-bit DLL `name` with no code: an export directory whose every entry is a forwarder
    (`forwards`: [(exported name, "MODULE.name")]), one read-only section, an empty relocation block."""
    forwards = sorted(forwards, key=lambda f: f[0].encode("latin1"))      # the loader searches the names
    n = len(forwards)
    rva0 = 0x1000
    off = 40                                              # the directory
    eat, npt, ords = off, off + 4 * n, off + 8 * n
    strs = ords + 2 * n
    blob = bytearray()

    def put(s):
        at = strs + len(blob)
        blob.extend(s.encode("latin1") + b"\0")
        return rva0 + at
    dllname = put(name)
    name_rva = [put(a) for a, _ in forwards]
    fwd_rva = [put(b) for _, b in forwards]
    exp_size = strs + len(blob)
    sec = bytearray(exp_size)
    struct.pack_into("<IIHHIIIIIII", sec, 0, 0, 0, 0, 0, dllname, 1, n, n, rva0 + eat, rva0 + npt, rva0 + ords)
    for k in range(n):
        struct.pack_into("<I", sec, eat + 4 * k, fwd_rva[k])
        struct.pack_into("<I", sec, npt + 4 * k, name_rva[k])
        struct.pack_into("<H", sec, ords + 2 * k, k)
    sec[strs:] = blob
    while len(sec) % 4:
        sec.append(0)
    reloc = len(sec)
    sec += struct.pack("<II", 0, 8)                       # one block, no entries
    vsize = len(sec)
    raw = (vsize + 0x1FF) & ~0x1FF
    hdr = bytearray(0x200)
    hdr[0:2] = b"MZ"
    struct.pack_into("<I", hdr, 0x3C, 0x40)
    hdr[0x40:0x44] = b"PE\0\0"
    struct.pack_into("<HHIIIHH", hdr, 0x44, 0x14C, 1, 0, 0, 0, 224, 0x2102)       # executable, 32-bit, DLL
    o = 0x58
    struct.pack_into("<HBBIIIIIIIIIHHHHHHIIIIHHIIIIII", hdr, o, 0x10B, 6, 0, 0, raw, 0, 0, 0, rva0, base, 0x1000,
                     0x200, 4, 0, 0, 0, 4, 0, 0, rva0 + ((vsize + 0xFFF) & ~0xFFF), 0x200, 0, 2, 0, 0x100000, 0x1000,
                     0x100000, 0x1000, 0, 16)
    dirs = o + 96
    struct.pack_into("<II", hdr, dirs, rva0, exp_size)                            # export
    struct.pack_into("<II", hdr, dirs + 8 * 5, rva0 + reloc, 8)                   # base relocations
    st = o + 224
    hdr[st:st + 8] = b".rdata\0\0"
    struct.pack_into("<IIIIIIHHI", hdr, st + 8, vsize, rva0, raw, 0x200, 0, 0, 0, 0, 0x40000040)
    with open(path, "wb") as f:
        f.write(hdr + sec + bytes(raw - vsize))


def wine_msvcrt(prefix):
    """The prefix's 32-bit msvcrt.dll (wine's)."""
    for d in ("syswow64", "system32"):
        p = bcc._find(os.path.join(prefix, "drive_c", "windows", d), "msvcrt.dll")
        if p:
            with open(p, "rb") as f:
                b = f.read(0x400)
            lf = struct.unpack_from("<I", b, 0x3C)[0]
            if b[lf:lf + 4] == b"PE\0\0" and struct.unpack_from("<H", b, lf + 4)[0] == 0x14C:
                return p
    return None


_SHA = {}


def _sha(p):
    """A file's SHA-1, read once per process and state of the file."""
    st = os.stat(p)
    k = (os.path.realpath(p), st.st_size, st.st_mtime_ns)
    if k not in _SHA:
        with open(p, "rb") as f:
            _SHA[k] = hashlib.sha1(f.read()).hexdigest()
    return _SHA[k]


def _key(cfg, crt, libc, bindir):
    """What the stage is made from: the two files' content (every worker's prefix has its own path to wine's
    msvcrt, the same file) and the names in the tools' directory."""
    h = hashlib.sha1(repr(VERSION).encode())
    for p in (crt, libc):
        h.update(_sha(p).encode())
    h.update("\n".join(sorted(os.listdir(bindir))).encode())
    return h.hexdigest()


def stage(cfg, prefix):
    """The directory the Microsoft tools run from (see above), made once per content -> its path, or None
    when the tree has no LIBC.LIB or the prefix no 32-bit msvcrt (the tools then run as they are, with wine's
    qsort: the caller says so)."""
    from . import msvc
    bindir = os.path.join(cfg.bc, "VC98", "BIN")
    libc = bcc._find(os.path.join(cfg.bc, "VC98", "LIB"), "LIBC.LIB")
    crt = wine_msvcrt(prefix)
    if not libc or not crt or not os.path.isdir(bindir):
        return None
    d = os.path.join(cfg.work, "mscrt")
    key = _key(cfg, crt, libc, bindir)
    mark = os.path.join(d, ".key")

    def ready():
        try:
            with open(mark) as f:
                return f.read() == key
        except OSError:
            return False
    if ready():
        return d
    os.makedirs(cfg.work, exist_ok=True)
    with open(d + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if ready():
            return d
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        env = msvc.env(prefix)
        tree = "C:\\%s\\VC98" % msvc.TREE
        r = subprocess.run(["wine", tree + "\\BIN\\LIB.EXE", "/nologo", "/extract:" + QSORT_MEMBER, "/out:qsort.obj",
                            tree + "\\LIB\\LIBC.LIB"], cwd=d, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                           text=True, errors="replace")
        if r.returncode or not os.path.exists(os.path.join(d, "qsort.obj")):
            raise RuntimeError("mscrt: LIB.EXE did not extract %s from LIBC.LIB: %s" % (QSORT_MEMBER, (r.stdout + r.stderr)[-400:]))
        r = subprocess.run(["wine", tree + "\\BIN\\LINK.EXE", "/nologo", "/dll", "/noentry", "/nodefaultlib",
                            "/machine:I386", "/export:qsort", "/out:VCQSORT.dll", "qsort.obj"], cwd=d, env=env,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
        if r.returncode or "qsort" not in exports(os.path.join(d, "VCQSORT.dll")):
            raise RuntimeError("mscrt: LINK.EXE did not make VCQSORT.dll: %s" % (r.stdout + r.stderr)[-400:])
        shutil.copyfile(crt, os.path.join(d, "WINECRT.dll"))
        names = exports(crt)
        if "qsort" not in names:
            raise RuntimeError("mscrt: %s exports no qsort" % crt)
        forwarder_dll(os.path.join(d, "MSVCRT.dll"), "MSVCRT.dll",
                      [(n, ("VCQSORT." if n == "qsort" else "WINECRT.") + n) for n in names])
        for n in os.listdir(bindir):
            if not os.path.lexists(os.path.join(d, n)):
                os.symlink(os.path.join(bindir, n), os.path.join(d, n))
        with open(mark, "w") as f:
            f.write(key)
    return d


def tool(cfg, prefix, exe):
    """(the path to start `exe` (LINK.EXE, LIB.EXE, CL.EXE) by, environment to add) so that it runs with the
    runtime's qsort; without a stage, the tree's own path and nothing."""
    from . import msvc
    d = stage(cfg, prefix)
    if d is None:
        return "C:\\%s\\VC98\\BIN\\%s" % (msvc.TREE, exe), {}
    ovr = os.environ.get("WINEDLLOVERRIDES")
    return bcc._win(os.path.join(d, exe)), {"WINEDLLOVERRIDES": "msvcrt=n,b" + (";" + ovr if ovr else "")}
