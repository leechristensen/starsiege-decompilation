"""Compile with Microsoft Visual C++ 6.0 (cl 12.00.8168), for a build whose `"toolchain"` is `"msvc"`.

bcc.py's driver does the rest (the private wine prefixes, the object cache and its records, the worker
pool); this module is what differs for cl:

  * the build's compiler tree (`"compiler": "vc6"`, the config's `vc6` key) is mapped as C:\\VC6 in the
    private prefix, and cl runs with the environment its setup writes (WINEPATH to VC98\\BIN and
    MSDEV98\\BIN, INCLUDE to the C runtime's, MFC's and ATL's headers, LIB);
  * the studio built on a drive of its own: the debug strings name `D:\\darkstar\\Tools\\Matilda\\Code\\x.cpp`
    (MSDEV gave cl a full path, so __FILE__ is that) and the libraries' files as `code\\x.cpp` (a make file
    run in the library's directory).  The build's `msvc.drive` maps a drive letter to a directory under
    src/ (`{"letter": "D", "root": "", "as": "darkstar"}`: D:\\darkstar is the view of src/darkstar; `"mount": {"Tools":
    "tools"}` adds entries of D:\\darkstar that are other directories under src, D:\\darkstar\\Tools the tools' own), and
    `msvc.names` gives the name a file was compiled by when it is not `code\\x.cpp` relative to its library
    directory (bcc's rule), spelled as the original's strings spell it, case included;
  * each compile runs in a directory of its own (cl writes vc60.pdb and vc60.idb beside the object; /Fd
    names them), and the object is moved into the cache;
  * a COFF object records no list of the headers it read: the cache record's are found by following the
    `#include` lines of the source through the include path (every branch of every conditional: a superset,
    so an edit to any header the file may read compiles it again);
  * the function list is the object's own symbol table (coff.py): no debug twin;
  * `msvc.pch` (`{"create": "tools/Zed/StdAfx.cpp", "header": "stdafx.h", "dirs": ["tools/Zed"]}`): the
    project's precompiled header, made once per content (`pch_dir`) and used /Yu by each file of `dirs` that
    includes the header.  It changes no code, but under /ZI cl writes __FILE__ in lower case unless the file
    is compiled /Yu (`pch_role`);
  * `msvc.file_flags` (`{"tools/Zed/Matcanvs.cpp": "/nologo .."}`): a file's own flags, in place of the build's
    or its group's, and the precompiled header it uses made with them;
  * `msvc.project` (msproj.py): a Developer Studio project's own files, compiled as its builds compiled
    them: one after another with one automatic precompiled header (/YX), build after build; a file's object
    is the one its last build made;
  * an assembly source (`.asm` in the build's `sources`) is assembled by MASM 6.11d (the config's `masm`,
    the config written by scripts/ssm_config.py; C:\\MASM611 in the prefix, as makes/MSVC.MAK's `MASM ?= C:\\MASM611`) with msvc.asm's flags
    (MSVC.MAK's `/c /D__MASM__ $(ASMFLAGS)` and its debug set), from the library's directory as `code\\x.asm`
    with its group's include path (MSVC.MAK's masmINC is the C++ files' .PATH.h), into the same cache under
    a recipe of its own (`asm_recipe`: the cl objects' recipe does not change with it).
"""
import json
import os
import re
import shutil
import subprocess
import threading
import time

from . import bcc, coff

TREE = "VC6"                       # C:\VC6 in the prefix
MASM = "MASM611"                   # C:\MASM611 in the prefix: the assembler (cfg.masm)


def enabled(cfg):
    # link.prefix_up's stand-in config (work, wine_template, bc and nothing else) is ilink32's: never msvc
    return ((getattr(cfg, "raw", None) or {}).get("toolchain") or "").lower() == "msvc"


def _opts(cfg):
    """The build's `msvc` key; for a Borland build, its `studio` key (the same `drive`: bcc.py)."""
    return cfg.raw.get("msvc") or cfg.raw.get("studio") or {}


def _as(drv):
    """msvc.drive's `as` as path components: `darkstar`, or `fear\\darkstar` for a drive whose tree sat deeper."""
    return [x for x in re.split(r"[\\/]", drv.get("as", "darkstar")) if x]


def env(prefix):
    e = bcc._env(prefix)
    t = "C:\\" + TREE
    e.update(WINEPATH="%s\\VC98\\BIN;%s\\MSDEV98\\BIN" % (t, t),
             INCLUDE="%s\\VC98\\INCLUDE;%s\\VC98\\MFC\\INCLUDE;%s\\VC98\\ATL\\INCLUDE" % (t, t, t),
             LIB="%s\\VC98\\LIB;%s\\VC98\\MFC\\LIB" % (t, t))
    return e


def _relink(link, target):
    if not (os.path.islink(link) and os.readlink(link) == target):
        if os.path.lexists(link):
            os.unlink(link)
        os.symlink(target, link)


def map_tree(cfg, d):
    """C:\\VC6 is the build's tree (and C:\\MASM611 the assembler's, when the config names one); the studio's
    drive letter is msvc.drive's directory."""
    _relink(os.path.join(d, "drive_c", TREE), cfg.bc)
    if getattr(cfg, "masm", None):
        _relink(os.path.join(d, "drive_c", MASM), cfg.masm)
    drv = _opts(cfg).get("drive")
    if drv:
        p = os.path.join(d, "dosdevices", drv["letter"].lower() + ":")
        want = drive_dir(cfg)
        if not (os.path.islink(p) and os.readlink(p) == want):
            if os.path.lexists(p):
                os.unlink(p)
            os.symlink(want, p)


_STAGED = set()
_LOCK = threading.Lock()


def _root(cfg, drv):
    """The directory D:\\darkstar stands for: msvc.drive's `root` under src (the view); `""` or absent is the
    view itself (a build of the darkstar tree, whose libraries sit at the top: Core/, Dgfx/, ..)."""
    return os.path.normpath(os.path.join(cfg.src, *(drv.get("root") or ".").split("/")))


def drive_dir(cfg):
    with _LOCK:
        return _drive_dir(cfg)


def _drive_dir(cfg):
    """The directory the studio's drive letter names (scratch): its one entry, msvc.drive's `as`
    (darkstar), holds a link to each entry of the directory under src/ it stands for, and, when msvc.drive
    lists `inc`, a directory `inc` of links to the headers of those directories, the first of a name
    (whatever its case) winning: the studio's D:\\darkstar\\inc, into which each library's headers were
    copied, so a header's __FILE__ is `d:\\darkstar\\inc\\x.h` as the original's assert strings have it."""
    drv = _opts(cfg)["drive"]
    d = os.path.join(cfg.work, "drive-" + drv["letter"].lower())
    if d in _STAGED:
        return d
    top = os.path.join(d, *_as(drv))
    root = _root(cfg, drv)
    merged = drv.get("inc") or []
    want = {n: os.path.join(root, n) for n in os.listdir(root)}
    if merged:
        want = {n: p for n, p in want.items() if n.lower() != "inc"}
    for n, rel in _mounts(drv).items():
        want = {k: p for k, p in want.items() if k.lower() != n.lower()}
        want[n] = os.path.join(cfg.src, *rel.split("/"))
    os.makedirs(top, exist_ok=True)
    for n in os.listdir(top):
        p = os.path.join(top, n)
        if n not in want and not (merged and n == "inc"):
            (shutil.rmtree if os.path.isdir(p) and not os.path.islink(p) else os.unlink)(p)
    for n, p in want.items():
        q = os.path.join(top, n)
        if not (os.path.islink(q) and os.readlink(q) == p):
            if os.path.lexists(q):
                os.unlink(q)
            os.symlink(p, q)
    if merged:
        inc = os.path.join(top, "inc")
        tmp = inc + ".%d.%d" % (os.getpid(), threading.get_ident())
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        seen = set()
        for rel in merged:
            src = os.path.join(cfg.src, *rel.split("/"))
            for n in sorted(os.listdir(src)) if os.path.isdir(src) else []:
                p = os.path.join(src, n)
                if os.path.isfile(p) and n.lower() not in seen:
                    seen.add(n.lower())
                    os.symlink(p, os.path.join(tmp, n))
        old = inc + ".old.%d.%d" % (os.getpid(), threading.get_ident())
        if os.path.lexists(inc):
            os.rename(inc, old)
        os.rename(tmp, inc)
        shutil.rmtree(old, ignore_errors=True)
    _STAGED.add(d)
    return d


def _mounts(drv):
    """{entry of the drive's directory: its directory under src} (msvc.drive's `mount`: D:\\darkstar\\Tools is
    src's tools/, the tools' own files, which live outside the engine)."""
    return drv.get("mount") or {}


def merged_inc(cfg):
    """The host directory that is the studio's D:\\darkstar\\inc, or None."""
    drv = _opts(cfg).get("drive")
    if not drv or not drv.get("inc"):
        return None
    return os.path.join(drive_dir(cfg), *_as(drv), "inc")


def win(cfg, p):
    """A host path as cl is to see it: under msvc.drive's directory, on that drive (D:\\darkstar\\..);
    elsewhere Z:."""
    drv = _opts(cfg).get("drive")
    if drv:
        p = os.path.abspath(p)
        roots = [(os.path.join(cfg.src, *rel.split("/")), n) for n, rel in _mounts(drv).items()]
        roots.append((_root(cfg, drv), ""))
        for root, n in roots:
            if p == root or p.startswith(root + os.sep):
                rel = os.path.normpath(os.path.join(n, os.path.relpath(p, root)))
                return "%s:\\%s%s" % (drv["letter"].upper(), "\\".join(_as(drv)),
                                      "" if rel == "." else "\\" + rel.replace(os.sep, "\\"))
    return bcc._win(p)


def name_of(cfg, source):
    """The name cl is given for `source` (its __FILE__): msvc.names' spelling, else its group's `srcdir` and
    its name (`code\\ts_light.cpp`: a make file's rule), else `code\\x.cpp` relative to its library directory."""
    rel = os.path.relpath(os.path.abspath(source), cfg.src).replace(os.sep, "/")
    names = _opts(cfg).get("names") or {}
    if rel in names:
        return names[rel]
    g = group(cfg, source)
    if g is not None and g.get("srcdir"):
        return g["srcdir"] + "\\" + os.path.basename(source)     # the make file's SRCdir (`code`), its case
    return os.path.relpath(source, cfg.libdir(source)).replace(os.sep, "\\")


def group(cfg, source):
    """The msvc.groups entry `source` is compiled by, or None (the build's own flags and include).  A group
    is a set of libraries the studio built with its make files (`{"dirs": ["engine/Core", ..], "flags":
    "..", "include": ["inc", "d:\\darkstar\\inc"]}`): their flags, and their include path as the make file
    gave it, relative to the library's directory (cl runs there) or on the studio's drive."""
    rel = os.path.relpath(os.path.abspath(source), cfg.src).replace(os.sep, "/")
    for g in _opts(cfg).get("groups") or []:
        if any(rel.startswith(d.rstrip("/") + "/") for d in g["dirs"]):
            return g
    return None


def file_flags(cfg, source):
    """msvc.file_flags' flags for `source` (its path under src), which replace the build's or its group's, or
    None.  A Developer Studio project could give one file settings of its own: Zed.exe's Matcanvs.cpp and
    MaterialProperties.cpp were compiled without the project's /DDEBUG (their copies of the engine headers'
    inlines have no AssertFatal, where Light.cpp's and THREDDoc.cpp's have), with a precompiled header made
    without it too (`pch_dir`)."""
    rel = os.path.relpath(os.path.abspath(source), cfg.src).replace(os.sep, "/")
    return (_opts(cfg).get("file_flags") or {}).get(rel)


def _host_dir(cfg, cwd, d):
    """A group's include directory, as cl spells it, on the host."""
    drv = _opts(cfg).get("drive")
    if drv and len(d) > 2 and d[1] == ":" and d[0].upper() == drv["letter"].upper():
        parts = [x for x in d[2:].split("\\") if x]
        top = [x.lower() for x in _as(drv)]
        if [x.lower() for x in parts[:len(top)]] == top:
            parts = parts[len(top):]
            if [x.lower() for x in parts] == ["inc"] and merged_inc(cfg):
                return merged_inc(cfg)
            for n, rel in _mounts(drv).items():
                if parts and parts[0].lower() == n.lower():
                    return bcc._real(os.path.join(cfg.src, *rel.split("/"), *parts[1:]))
            return bcc._real(os.path.join(_root(cfg, drv), *parts))
    return bcc._real(os.path.join(cwd, *d.split("\\")))


def include_dirs(cfg, source):
    """[(as cl is given it, host directory)] of `source`'s include path."""
    g = group(cfg, source)
    if g is not None:
        cwd = cfg.libdir(os.path.abspath(source))
        return [(d, _host_dir(cfg, cwd, d)) for d in g.get("include", [])]
    out = [(win(cfg, d), d) for d in cfg.include]
    if merged_inc(cfg):
        drv = _opts(cfg)["drive"]
        out.append(("%s:\\%s\\inc" % (drv["letter"].lower(), "\\".join(_as(drv))), merged_inc(cfg)))
    return out


def _pch_opts(cfg):
    return _opts(cfg).get("pch") or None


def pch_create(cfg):
    """The source msvc.pch creates the precompiled header from (`StdAfx.cpp`, compiled /Yc), or None."""
    p = _pch_opts(cfg)
    return os.path.normpath(os.path.join(cfg.src, *p["create"].split("/"))) if p else None


def pch_role(cfg, source):
    """"create" for msvc.pch's `create` source, "use" for a file of its `dirs` that includes its `header`
    (the studio's project compiled those /Yu: a file that did not include it could not have been), else None.
    The precompiled header changes no code; what it changes is __FILE__: under /ZI cl writes the name it is
    given in lower case (`d:\\darkstar\\tools\\zed\\childfrm.cpp`), unless the file is compiled with /Yu, which
    keeps the name as given (`D:\\darkstar\\Tools\\zed\\ChildFrm.cpp`, Zed.exe's THIS_FILE strings)."""
    p = _pch_opts(cfg)
    if not p:
        return None
    source = os.path.normpath(os.path.abspath(source))
    if source == pch_create(cfg):
        return "create"
    rel = os.path.relpath(source, cfg.src).replace(os.sep, "/")
    if not any(rel.startswith(d.rstrip("/") + "/") for d in p.get("dirs") or []):
        return None
    want = p["header"].lower()
    try:
        with open(source, errors="replace") as f:
            text = f.read()
    except OSError:
        return None
    if any(m.group(1).replace("\\", "/").lower() == want for m in _INC.finditer(text)):
        return "use"
    return None


def _pch_flags(cfg, role, pch_dir):
    p = _pch_opts(cfg)
    return ["/Y%s%s" % ("c" if role == "create" else "u", p["header"]),
            "/Fp" + bcc._win(os.path.join(pch_dir, "pch.pch"))]


def pch_dir(cfg, prefix, source=None):
    """The directory holding the precompiled header `source` uses (made once per content of the create source,
    the headers it reads, the recipe and the flags): pch.pch and the vc60.pdb/vc60.idb it was made with, which a
    /Yu compile must find under its own /Fd (C2859 otherwise: each compile gets copies).  It is made with the
    flags of `source` (msvc.file_flags): a header made with /DDEBUG defines DEBUG in every file that uses it,
    whatever that file's own command line says (/UDEBUG does not take it out), so a file of other defines
    uses a header of its own, as Developer Studio made one for a file of its own settings."""
    import fcntl
    import hashlib
    create = pch_create(cfg)
    own = file_flags(cfg, source) if source else None
    key = hashlib.sha1((bcc.recipe(cfg) + bcc._stamp([create] + includes(cfg, create)) + (own or "")).encode()
                       ).hexdigest()[:16]
    d = os.path.join(cfg.work, "pch", key)
    ok = os.path.join(d, "ok")
    if os.path.exists(ok):
        return d
    os.makedirs(os.path.dirname(d), exist_ok=True)
    with open(d + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if os.path.exists(ok):
            return d
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        cwd, args, _ = command(cfg, create, d, extra=_pch_flags(cfg, "create", d), flags=own)
        r = subprocess.run(["wine", "C:\\%s\\VC98\\BIN\\CL.EXE" % TREE] + args, cwd=cwd, env=env(prefix),
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
        if not os.path.exists(os.path.join(d, "pch.pch")):
            raise RuntimeError("msvc: the precompiled header was not made from %s:\n%s"
                               % (create, (r.stdout + r.stderr)[-2000:]))
        open(ok, "w").close()
    return d


def command(cfg, source, outdir, extra=None, at=None, flags=None, outwin=None):
    """cl's arguments for compiling `source` into outdir -> (directory to run in, arguments, name given);
    `flags` (a string) in place of the build's, its group's or the file's own; `outwin`: the name cl is given
    for outdir (a drive of the prefix mapped there: msproj.py), else its Z: path."""
    source = os.path.abspath(source)
    cwd = cfg.libdir(source)
    name = name_of(cfg, source)
    if at:
        cwd, name = at[0], at[1].replace("/", "\\")
    g = group(cfg, source)
    own = flags if flags is not None else file_flags(cfg, source)
    flags = g["flags"].split() if g is not None else list(cfg.flags)
    if own is not None:
        flags = own.split()
    inc = []
    for d, host in include_dirs(cfg, source):
        if g is not None and at and not (len(d) > 1 and d[1] == ":"):
            d = bcc._win(host)                 # a variant runs elsewhere: the library's directories by full path
        inc.append("/I" + d)
    args = (flags + inc + list(extra or [])
            + ["/c", "/Fo" + (outwin or bcc._win(outdir)) + "\\", "/Fd" + (outwin or bcc._win(outdir)) + "\\", name])
    return cwd, args, name


_INC = re.compile(r'^[ \t]*#[ \t]*include[ \t]*[<"]([^">]+)[">]', re.M)
_ASM_INC = re.compile(r'^[ \t]*include[ \t]+<?([^\s;>]+)', re.M | re.I)       # MASM's `include x.inc`


def is_asm(source):
    return source.lower().endswith(".asm")


def includes(cfg, source):
    """The headers under the repository `source` may read: its #include lines followed through its own
    directory and the include path, every conditional branch taken."""
    dirs = [h for _, h in include_dirs(cfg, source)]
    seen, todo, out = set(), [os.path.abspath(source)], []
    while todo:
        f = todo.pop()
        try:
            with open(f, errors="replace") as h:
                text = h.read()
        except OSError:
            continue
        for m in (_ASM_INC if f.lower().endswith((".asm", ".inc")) else _INC).finditer(text):
            n = m.group(1).replace("\\", "/")
            for d in [os.path.dirname(f)] + dirs:
                p = bcc._real(os.path.join(d, n))
                if os.path.isfile(p):
                    p = os.path.realpath(p)
                    if p not in seen:
                        seen.add(p)
                        if p.startswith(cfg.root + os.sep):
                            out.append(p)
                        todo.append(p)
                    break
    return sorted(out)


def asm_flags(cfg):
    """msvc.asm: ML's options before the include path (makes/MSVC.MAK's `/c /D__MASM__ $(ASMFLAGS)`)."""
    return (_opts(cfg).get("asm") or "/c /D__MASM__ /nologo /Cp /DMSVC /coff").split()


_ML_SHA = {None: None}


def asm_recipe(cfg):
    """The recipe of an assembled object: ML's flags, its tree and ML.EXE's own bytes (6.11 and 6.11d write
    different objects from one source: section alignment, the externals), the include path (the groups' and
    drive's shape), not cl's flags."""
    import hashlib
    ml = bcc._find(os.path.join(cfg.masm, "BIN"), "ML.EXE") if getattr(cfg, "masm", None) else None
    if ml not in _ML_SHA:
        with open(ml, "rb") as f:
            _ML_SHA[ml] = hashlib.sha256(f.read()).hexdigest()
    drv = _opts(cfg).get("drive")
    groups = [[g.get("dirs"), g.get("include"), g.get("srcdir")] for g in _opts(cfg).get("groups") or []]
    return hashlib.sha1(json.dumps(["masm", asm_flags(cfg), getattr(cfg, "masm", None), groups, drv,
                                    _opts(cfg).get("names"), _ML_SHA[ml]]).encode()).hexdigest()


def assemble_one(cfg, source, prefix, out=None):
    """An assembly source through ML.EXE: (object path or None, log, seconds).  Run in the library's directory
    with the name its make file gave (`code\\g_bm.asm`) and the group's include path, as MSVC.MAK ran it."""
    source = os.path.abspath(source)
    obj = out or cfg.obj_for(source)
    outdir = os.path.dirname(obj)
    os.makedirs(outdir, exist_ok=True)
    if not getattr(cfg, "masm", None) or not bcc._find(os.path.join(cfg.masm, "BIN"), "ML.EXE"):
        return None, "msvc: no assembler: set `masm` (MASM 6.11d's directory, BIN/ML.EXE) in the config (scripts/ssm_config.py --masm)", 0.0
    stem = os.path.splitext(os.path.basename(source))[0]
    run = os.path.join(outdir, ".run-%s-%d-%d" % (stem, os.getpid(), threading.get_ident()))
    shutil.rmtree(run, ignore_errors=True)
    os.makedirs(run)
    cwd, name = cfg.libdir(source), name_of(cfg, source)
    args = asm_flags(cfg) + ["/I" + d for d, _ in include_dirs(cfg, source)] + [
        "/Fo" + bcc._win(os.path.join(run, stem + ".obj")), name]
    started = time.time_ns()
    t = time.time()
    try:
        r = subprocess.run(["wine", "C:\\%s\\BIN\\ML.EXE" % MASM] + args, cwd=cwd, env=env(prefix),
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
        dt = time.time() - t
        text = r.stdout + r.stderr
        log = "\n".join(l for l in text.splitlines() if "error" in l.lower())
        produced = bcc._find(run, stem + ".obj")
        if produced is None or not os.path.getsize(produced) or r.returncode:
            return None, log or text[-2000:], dt
        os.replace(produced, obj)
    finally:
        shutil.rmtree(run, ignore_errors=True)
    o = coff.load(obj)[0]
    with open(obj + ".procs", "w") as f:
        json.dump({"exact": True, "procs": [[s.name, off, size, n] for (s, off, size, n) in o.procs
                                             if not s.virtual]}, f)
    if out is None:
        deps = includes(cfg, source)
        if any(bcc._mtime(f) >= started for f in [source] + deps):
            return obj, log, dt
        m = {"recipe": asm_recipe(cfg), "deps": deps, "stamp": bcc._stamp([source] + deps), "source": source}
        with open(obj + ".json", "w") as f:
            json.dump(m, f)
    return obj, log, dt


def compile_one(cfg, source, prefix, extra=None, out=None, at=None):
    """bcc.compile_one for cl: (object path or None, log, seconds)."""
    source = os.path.abspath(source)
    if is_asm(source):
        return assemble_one(cfg, source, prefix, out)
    from . import msproj
    in_project = msproj.member(cfg, source)
    if in_project and out is None and at is None and not extra:
        return msproj.compile_member(cfg, source, prefix)      # the object the project's builds made (msproj.py)
    obj = out or cfg.obj_for(source)
    outdir = os.path.dirname(obj)
    os.makedirs(outdir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(source))[0]
    run = os.path.join(outdir, ".run-%s-%d-%d" % (stem, os.getpid(), threading.get_ident()))
    shutil.rmtree(run, ignore_errors=True)
    os.makedirs(run)
    if at:
        # a variant's copy: __FILE__ is to be the file's own name, whatever the copy is called
        name = name_of(cfg, source)
        if in_project:
            name = msproj.file_name(cfg, source, prefix, name)
        copy = os.path.join(at[0], at[1])
        with open(copy, errors="replace") as f:
            text = f.read()
        lines = text.splitlines(True)
        at_line = 0
        if pch_role(cfg, source) == "use":
            # /Yu skips everything up to and including the precompiled header's #include: a #line before it is
            # lost (__FILE__ the copy's path, every __LINE__ one higher), so it goes right after that line
            want = _pch_opts(cfg)["header"].lower()
            for k, l in enumerate(lines):
                m = _INC.match(l)
                if m and m.group(1).replace("\\", "/").lower() == want:
                    at_line = k + 1
                    break
        mark = '#line %d "%s"\n' % (at_line + 1, name.replace("\\", "\\\\"))
        if at_line >= len(lines) or lines[at_line] != mark:
            with open(copy, "w") as f:
                f.write("".join(lines[:at_line]) + mark + "".join(lines[at_line:]))
    started = time.time_ns()
    role = pch_role(cfg, source)
    outwin = None
    if in_project:                                  # a variant, alone: with the header the file's last build used
        more, outwin = msproj.variant(cfg, source, prefix, run)
        extra = list(extra or []) + more
    if role == "create":
        extra = list(extra or []) + _pch_flags(cfg, role, run)
    elif role == "use":
        pd = pch_dir(cfg, prefix, source)
        for n in ("vc60.pdb", "vc60.idb"):
            if os.path.exists(os.path.join(pd, n)):
                shutil.copyfile(os.path.join(pd, n), os.path.join(run, n))
        extra = list(extra or []) + _pch_flags(cfg, role, pd)
    cwd, args, name = command(cfg, source, run, extra, at, outwin=outwin)
    t = time.time()
    try:
        r = subprocess.run(["wine", "C:\\%s\\VC98\\BIN\\CL.EXE" % TREE] + args, cwd=cwd, env=env(prefix),
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
        dt = time.time() - t
        text = r.stdout + r.stderr
        log = "\n".join(l for l in text.splitlines() if " error " in l or "fatal error" in l)
        produced = bcc._find(run, stem + ".obj") or bcc._find(run, os.path.splitext(os.path.basename(name))[0] + ".obj")
        if produced is None or not os.path.getsize(produced):
            return None, log or text[-2000:], dt
        os.replace(produced, obj)
    finally:
        if outwin:
            msproj.variant_done(cfg, prefix)
        shutil.rmtree(run, ignore_errors=True)
    o = coff.load(obj)[0]
    with open(obj + ".procs", "w") as f:
        json.dump({"exact": True, "procs": [[s.name, off, size, n] for (s, off, size, n) in o.procs
                                             if not s.virtual]}, f)
    if out is None:
        deps = includes(cfg, source)
        if role == "use":
            deps = sorted(set(deps) | {os.path.realpath(pch_create(cfg))})     # the header was made from it
        if any(bcc._mtime(f) >= started for f in [source] + deps):
            return obj, log, dt
        m = {"recipe": bcc.recipe(cfg), "deps": deps, "stamp": bcc._stamp([source] + deps), "source": source}
        with open(obj + ".json", "w") as f:
            json.dump(m, f)
    return obj, log, dt
