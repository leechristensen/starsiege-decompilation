"""A Developer Studio project's own files, compiled as its builds compiled them: `msvc.project`.

A make file compiles each file alone and the object says nothing of the others.  A Developer Studio 6.0 project
with an automatic precompiled header does not: every file is compiled `/YX"stdafx.h"` with ONE precompiled
header beside the objects (`/Fp"Obj\\matilda2.pch"`), in the project's order, and each file either USES the
header that is there or, when what it includes up to `stdafx.h` is not what the header was made from, makes
it again in its place.  So what a file's object is depends on which files were compiled before it in the same
build, and on which build compiled it last:

  * under /ZI cl writes __FILE__ in lower case, unless the file is compiled with a precompiled header it did
    not make itself, which keeps the name as given.  matilda2.exe's THIS_FILE strings are in lower case for
    seven files and as given for six, and the seven are the files that MAKE the header when the project is
    built in order (the first, and each whose includes before `stdafx.h` differ from the last maker's:
    `<assert.h>`, `<math.h>`), but for one: matilda2Dlg.cpp, which in a build of the whole project uses
    matilda2.cpp's header.  It makes one only when it is compiled after gfxPreviewWind.cpp (`<assert.h>`
    first) with no matilda2.cpp between them: the last build compiled gfxPreviewWind.cpp, matilda2Dlg.cpp
    and Mledit.cpp alone, the three files whose functions the link history says were edited (mslink.py);
  * the link is incremental: a function keeps the room the last full link gave it, so the image holds the
    sizes of the functions as they were then (mslink.py, "The link history").

`msvc.project` in ssm.json says what the builds were:

    "project": {"dir": "tools/Matilda",               the project's directory under src
                "sources": "link",                    its files in its order: the link's objects
                "pch": {"auto": "stdafx.h", "name": "matilda2.pch"},
                "sessions": [{"texts": "tools/Matilda/earlier"},
                             {"sources": ["tools/Matilda/code/gfxPreviewWind.cpp", ..]}]}

Each session is one build: its `sources` (default: every file of the project), compiled one after another in
one directory, each `/YX<auto> /Fp<dir>\\<name>`; `texts` names a directory under src whose files stand in
place of the project's files of the same name for that build (an earlier text; the directory's README says
what is evidence for it and what is not), found by cl under the file's own name on the studio's drive.  A
file's object is the one its last session made; the link gets every session's objects (`sessions_objects`).
The whole is built once per content of every file and header it reads (`build`, under a lock, in the build's
scratch) and handed out file by file (`compile_member`), so the scan judges the objects the link links.

One cl run per file gives the objects one run over all files gives (measured: every section and symbol the
same), and lets the tool see which files made the header (`roles`): a variant of a file (`ssm try`) is compiled
alone, with a copy of the header it used when it used one.  cl takes an automatic header only under the path
it was made at (a copy named through another directory is made again, and the file's __FILE__ comes out in
lower case), so the directory of the objects is a drive of its own in the compile's prefix (`P:`, or the
project's `objdrive`), which a variant's run directory takes the place of.
"""
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import time

from . import bcc, coff

VERSION = 2


def opts(cfg):
    from . import msvc
    return (msvc._opts(cfg).get("project") or None) if msvc.enabled(cfg) else None


def _abs(cfg, rel):
    return os.path.normpath(os.path.join(cfg.src, *rel.split("/")))


def sources(cfg):
    """The project's files in its order (absolute, in the view)."""
    p = opts(cfg)
    if not p:
        return []
    names = p.get("sources") or "link"
    if names == "link":
        names = [x for x in (cfg.raw.get("link") or {}).get("objects", []) if not x.lower().endswith(".rc")]
    return [_abs(cfg, n) for n in names]


def member(cfg, source):
    return bool(opts(cfg)) and os.path.normpath(os.path.abspath(source)) in sources(cfg)


def _texts(cfg, rel):
    """{project source: the file standing in for it} for a session's `texts` directory: a file of the same
    name (whatever its case) under the same path below the project's directory."""
    if not rel:
        return {}
    root = _abs(cfg, rel)
    have = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            have[os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/").lower()] = os.path.join(d, f)
    proj = _abs(cfg, opts(cfg)["dir"])
    out = {}
    for s in sources(cfg):
        k = os.path.relpath(s, proj).replace(os.sep, "/").lower()
        if k in have:
            out[s] = have[k]
    return out


def sessions(cfg):
    """[{"sources": [..], "texts": {source: stand-in file}}], oldest first."""
    out = []
    for s in opts(cfg).get("sessions") or [{}]:
        srcs = [_abs(cfg, n) for n in s["sources"]] if s.get("sources") else sources(cfg)
        out.append({"sources": srcs, "texts": _texts(cfg, s.get("texts"))})
    return out


def deps(cfg):
    """Every file the project's objects are made from: its sources, the headers they may read, the stand-in
    texts (and theirs)."""
    from . import msvc
    out = set()
    for s in sources(cfg):
        out.add(os.path.realpath(s))
        out.update(msvc.includes(cfg, s))
    for ses in sessions(cfg):
        for s, t in ses["texts"].items():
            out.add(os.path.realpath(t))
    return sorted(out)


def _key(cfg):
    p = opts(cfg)
    return hashlib.sha1((bcc.recipe(cfg) + bcc._stamp(deps(cfg)) + json.dumps(p, sort_keys=True) + str(VERSION)
                         ).encode()).hexdigest()[:16]


def _find(parent, name):
    for n in os.listdir(parent):
        if n.lower() == name.lower():
            return os.path.join(parent, n)
    return None


def _overlay_drive(cfg, d, texts):
    """A copy of the studio's drive (msvc.drive_dir: links) in which each file of `texts` is the stand-in:
    the directories down to it become directories of links, the file a link to the other text."""
    from . import msvc
    drv = msvc._opts(cfg)["drive"]
    src_top = os.path.join(msvc.drive_dir(cfg), *msvc._as(drv))
    top = os.path.join(d, *msvc._as(drv))
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(top)
    for n in os.listdir(src_top):
        os.symlink(os.path.realpath(os.path.join(src_top, n)), os.path.join(top, n))
    for s, t in texts.items():
        parts = msvc.name_of(cfg, s).split("\\")
        if len(parts[0]) != 2 or parts[0][1] != ":":
            raise RuntimeError("msproj: %s is not named on the studio's drive (msvc.names): %s" % (s, "\\".join(parts)))
        p = d
        for q in parts[1:-1]:
            nxt = _find(p, q)
            if nxt is None:
                raise RuntimeError("msproj: no %s under %s" % (q, p))
            if os.path.islink(nxt):
                target = os.path.realpath(nxt)
                os.unlink(nxt)
                os.makedirs(nxt)
                for n in os.listdir(target):
                    os.symlink(os.path.join(target, n), os.path.join(nxt, n))
            p = nxt
        f = _find(p, parts[-1])
        if f is None:
            raise RuntimeError("msproj: no %s under %s" % (parts[-1], p))
        os.unlink(f)
        os.symlink(os.path.realpath(t), f)
    return d


def _map_drive(cfg, prefix, target):
    from . import msvc
    _map(prefix, msvc._opts(cfg)["drive"]["letter"], target)


def _map(prefix, letter, target):
    """The prefix's drive `letter` -> `target` (None: no such drive)."""
    p = os.path.join(prefix, "dosdevices", letter.lower() + ":")
    if os.path.lexists(p):
        os.unlink(p)
    if target is not None:
        os.symlink(target, p)


def objdrive(cfg):
    return (opts(cfg).get("objdrive") or "P").upper()[:1]


def _sha(p):
    if not os.path.exists(p):
        return None
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def _yx(cfg):
    pch = opts(cfg).get("pch") or {}
    if not pch.get("auto"):
        return []
    return ["/YX" + pch["auto"], "/Fp%s:\\%s" % (objdrive(cfg), pch.get("name") or "vc60.pch")]


def _pch_path(cfg, objdir):
    pch = opts(cfg).get("pch") or {}
    return os.path.join(objdir, pch.get("name") or "vc60.pch")


def stem(source):
    return os.path.splitext(os.path.basename(source))[0]


def build(cfg, prefix):
    """The project built session by session -> its directory (made once per content, under a lock):
    s<k>/<stem>.obj the objects session k made, snap-<n>/ the precompiled header as each maker left it (with
    the vc60.pdb and vc60.idb a user of it must find), record.json: {"sessions": [{stem: {"obj", "role",
    "snap", "log"}}], "seconds"}."""
    from . import msvc
    d = os.path.join(cfg.work, "project", _key(cfg))
    rec = os.path.join(d, "record.json")
    if os.path.exists(rec):
        return d
    os.makedirs(os.path.dirname(d), exist_ok=True)
    with open(d + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if os.path.exists(rec):
            return d
        shutil.rmtree(d, ignore_errors=True)
        objdir = os.path.join(d, "Obj")
        os.makedirs(objdir)
        t0 = time.time()
        record, nsnap, snap = [], 0, None
        try:
            _map(prefix, objdrive(cfg), objdir)
            for k, ses in enumerate(sessions(cfg)):
                if ses["texts"]:
                    _map_drive(cfg, prefix, _overlay_drive(cfg, os.path.join(d, "drive-%d" % k), ses["texts"]))
                else:
                    _map_drive(cfg, prefix, msvc.drive_dir(cfg))
                sd = os.path.join(d, "s%d" % k)
                os.makedirs(sd)
                made = {}
                if k:
                    # a later build starts in a later second than the last compile of the one before, so its
                    # objects' COFF time stamps differ from those they replace: LINK.EXE relinks an object only
                    # when its stamp changed (mslink.py, reference/MSLINK.md)
                    time.sleep(max(0.0, int(time.time()) + 1.05 - time.time()))
                for s in ses["sources"]:
                    before = _sha(_pch_path(cfg, objdir))
                    cwd, args, name = msvc.command(cfg, s, objdir, _yx(cfg), outwin=objdrive(cfg) + ":")
                    r = subprocess.run(["wine", "C:\\%s\\VC98\\BIN\\CL.EXE" % msvc.TREE] + args, cwd=cwd,
                                       env=msvc.env(prefix), stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                       errors="replace")
                    text = r.stdout + r.stderr
                    log = "\n".join(l for l in text.splitlines() if " error " in l or "fatal error" in l)
                    produced = bcc._find(objdir, stem(s) + ".obj")
                    if produced is None or not os.path.getsize(produced):
                        made[stem(s)] = {"obj": None, "role": None, "snap": None, "log": log or text[-2000:]}
                        continue
                    obj = os.path.join(sd, stem(s) + ".obj")
                    os.replace(produced, obj)
                    after = _sha(_pch_path(cfg, objdir))
                    role = None if after is None else "use" if after == before else "make"
                    if role == "make":
                        snap = "snap-%d" % nsnap
                        nsnap += 1
                        os.makedirs(os.path.join(d, snap))
                        for n in (os.path.basename(_pch_path(cfg, objdir)), "vc60.pdb", "vc60.idb"):
                            if os.path.exists(os.path.join(objdir, n)):
                                shutil.copyfile(os.path.join(objdir, n), os.path.join(d, snap, n))
                    made[stem(s)] = {"obj": os.path.relpath(obj, d), "role": role, "snap": snap if role else None,
                                     "log": log}
                record.append(made)
        finally:
            _map_drive(cfg, prefix, msvc.drive_dir(cfg))
            _map(prefix, objdrive(cfg), None)
        with open(rec + ".tmp", "w") as f:
            json.dump({"sessions": record, "seconds": time.time() - t0}, f, indent=1)
        os.replace(rec + ".tmp", rec)
    return d


def record(cfg, prefix):
    d = build(cfg, prefix)
    with open(os.path.join(d, "record.json")) as f:
        return d, json.load(f)


def last(rec, source):
    """(session index, its entry) of the last session that compiled `source`, or (None, None)."""
    for k in range(len(rec["sessions"]) - 1, -1, -1):
        e = rec["sessions"][k].get(stem(source))
        if e is not None:
            return k, e
    return None, None


def sessions_objects(cfg, prefix):
    """[{source: object path or None}] per session, for the link."""
    d, rec = record(cfg, prefix)
    by = {stem(s): s for s in sources(cfg)}
    return [{by[n]: (os.path.join(d, e["obj"]) if e["obj"] else None) for n, e in ses.items() if n in by}
            for ses in rec["sessions"]]


def roles(cfg, prefix):
    """{source: "make" | "use" | None}: what each file's last compile did with the precompiled header."""
    d, rec = record(cfg, prefix)
    return {s: (last(rec, s)[1] or {}).get("role") for s in sources(cfg)}


def compile_member(cfg, source, prefix):
    """msvc.compile_one for a file of the project: the object its last session made, copied into the cache with
    a record of everything the project reads."""
    source = os.path.abspath(source)
    started = time.time_ns()
    d, rec = record(cfg, prefix)
    k, e = last(rec, source)
    if e is None or not e["obj"]:
        return None, (e or {}).get("log") or "no session of msvc.project compiles %s" % os.path.basename(source), 0.0
    obj = cfg.obj_for(source)
    os.makedirs(os.path.dirname(obj), exist_ok=True)
    shutil.copy2(os.path.join(d, e["obj"]), obj + ".tmp")
    os.replace(obj + ".tmp", obj)
    o = coff.load(obj)[0]
    with open(obj + ".procs", "w") as f:
        json.dump({"exact": True, "procs": [[s.name, off, size, n] for (s, off, size, n) in o.procs
                                             if not s.virtual]}, f)
    dp = [p for p in deps(cfg) if p != os.path.realpath(source)]
    if not any(bcc._mtime(f) >= started for f in [source] + dp):
        with open(obj + ".json", "w") as f:
            json.dump({"recipe": bcc.recipe(cfg), "deps": dp, "stamp": bcc._stamp([source] + dp), "source": source,
                       "project": {"session": k, "role": e["role"]}}, f)
    return obj, e.get("log") or "", rec.get("seconds", 0.0) / max(1, len(sources(cfg)))


def variant(cfg, source, prefix, run):
    """A variant of a project file compiled alone into `run` -> (cl's extra flags, the directory's name for cl
    or None): the precompiled header the file's last compile used, copied there, and `run` mapped as the
    objects' drive (the caller ends it: `variant_done`).  A file that made the header, or had none, is compiled
    without: its __FILE__ is in lower case either way."""
    d, rec = record(cfg, prefix)
    _, e = last(rec, source)
    if not e or e.get("role") != "use" or not e.get("snap"):
        return [], None
    for n in os.listdir(os.path.join(d, e["snap"])):
        shutil.copyfile(os.path.join(d, e["snap"], n), os.path.join(run, n))
    _map(prefix, objdrive(cfg), run)
    return _yx(cfg), objdrive(cfg) + ":"


def file_name(cfg, source, prefix, name):
    """__FILE__ as the file's last compile had it, for a variant's `#line`: under /ZI in lower case, unless
    the file used a precompiled header it did not make."""
    d, rec = record(cfg, prefix)
    _, e = last(rec, source)
    zi = any(f.upper() == "/ZI" for f in cfg.flags)
    return name.lower() if zi and (not e or e.get("role") != "use") else name


def variant_done(cfg, prefix):
    _map(prefix, objdrive(cfg), None)
