"""`ssm link` and `ssm image` for a Microsoft build (`"toolchain": "msvc"`): the studio's link as its project
ran it, and the linked PE beside the original.

The link (`cmd_link`), from the build's `link` key in ssm.json:

  project     the project's directory under the studio's drive (`Tools/Matilda`: D:\\darkstar\\Tools\\Matilda),
              the directory LINK.EXE and RC.EXE run in, so the CodeView record names the PDB as the studio's
              link did (`D:\\darkstar\\Tools\\Matilda\\Exe\\matilda2.pdb`)
  output      the output, relative to it (`Exe\\matilda2.exe`)
  objdir      the directory of the objects and compiled resources, relative to it (`Obj`, the default)
  flags       LINK.EXE's options (the project's LINK32_FLAGS, less the libraries and objects)
  objects     the project's objects in its make file's order: sources (their cached objects, copied to
              `Obj\\<stem>.obj`) and .rc scripts (RC.EXE to `Obj\\<stem>.res`) at their place in the list
  rc          RC.EXE's flags and include directories (under src)
  libs        the engine's libraries in the order the link line names them: each a `name`, the library's
              directory under src (`dir`) and its members in its make file's order (`members`, stems); LIB.EXE
              writes `D:\\darkstar\\lib\\<name>.lib` from the members the build compiles, in that order (a
              member the build does not compile is left out and counted: nothing of it is in the image)
  reserve     WINEPRELOADRESERVE for LINK.EXE: 6.00 maps its incremental-link database at 0x40000000, which
              wine's own reservations otherwise take (the link then fails with LNK1201/LNK1104)
  history     for a build that is no `msvc.project`: the build before the last, `{"texts": dir, "rebuilt":
              [files]}` (`earlier_objects`; Zed's), linked in full before the last build's objects of
              `rebuilt` are put over it and linked incrementally

The stage (`<work>/link/d`, the studio's drive D: in the link's private prefix) is emptied first, so no `.ilk`
of an earlier `ssm link` is read: the first LINK.EXE run is a full link.  The objects are the scan's (stale
ones compiled first); the CRT, MFC and Win32 import libraries are the compiler tree's (C:\\VC6, `LIB`).  LIB.EXE
and LINK.EXE run from mscrt.py's stage, where the `qsort` they import from MSVCRT.dll is the C runtime's own
(LIBC.LIB's member) and not wine's: the order of the imports inside each DLL is that function's order of equal
keys.

The link history.  The flags are `/incremental:yes`, and an incrementally linked image is not a function of
its last objects alone: a full link gives each function of a command-line object room for a quarter of its
size more (`room`: `size + size / 4`, the next at a multiple of 16; a library member's is its size), ends each
code group with a pad computed from the sizes then (`group_end`), and reserves `.textbss` from the `.text`
section's sum (`textbss`); a later link keeps all three and writes each function of a changed object into the
room it has, int3 after it (reference/MSLINK.md has each rule and where it was read or measured).  So where
the original's image keeps the rooms of an earlier text, the link is run as the project's builds ran it: a
build with `msvc.project` (msproj.py) gives its sessions' objects, the first session's are linked in full, and
each later session's are copied over them and linked again in the same stage, incrementally.  A build without
one may name the build before its last in `link.history` (`earlier_objects`): the files that build compiled
again, each from an earlier text where one stands in for it; their objects are linked in full with the rest,
then the scan's objects of those files are put over them and linked incrementally.  LINK.EXE takes
an object as changed only when its file's modification time (whole seconds) and its COFF header's time stamp
both differ from the link before's, so each later session's objects are given a time two seconds after the
newest of the link before (their stamps differ: msproj.py starts each build in a later second), and a link
that changes nothing is named.  The time stamps follow (a full link sets the COFF header's and the debug
directory's, an incremental one the COFF header's alone; a new PDB's signature is its first link's time and
its age 1, and each link that writes it, full or incremental, adds 1 and keeps the signature): they are the
stamp's fields.  The cache's objects, which the scan judges and link.json records, are the last session's.

The image (`cmd_image`): every header field, the Rich header, the section table, the bytes of each section
and of the debug data after them, the imports per DLL (names and order), the incremental-link thunk table's
order, and each function's and data symbol's address against the original's (state/functions.tsv,
state/symbols.tsv) from our map: the runs of one distance, and the functions whose room differs.  The stamp
(`fields`, `stamp`) sets the fields the link fills from the clock or its own run, nothing else.
"""
import collections
import fcntl
import hashlib
import json
import ntpath
import os
import re
import shutil
import struct
import subprocess
import time

from . import bcc, image, mscrt, msproj, msvc

RESERVE = "3fff0000-40400000"
LOG = "link.log"
TOKENS = "link.json"


# ---------------------------------------------------------------------------------------------- places

def opts(cfg):
    return cfg.raw.get("link") or {}


def link_dir(cfg):
    return os.path.join(cfg.work, "link")


def out_name(cfg):
    return ntpath.basename(opts(cfg).get("output") or "out.exe")


def exe_path(cfg, out=None):
    return os.path.join(out or link_dir(cfg), out_name(cfg))


def map_path(cfg, out=None):
    return os.path.splitext(exe_path(cfg, out))[0] + ".map"


def _rel(cfg, p):
    return os.path.relpath(p, cfg.src).replace(os.sep, "/")


def _drive_as(cfg):
    drv = (cfg.raw.get("msvc") or {}).get("drive") or {}
    return drv.get("letter", "D").lower(), [x for x in re.split(r"[\\/]", drv.get("as", "darkstar")) if x]


def prefix_up(cfg):
    """The link's private prefix (`<work>/link/wine-0`): C:\\VC6 the build's tree, no studio drive of the
    compiles' (the caller points the drive at the stage)."""
    class C:
        pass
    c = C()
    c.work, c.wine_template, c.bc = link_dir(cfg), cfg.wine_template, cfg.bc
    c.masm = getattr(cfg, "masm", None)
    c.raw = {"toolchain": "msvc"}
    return bcc.prefix_up(c, 0)


def prefix_down(cfg):
    p = os.path.join(link_dir(cfg), "wine-0")
    if os.path.isdir(p):
        subprocess.run(["wineserver", "-k"], env=bcc._env(p), stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ---------------------------------------------------------------------------------------------- inputs

def members(cfg, lib, sources):
    """[(stem, source or None)] of one `libs` entry, in its order: each stem found among the build's sources
    under the library's directory (any case, .cpp or .asm); a stem named twice is taken once."""
    by = {}
    for s in sources:
        r = _rel(cfg, s)
        if r.split("/", 1)[0].lower() == lib["dir"].lower():
            by.setdefault(os.path.splitext(os.path.basename(r))[0].lower(), s)
    out, seen = [], set()
    for stem in lib["members"].split():
        if stem.lower() in seen:
            continue
        seen.add(stem.lower())
        out.append((stem, by.get(stem.lower())))
    return out


def earlier_objects(cfg, built):
    """The link history of a build that is no `msvc.project` (`link.history`: Zed's):

        "history": {"texts": "tools/Zed/earlier", "rebuilt": ["tools/Zed/THRED.cpp", "tools/Zed/THREDView.cpp"]}

    the build before the last: every object as the scan built it, but each file of `rebuilt`, compiled again,
    from the file of the same name in `texts` where there is one (an earlier text, which the directory's README
    accounts for), else from its own text.  -> ([{source: that object}, {source: the scan's object}] (the full
    link's, then the files the last build compiled again, linked incrementally), problems), or ([], []).

    Each object is compiled as the scan compiles the file, under its own name on the studio's drive (a stand-in
    is put in its place there: msproj._overlay_drive) with the precompiled header the file uses, into
    `<work>/link/earlier`: in another second than the scan's object, so the two COFF time stamps differ."""
    h = opts(cfg).get("history")
    if not h:
        return [], []
    prefix = bcc.prefix_up(cfg, 0)
    msvc.map_tree(cfg, prefix)
    tdir = os.path.join(cfg.src, *h["texts"].split("/")) if h.get("texts") else None
    texts = {}
    if tdir and os.path.isdir(tdir):
        have = {n.lower(): os.path.join(tdir, n) for n in os.listdir(tdir)}
        for rel in h.get("rebuilt") or []:
            t = have.get(os.path.basename(rel).lower())
            if t:
                texts[os.path.join(cfg.src, *rel.split("/"))] = t
    d = os.path.join(link_dir(cfg), "earlier")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    first, last, problems = {}, {}, []
    try:
        if texts:
            msproj._map_drive(cfg, prefix, msproj._overlay_drive(cfg, os.path.join(d, "drive"), texts))
        for rel in h.get("rebuilt") or []:
            s = os.path.join(cfg.src, *rel.split("/"))
            final = built.get(s, (None,))[0]
            if final is None:
                problems.append("%s: link.history names it, and the build did not compile it" % rel)
                continue
            out = os.path.join(d, os.path.splitext(os.path.basename(s))[0] + ".obj")
            obj, log, _ = msvc.compile_one(cfg, s, prefix, out=out)
            if obj is None:
                problems.append("%s: its earlier object did not compile: %s" % (rel, log.strip()[-300:]))
                continue
            first[s], last[s] = obj, final
    finally:
        if texts:
            msproj._map_drive(cfg, prefix, msvc.drive_dir(cfg))
    return ([first, last], problems) if first else ([], problems)


def read_log(text):
    """(unresolved symbols, warnings by code, errors) from LINK.EXE's output."""
    unres, warn, err = [], collections.Counter(), []
    for line in text.splitlines():
        m = re.search(r"unresolved external symbol (\S+)", line)
        if m:
            unres.append(m.group(1))
            continue
        m = re.search(r"warning (LNK\d+)", line)
        if m:
            warn[m.group(1)] += 1
            continue
        if re.search(r"(fatal )?error (LNK|RC|CVT)\d+", line):
            err.append(line.strip())
    return unres, warn, err


# ---------------------------------------------------------------------------------------------- the link

def cmd_link(cfg, a):
    o = opts(cfg)
    if not o.get("project") or not o.get("objects"):
        print("ssm link: the build has no `link` (project, objects) in ssm.json: a Microsoft build links as its "
              "project did (mslink.py)")
        return 2
    t0 = time.time()
    out = os.path.abspath(a.out) if a.out else link_dir(cfg)
    if out == cfg.root or out.startswith(cfg.root + os.sep):
        print("ssm link: --out must be outside the repository")
        return 2
    os.makedirs(link_dir(cfg), exist_ok=True)
    os.makedirs(out, exist_ok=True)
    lock = open(os.path.join(link_dir(cfg), ".lock"), "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("ssm link: another link is running in this checkout")
        return 2
    sources = cfg.sources()
    built = bcc.build(cfg, sources, getattr(a, "jobs", None))
    failed = sorted(_rel(cfg, s) for s, r in built.items() if r[0] is None)
    t1 = time.time()
    letter, as_ = _drive_as(cfg)
    stage = os.path.join(link_dir(cfg), "d")
    shutil.rmtree(stage, ignore_errors=True)
    proj_parts = [x for x in re.split(r"[\\/]", o["project"]) if x]
    proj = os.path.join(stage, *as_, *proj_parts)
    libdir = os.path.join(stage, *as_, "lib")
    outrel = o.get("output", "out.exe").replace("\\", "/")
    objdir = o.get("objdir") or "Obj"
    for d in (os.path.join(proj, objdir), os.path.join(proj, os.path.dirname(outrel)), libdir):
        os.makedirs(d, exist_ok=True)
    prefix = prefix_up(cfg)
    dd = os.path.join(prefix, "dosdevices", letter + ":")
    if os.path.lexists(dd):
        os.unlink(dd)
    os.symlink(stage, dd)
    env = msvc.env(prefix)
    # LIB.EXE (which runs LINK /lib) and LINK.EXE with the C runtime's own qsort (mscrt.py): the order of each
    # DLL's imports is that function's
    lib_exe, crt_env = mscrt.tool(cfg, prefix, "LIB.EXE")
    link_exe, _ = mscrt.tool(cfg, prefix, "LINK.EXE")
    env.update(crt_env)
    drive_win = "%s:\\%s" % (letter.upper(), "\\".join(as_))
    problems, notes = [], []
    # a project built in sessions (msvc.project): each session's objects, oldest first; the link runs once per
    # session, the first a full link, the others incremental
    if msproj.opts(cfg):
        history = msproj.sessions_objects(cfg, bcc.prefix_up(cfg, 0))
    else:
        history, bad = earlier_objects(cfg, built)
        problems += bad
    staged = {}                                   # source -> its staged object
    tokens = []                                   # (what, key, staged name, source object or None)
    try:
        # the engine's libraries, each in its make file's member order
        lib_args, nmembers, nleft = [], 0, []
        for lib in o.get("libs") or []:
            ld = os.path.join(link_dir(cfg), "libobj", lib["name"])
            shutil.rmtree(ld, ignore_errors=True)
            os.makedirs(ld)
            names = []
            for stem, s in members(cfg, lib, sources):
                if s is None:
                    nleft.append("%s:%s" % (lib["name"], stem))
                    continue
                obj = built.get(s, (None,))[0]
                if obj is None:
                    problems.append("%s: did not compile; left out of %s" % (_rel(cfg, s), lib["name"]))
                    continue
                n = os.path.splitext(os.path.basename(s))[0] + ".obj"
                shutil.copy(obj, os.path.join(ld, n))
                names.append(n)
                tokens.append(("member", "%s:%s" % (lib["name"], _rel(cfg, s)), n, obj))
            nmembers += len(names)
            r = subprocess.run(["wine", lib_exe, "/nologo",
                                "/OUT:%s\\lib\\%s.lib" % (drive_win, lib["name"])] + names,
                               cwd=ld, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
            if r.returncode or not os.path.exists(os.path.join(libdir, lib["name"] + ".lib")):
                problems.append("lib %s: LIB.EXE exit %d: %s" % (lib["name"], r.returncode, (r.stdout + r.stderr).strip()[-300:]))
            lib_args.append("\\%s\\lib\\%s.lib" % ("\\".join(as_), lib["name"]))
        # the project's objects and resources, in its order
        objs, rcs = [], 0
        rc = o.get("rc") or {}
        srcs = {_rel(cfg, s): s for s in sources}
        for key in o["objects"]:
            stem = os.path.splitext(os.path.basename(key))[0]
            if key.lower().endswith(".rc"):
                rcfile = os.path.join(cfg.src, *key.split("/"))
                args = (rc.get("flags") or "").split() + ["/fo" + "%s\\%s.res" % (objdir, stem)]
                for d in rc.get("include") or []:
                    args += ["/i", msvc.win(cfg, os.path.join(cfg.src, *d.split("/")))]
                r = subprocess.run(["wine", "C:\\%s\\MSDEV98\\BIN\\RC.EXE" % msvc.TREE] + args + [bcc._win(rcfile)],
                                   cwd=proj, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
                if r.returncode or not os.path.exists(os.path.join(proj, objdir, stem + ".res")):
                    problems.append("%s: RC.EXE exit %d: %s" % (key, r.returncode, (r.stdout + r.stderr).strip()[-300:]))
                    continue
                objs.append("%s\\%s.res" % (objdir, stem))
                tokens.append(("resource", key, stem + ".res", None))
                rcs += 1
                continue
            s = srcs.get(key)
            if s is None:
                problems.append("%s: not a source of the build" % key)
                continue
            obj = built[s][0]
            if obj is None:
                problems.append("%s: did not compile; left out" % key)
                continue
            first = history[0].get(s) if history else None       # the object the first session made
            staged[s] = os.path.join(proj, objdir, stem + ".obj")
            shutil.copy(first or obj, staged[s])
            objs.append("%s\\%s.obj" % (objdir, stem))
            tokens.append(("object", key, stem + ".obj", obj))
        mapname = os.path.splitext(o.get("output", "out.exe"))[0] + ".map"
        args = lib_args + (o.get("flags") or "").split() + ["/out:" + o.get("output", "out.exe"), "/map:" + mapname] + objs
        with open(os.path.join(proj, "link.rsp"), "w") as f:
            f.write(" ".join(args) + "\r\n")
        t2 = time.time()

        def run_link():
            return subprocess.run(["wine", link_exe, "@link.rsp"], cwd=proj,
                                  env=dict(env, WINEPRELOADRESERVE=o.get("reserve") or RESERVE),
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace",
                                  timeout=900)
        r = run_link()
        text = r.stdout + r.stderr
        relinked = []
        for k in range(1, len(history)):
            if r.returncode:
                break
            # the next build's objects in place of the last one's.  LINK.EXE relinks an object only when both its
            # file's time (in whole seconds) and its COFF header's time stamp differ from those of the link
            # before (measured, reference/MSLINK.md): each arrives two seconds after the newest object of that
            # link, and one whose stamp is the old object's is named (it would be left as it was)
            at_ = max(os.path.getmtime(p) for p in staged.values()) + 2
            n = 0
            for s, p in history[k].items():
                if p is None or s not in staged:
                    problems.append("%s: session %d did not compile it" % (_rel(cfg, s), k))
                    continue
                if _coff_stamp(p) == _coff_stamp(staged[s]):
                    problems.append("%s: session %d's object has the time stamp of the one it replaces: LINK.EXE "
                                    "does not relink it" % (_rel(cfg, s), k))
                shutil.copy(p, staged[s])
                os.utime(staged[s], (at_, at_))
                n += 1
            relinked.append(n)
            before = _sha1(os.path.join(proj, *o.get("output", "out.exe").replace("\\", "/").split("/")))
            r = run_link()
            if not r.returncode and before == _sha1(os.path.join(proj, *o.get("output", "out.exe").replace("\\", "/").split("/"))):
                problems.append("link %d: LINK.EXE left the image as it was (no object taken as changed)" % (k + 1))
            text += "\n--- link %d (incremental: %d objects) ---\n" % (k + 1, n) + r.stdout + r.stderr
        t3 = time.time()
        with open(os.path.join(out, LOG), "w") as f:
            f.write(text)
        exe_rel = o.get("output", "out.exe").replace("\\", "/")
        for src_rel, dst in ((exe_rel, exe_path(cfg, out)), (mapname.replace("\\", "/"), map_path(cfg, out)),
                             (os.path.splitext(exe_rel)[0] + ".pdb", os.path.splitext(exe_path(cfg, out))[0] + ".pdb")):
            p = os.path.join(proj, *src_rel.split("/"))
            if os.path.exists(dst):
                os.unlink(dst)
            if os.path.exists(p):
                shutil.copy(p, dst)
        with open(os.path.join(out, TOKENS), "w") as f:
            json.dump({"tokens": tokens, "sha1": {k: _sha1(p) for _, k, _, p in tokens if p}}, f, indent=0)
    finally:
        prefix_down(cfg)
    exe = exe_path(cfg, out)
    ok = r.returncode == 0 and os.path.exists(exe) and os.path.getsize(exe) > 0
    unres, warn, err = read_log(text)
    print("link: %d objects, %d resource%s, %d libraries (%d members; %d named by the make files and not built); "
          "LINK.EXE exit %d; %s" % (sum(1 for t in tokens if t[0] == "object"), rcs, "" if rcs == 1 else "s",
                                    len(o.get("libs") or []), nmembers, len(nleft), r.returncode,
                                    "PE written: %s" % exe if ok else "no PE"))
    if history:
        print("history: %d link%s, %s: a full link%s" % (
            1 + len(relinked), "" if not relinked else "s",
            "the project's builds (msvc.project)" if msproj.opts(cfg) else "the build before the last (link.history)",
            "".join(", then %d object%s of the next build and an incremental link" % (n, "" if n == 1 else "s")
                    for n in relinked)))
    if failed:
        print("  did not compile: %s" % ", ".join(failed[:8]))
    for p in problems:
        print("  %s" % p)
    if ok:
        if getattr(a, "no_stamp", False):
            print("stamp: skipped (--no-stamp)")
        else:
            try:
                print(line(stamp(exe, cfg.exe, cfg)))
            except Refused as e:
                print("stamp: refused, nothing written: %s" % e)
    print("runtime: %s" % ("LINK.EXE ran with the C runtime's qsort (LIBC.LIB's qsort.obj; mscrt.py)" if crt_env else
                           "LINK.EXE ran with wine's qsort (no LIBC.LIB in the tree, or no 32-bit msvcrt.dll in the "
                           "prefix): each DLL's imports come out in another order than the studio's"))
    print("unresolved externals: %d%s" % (len(unres), (": " + " ".join(unres[:8])) if unres else ""))
    print("warnings: %s" % (", ".join("%s x%d" % kv for kv in sorted(warn.items())) or "none") +
          (" (LNK4099: the objects name a vc60.pdb the link does not have; nothing of it enters the image)"
           if "LNK4099" in warn else ""))
    for e in err[:8]:
        print("  %s" % e)
    print("times: compile %.1fs, libraries and resources %.1fs, LINK.EXE %.1fs" % (t1 - t0, t2 - t1, t3 - t2))
    return 0 if ok and not unres else 1


# ------------------------------------------------------------------- LINK.EXE 6.00's incremental layout
#
# reference/MSLINK.md has each rule with where it was read (LINK.EXE's code, addresses below) or measured.

def room(size):
    """The room a full incremental link gives a COMDAT function of a command-line object: its size and a
    quarter more, the next one at a multiple of 16 (measured; a library member's is its size to 16)."""
    return (size + size // 4 + 15) // 16 * 16


def sizes_for_room(r):
    """(lo, hi): the sizes `room` gives `r`, or None."""
    s = [n for n in range(max(0, (r - 16) * 4 // 5 - 4), r + 1) if room(n) == r]
    return (s[0], s[-1]) if s else None


def group_end(a, b):
    """Where a code group ends after its pad (0x0044143b..0x0044152f): `a` the group's laid-out size (the last
    contribution's quarter included), `b` its contributions' quarters (and a part that depends on their number,
    not their sizes).  pad = 25 (a - b) / 100 + 0x1000 - b, none if that is not positive."""
    pad = (25 * (a - b)) // 100 + 0x1000
    return a + (pad - b if pad > b else 0)


def textbss(total):
    """The Edit-and-Continue reserve from the `.text` section's sum (0x004092d0, rounded up to the file
    alignment by it; 0x00442708): half of it above 0x20000, else 0x10000.  An incremental link keeps the
    reserve of the full link before it (measured)."""
    return total >> 1 if (total & ~1) > 0x20000 else 0x10000


def _coff_stamp(path):
    with open(path, "rb") as f:
        return struct.unpack("<I", f.read(8)[4:8])[0]


def _sha1(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


# ---------------------------------------------------------------------------------------------- the stamp
#
# The fields a Microsoft link (6.00) fills from the clock or from its own run, which no input determines:
#
#   coff.TimeDateStamp            the link time
#   debug[k].TimeDateStamp        each debug directory entry's: the last FULL link's time (an incremental one
#                                 keeps it; measured)
#   CodeView NB10 signature       the PDB's signature: the time the PDB was created
#   CodeView NB10 age             the number of links that have written the PDB (1 for a first link: the
#                                 original's 4 says three links after the first wrote it)
#   opt.CheckSum                  0 in ours and the original's (no /release); stamped all the same
#
# and one kind the COMPILER fills from the clock, counted apart on the `stamp:` line:
#
#   __DATE__ / __TIME__ literals  `"Dec 16 2026"`, `"15:13:34"`: cl writes the time it compiled the file
#                                 (THRED.cpp's about box); no source form gives the studio's.  Each is found
#                                 from OUR map (a string literal of the object that holds it), its bytes in
#                                 our file checked to be a date or time of cl's format and within two days of
#                                 that object's own file time (so a literal the source spells is never one),
#                                 paired at the original's address of the symbol before it in the section
#                                 (state/symbols.tsv), where the original's bytes must be a date or time too
#
# Two full links of the same input differ in these and nowhere else (scripts/test_coff.py checks it).  Each
# is found by parsing OUR file (the COFF header, the optional header, the debug directory the data
# directory names and the CodeView record its entry points at, checked to read `NB10` and to lie in the
# file), paired with the original's field of the same name, and written with the original's value; no other
# byte is touched, so `ssm image` compares every other byte as LINK.EXE wrote it.

Field = collections.namedtuple("Field", "key off size kind")
TIME, RUN, CLOCK = "time stamp", "link count", "compile time"
_DATE = re.compile(rb"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) [ 123]\d \d{4}\0$")
_TIMEOFDAY = re.compile(rb"^[012]\d:[0-5]\d:[0-5]\d\0$")


class Refused(Exception):
    pass


def fields(path):
    p = image.PE(path)
    out = []
    lfanew = struct.unpack_from("<I", p.raw, 0x3C)[0]
    if p.raw[lfanew:lfanew + 4] != b"PE\0\0":
        raise Refused("no PE signature at 0x%x" % lfanew)
    for name, kind in (("coff.TimeDateStamp", TIME), ("opt.CheckSum", TIME)):
        off = next(o for n, o, _, _ in p.fields if n == name)
        out.append(Field(name, off, 4, kind))
    rva, size = p.dirs[6]
    if rva:
        base = p.fileoff(rva)
        if base is None or size % 28:
            raise Refused("the debug directory at RVA 0x%x is not in a section's raw data" % rva)
        for k in range(size // 28):
            e = base + 28 * k
            _, ts, _, _, typ, dsize, _, ptr = struct.unpack_from("<IIHHIIII", p.raw, e)
            out.append(Field("debug[%d].TimeDateStamp" % k, e + 4, 4, TIME))
            if typ == 2:                                  # CodeView
                if not (0 < ptr and ptr + dsize <= len(p.raw) and dsize >= 16 and p.raw[ptr:ptr + 4] == b"NB10"):
                    raise Refused("debug[%d]: no NB10 record at file offset 0x%x" % (k, ptr))
                out.append(Field("debug[%d].NB10.signature" % k, ptr + 8, 4, TIME))
                out.append(Field("debug[%d].NB10.age" % k, ptr + 12, 4, RUN))
    return out


def pairs(exe, original, cfg=None):
    g = {f.key: f for f in fields(original)}
    out = [(f, g.get(f.key)) for f in fields(exe)]
    if cfg is not None:
        out += clock_pairs(cfg, exe, original)
    return out


def clock_pairs(cfg, exe, original):
    """[(our Field, the original's Field)] of the __DATE__ and __TIME__ literals (see above)."""
    import datetime
    mp = map_path(cfg, os.path.dirname(exe))
    tp = os.path.join(os.path.dirname(exe), TOKENS)
    if not (os.path.exists(mp) and os.path.exists(tp)):
        return []
    with open(tp) as f:
        objs = {name.lower(): path for what, key, name, path in json.load(f)["tokens"] if path}
    po, pg = image.PE(exe), image.PE(original)
    syms = {}
    with open(mp, errors="replace") as f:
        for l in f:
            m = _MAPLINE.match(l)
            if m and int(m.group(1), 16):
                syms.setdefault(int(m.group(4), 16), (m.group(3), m.group(7)))
    orig, _, _ = originals(cfg)
    known = sorted((va, sym) for sym, va in orig.items())
    import bisect
    keys = [va for va, _ in known]
    out = []
    for va, (sym, obj) in sorted(syms.items()):
        if not (sym.startswith("??_C@_0M@") or sym.startswith("??_C@_08")):
            continue
        rva = va - po.base
        fo = po.fileoff(rva)
        if fo is None:
            continue
        rx = _DATE if sym.startswith("??_C@_0M@") else _TIMEOFDAY
        n = 12 if rx is _DATE else 9
        b = po.raw[fo:fo + n]
        if not rx.match(b):
            continue
        path = objs.get(obj.split(":")[-1].lower())
        if not path:
            continue
        t = datetime.datetime.fromtimestamp(os.path.getmtime(path))
        if rx is _DATE:
            when = datetime.datetime.strptime(b[:11].decode().replace("  ", " "), "%b %d %Y")
            if abs((when.date() - t.date()).days) > 2:
                continue
        # the original's place: the distance of the nearest symbol at or before it that state/ places
        k = bisect.bisect_right(keys, va) - 1
        d = None
        while k >= 0 and d is None:
            s_ = known[k][1]
            for ova, (osym, _) in ((a, x) for a, x in syms.items() if x[0] == s_):
                d = ova - known[k][0]
            k -= 1
        if d is None:
            continue
        go = pg.fileoff(va - d - pg.base)
        if go is None or not rx.match(pg.raw[go:go + n]):
            continue
        key = "%s %s" % ("__DATE__" if rx is _DATE else "__TIME__", obj)
        out.append((Field(key, fo, n, CLOCK), Field(key, go, n, CLOCK)))
    return out


def stamp(exe, original, cfg=None):
    """Write the original's value into each field of `pairs` -> a summary; the compiler's clock is counted apart."""
    ps = pairs(exe, original, cfg)
    with open(original, "rb") as f:
        g = f.read()
    with open(exe, "rb") as f:
        o = bytearray(f.read())
    tot = {"link": [0, 0, 0], "clock": [0, 0, 0]}               # fields, bytes, bytes changed
    kinds, unpaired, values = collections.Counter(), [], []
    for f, h in ps:
        if h is None or h.size != f.size:
            unpaired.append(f.key)
            continue
        new = g[h.off:h.off + h.size]
        t = tot["clock" if f.kind == CLOCK else "link"]
        t[0] += 1
        t[1] += f.size
        t[2] += sum(1 for x, y in zip(o[f.off:f.off + f.size], new) if x != y)
        values.append((f.key, bytes(o[f.off:f.off + f.size]), new))
        o[f.off:f.off + f.size] = new
        kinds[f.kind] += 1
    with open(exe, "r+b") as f:
        f.write(o)
    return {"fields": tot["link"][0], "bytes": tot["link"][1], "changed": tot["link"][2], "clock": tot["clock"],
            "kinds": {k: n for k, n in kinds.items() if k != CLOCK}, "unpaired": unpaired, "values": values}


def line(s):
    c = s.get("clock") or [0, 0, 0]
    return "stamp: %d fields, %d bytes set to the original's (%s); %d bytes changed%s%s" % (
        s["fields"], s["bytes"], ", ".join("%d %s" % (n, k) for k, n in sorted(s["kinds"].items())), s["changed"],
        "; and %d compile-time literal%s (cl's __DATE__/__TIME__), %d bytes set to the original's, %d changed" % (
            c[0], "" if c[0] == 1 else "s", c[1], c[2]) if c[0] else "",
        "; with no counterpart, left as linked: %s" % ", ".join(s["unpaired"]) if s["unpaired"] else "")


# ---------------------------------------------------------------------------------------------- the image

_MAPLINE = re.compile(r"^\s*([0-9a-fA-F]{4}):([0-9a-fA-F]{8})\s+(\S+)\s+([0-9a-fA-F]{8})\s+(f\s+)?(i\s+)?(\S+)\s*$")


def read_map(path):
    """{symbol: (va, object)} from LINK.EXE's map (publics and statics, the first of a name)."""
    out = {}
    with open(path, errors="replace") as f:
        for l in f:
            m = _MAPLINE.match(l)
            if m and int(m.group(1), 16):
                out.setdefault(m.group(3), (int(m.group(4), 16), m.group(7)))
    return out


def originals(cfg):
    """{symbol: va} of the original, from state/ (functions.tsv's rows with an address, symbols.tsv), and {symbol:
    every address state/ gives it}.  Either file can name one body by two symbols, identical code: Zed's
    symbols.tsv has `Point2I::operator()` with `Point2F::set` at 0x004cb010 (its row, 0x00483390, is where both
    links lay it out), matilda2's functions.tsv has it with `Point2I`'s constructor at 0x0042bff0 (the
    constructor's own body is at 0x00402c60, as symbols.tsv says).  A symbol is at the original's address when
    ours is any of them."""
    alts = collections.defaultdict(set)
    out = {}
    p = os.path.join(cfg.state, "symbols.tsv")
    if os.path.exists(p):
        for l in open(p):
            f = l.rstrip("\n").split("\t")
            if len(f) >= 2 and f[0].startswith("0x"):
                out.setdefault(f[1], int(f[0], 16))
                alts[f[1]].add(int(f[0], 16))
    rows = []
    p = os.path.join(cfg.state, "functions.tsv")
    if os.path.exists(p):
        for l in open(p):
            f = l.rstrip("\n").split("\t")
            if len(f) >= 5 and f[0].startswith("0x"):
                out.setdefault(f[4], int(f[0], 16))
                if f[1] in ("MATCH", "REF", "DIFF"):
                    alts[f[4]].add(int(f[0], 16))
                rows.append((int(f[0], 16), int(f[2] or 0), f[3], f[4], f[1]))
    return out, rows, alts


def _sections(p):
    return [(n, v["VirtualAddress"] + p.base, v["VirtualSize"], v["PointerToRawData"], v["SizeOfRawData"])
            for n, v in p.sections]


def _sec_of(secs, va):
    return next((n for n, a, vs, _, rs in secs if a <= va < a + max(vs, rs)), None)


def runs(pairs_):
    """[(original va, distance, symbol)] where the distance (ours - original) changes, in original order."""
    out, last = [], None
    for va, d, sym in sorted(pairs_):
        if d != last:
            out.append((va, d, sym))
            last = d
    return out


def imports(p):
    out = []
    for dll, names in _imports(p):
        out.append((dll, names))
    return out


def _imports(p):
    rva, _ = p.dirs[1]
    res = []
    d = rva
    while rva:
        ilt, _, _, name, iat = struct.unpack_from("<IIIII", p.mem, d)
        if not name:
            break
        names, k, arr = [], 0, ilt or iat
        while True:
            e = struct.unpack_from("<I", p.mem, arr + 4 * k)[0]
            if not e:
                break
            names.append("#%d" % (e & 0xFFFF) if e & 0x80000000 else p.cstr(e + 2))
            k += 1
        res.append((p.cstr(name), names))
        d += 20
    return res


def _inside_offsets(out):
    """{symbol: offset} of each symbol of the linked objects that names its COMDAT section and sits inside it
    (a virtual table after its locator's pointer), from the link's record (link.json)."""
    from . import coff
    p = os.path.join(out, TOKENS)
    res = {}
    if not os.path.exists(p):
        return res
    with open(p) as f:
        toks = json.load(f)["tokens"]
    for what, key, name, path in toks:
        if not path or not os.path.exists(path):
            continue
        for o in coff.load(path):
            for nm, (sec, off) in o.publics.items():
                if off and sec.name == nm:
                    res.setdefault(nm, off)
    return res


def compare(cfg, exe, full=False):
    from . import pe
    po, pg = image.PE(exe), image.PE(cfg.exe)
    so, sg = _sections(po), _sections(pg)
    ps = pairs(exe, cfg.exe, cfg)
    stamped = {f.key for f, h in ps if h is not None}
    stamped_off = set()
    for f, h in ps:
        if h is not None:
            stamped_off.update(range(f.off, f.off + f.size))
    r = {}
    # headers
    fo = {n: (o, s, v) for n, o, s, v in po.fields}
    fg = {n: (o, s, v) for n, o, s, v in pg.fields}
    r["fields"] = [(n, fo[n][2], fg[n][2], n in stamped) for n in fo if n in fg and fo[n][2] != fg[n][2]]
    lo, lg = struct.unpack_from("<I", po.raw, 0x3C)[0], struct.unpack_from("<I", pg.raw, 0x3C)[0]
    r["stub_rich"] = po.raw[:lo] == pg.raw[:lg]
    r["sections"] = (so, sg)
    # bytes, file offset by file offset, per region
    by = collections.OrderedDict()
    hdr_end = min(x[3] for x in sg if x[4])
    regions = [("headers", 0, hdr_end)] + [(n, ro, ro + rs) for n, _, _, ro, rs in sg] + \
              [("debug data", max(ro + rs for _, _, _, ro, rs in sg), max(len(po.raw), len(pg.raw)))]
    for n, a, b in regions:
        xa, xb = po.raw[a:b], pg.raw[a:b]
        diff = [a + i for i in image._diff_at(xa, xb)]
        by[n] = (len([i for i in diff if i not in stamped_off]), b - a)
    r["bytes"] = by
    r["identical"] = po.raw == pg.raw
    r["size"], r["size_original"] = len(po.raw), len(pg.raw)
    r["sha256"], r["sha256_original"] = hashlib.sha256(po.raw).hexdigest(), hashlib.sha256(pg.raw).hexdigest()
    # imports
    io, ig = _imports(po), _imports(pg)
    r["imports"] = []
    for k in range(max(len(io), len(ig))):
        a = io[k] if k < len(io) else ("-", [])
        b = ig[k] if k < len(ig) else ("-", [])
        same_set = sorted(a[1]) == sorted(b[1])
        r["imports"].append((a[0], b[0], len(a[1]), len(b[1]), a[1] == b[1], same_set,
                             sum(1 for x, y in zip(a[1], b[1]) if x == y)))
    # the layout, from our map against state/
    orig, rows, alts = originals(cfg)
    mp = map_path(cfg, os.path.dirname(exe))
    ours = read_map(mp) if os.path.exists(mp) else {}
    r["map"] = os.path.exists(mp)
    # state/ names a COMDAT section by its symbol at the SECTION's address (the resolver's unit); a virtual
    # table's symbol is 4 bytes in, after its complete object locator's pointer: ours is taken back by that
    inside = _inside_offsets(os.path.dirname(exe))
    ours = {k: (va - inside.get(k, 0), m) for k, (va, m) in ours.items()}
    lay = collections.defaultdict(list)            # section -> [(orig va, distance, symbol)]
    for sym, va in orig.items():
        if sym in ours:
            if ours[sym][0] in alts.get(sym, ()):
                va = ours[sym][0]
            lay[_sec_of(sg, va) or "?"].append((va, ours[sym][0] - va, sym))
    r["layout"] = {n: (sum(1 for _, d, _ in v if d == 0), len(v), runs(v)) for n, v in lay.items()}
    # rooms: a function whose next neighbour (in the original's order, same object) moved by another distance
    fun = sorted((va, size, mod, sym) for va, size, mod, sym, st in rows if sym in ours and mod != "-")
    rooms = []
    for (va, size, mod, sym), (vb, _, modb, symb) in zip(fun, fun[1:]):
        if ours[sym][1] != ours[symb][1]:
            continue
        ro, rg = ours[symb][0] - ours[sym][0], vb - va
        if ro != rg and _sec_of(sg, va) == ".text":
            rooms.append((va, sym, mod, size, ro, rg))
    r["rooms"] = rooms
    # the incremental-link thunk table: each entry's function by name
    io_, ig_ = pe.Image(exe), pe.Image(cfg.exe)
    by_ours, by_orig = collections.defaultdict(set), collections.defaultdict(set)
    for sym, (va, _) in ours.items():
        by_ours[va].add(sym)
    for sym, va in orig.items():
        by_orig[va].add(sym)
    # by name (a vector deleting destructor and its scalar one share an address) or by the address itself (one
    # of two copies of an inline, which state/ names at the other)
    to = [by_ours.get(t, set()) | {t} for _, t in sorted(io_.ilt.items())]
    tg = [by_orig.get(t, set()) | {t} for _, t in sorted(ig_.ilt.items())]
    r["thunks"] = (len(to), len(tg), sum(1 for x, y in zip(to, tg) if x & y),
                   min(io_.ilt) if io_.ilt else 0, min(ig_.ilt) if ig_.ilt else 0)
    return r


def cmd_image(cfg, a):
    exe = os.path.abspath(a.exe) if a.exe else exe_path(cfg)
    if not os.path.exists(exe):
        print("ssm image: no %s; run `ssm link` first or name a PE" % exe)
        return 2
    r = compare(cfg, exe, a.full)
    print("%s against %s" % (exe, cfg.exe))
    st = [x for x in r["fields"] if x[3]]
    other = [x for x in r["fields"] if not x[3]]
    print("headers: %d fields differ besides the stamped ones (%d stamped fields differ: %s); DOS stub and Rich "
          "header %s" % (len(other), len(st), "a --no-stamp link" if st else "none", "equal" if r["stub_rich"] else "differ"))
    for n, v, w, _ in other if a.full else other[:24]:
        print("  %-36s ours %-12s original %s" % (n, image._h(v), image._h(w)))
    if not a.full and len(other) > 24:
        print("  ... %d more (--full)" % (len(other) - 24))
    so, sg = r["sections"]
    print("sections: %s; %s" % (" ".join(n for n, *_ in so), "names and order equal" if [x[0] for x in so] == [x[0] for x in sg]
                                else "original " + " ".join(n for n, *_ in sg)))
    for (n, va, vs, ro, rs), (m, vb, vt, rq, rt) in zip(so, sg):
        if (va, vs, ro, rs) != (vb, vt, rq, rt):
            print("  %-7s va 0x%08x size 0x%x raw 0x%x+0x%x; original va 0x%08x size 0x%x raw 0x%x+0x%x (%+d)" % (
                n, va, vs, ro, rs, vb, vt, rq, rt, vs - vt))
    for dll_o, dll_g, no, ng, same, same_set, at in r["imports"]:
        print("imports %-12s %3d names (original %d): %s" % (dll_o, no, ng, "order equal" if same else
              "the same names, %d at the original's place" % at if same_set else "names differ"))
    to, tg, at, fo_, fg_ = r["thunks"]
    print("incremental-link thunks: %d (original %d), %d at the original's place, first at 0x%08x (original 0x%08x)"
          % (to, tg, at, fo_, fg_))
    if not r["map"]:
        print("layout: no map beside the PE")
    for n in sorted(r["layout"], key=lambda n: next((x[1] for x in sg if x[0] == n), 0)):
        same, tot, rs = r["layout"][n]
        print("layout %-7s %d of %d symbols at the original's address; %d runs of one distance%s" % (
            n, same, tot, len(rs), ":" if rs else ""))
        for va, d, sym in rs if a.full else rs[:12]:
            print("  from 0x%08x %+6d  %s" % (va, d, sym[:90]))
        if not a.full and len(rs) > 12:
            print("  ... %d more (--full)" % (len(rs) - 12))
    print("rooms: %d functions whose room (to the next function of their object) differs from the original's%s"
          % (len(r["rooms"]), ":" if r["rooms"] else ""))
    for va, sym, mod, size, ro, rg in r["rooms"] if a.full else r["rooms"][:16]:
        band = sizes_for_room(rg)
        print("  0x%08x %-50s %-34s size %5d room ours %5d original %5d%s" % (
            va, sym[:50], mod, size, ro, rg, " (a full link gives it to a size of %d..%d)" % band if band else ""))
    d = r["bytes"]
    if r["identical"]:
        print("file: identical (%d bytes, sha256 %s)" % (r["size"], r["sha256"]))
    else:
        print("file: ours %d bytes, original %d; differing bytes outside the stamped fields: %s; sha256 ours %s, "
              "original %s" % (r["size"], r["size_original"], ", ".join("%s %d" % (n, x) for n, (x, _) in d.items() if x)
                               or "none", r["sha256"], r["sha256_original"]))
    return 0
