"""Compile with the original Borland C++ 5.02 compiler, fast.

Each worker owns a private wine prefix in RAM with a persistent wineserver, so starting bcc32 costs
tens of milliseconds and parallel compiles never share a prefix (bcc32 fails silently when they do).
The server exits on its own IDLE_EXIT seconds after its last compile (`ssm stop` ends it at once).
Objects are cached by the content of the source and of every header the last compile read.
"""
import hashlib
import json
import os
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from queue import Queue

from . import omf

_SHARED = ("system32", "syswow64", "winsxs")
IDLE_EXIT = 600              # seconds a worker's wineserver stays up after its last compile
# Every file is compiled twice.  The plain compile (production flags, plus -y line records, which
# leave the code alone) is the one that is judged.  The debug twin (-v -vi) carries the compiler's own
# record of every function's start, length and name -- but on a few files debug flags change the
# generated code, so its boundaries are used only when its code is byte-identical to the plain one.
PLAIN = ["-y"]
DEBUG = ["-v", "-vi"]


def _env(prefix):
    return dict(os.environ, WINEPREFIX=prefix, WINEDEBUG="-all")


def prefix_up(cfg, k):
    """Create (once) and start worker k's prefix; returns its path."""
    d = os.path.join(cfg.work, "wine-%d" % k)
    if not os.path.exists(os.path.join(d, ".ssm")):
        import fcntl
        os.makedirs(cfg.work, exist_ok=True)
        with open(d + ".lock", "w") as lk:            # two runs setting up one prefix at once: one builds it
            fcntl.flock(lk, fcntl.LOCK_EX)
            if not os.path.exists(os.path.join(d, ".ssm")):
                _build_prefix(cfg, d)
    _map_tree(cfg, d)
    env = _env(d)
    # -p<n>: the server outlives its last client by n seconds.  A bare -p keeps it forever, and the
    # servers of removed worktrees, which nothing stops, piled up for days.
    subprocess.run(["wineserver", "-p%d" % IDLE_EXIT], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)
    subprocess.run(["wine", "cmd", "/c", "exit"], env=env, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return d


def _build_prefix(cfg, d):
    src = cfg.wine_template
    os.makedirs(os.path.join(d, "drive_c", "windows"), exist_ok=True)
    os.makedirs(os.path.join(d, "dosdevices"), exist_ok=True)
    for f in ("system.reg", "user.reg", "userdef.reg", ".update-timestamp"):
        if os.path.exists(os.path.join(src, f)):
            shutil.copy(os.path.join(src, f), os.path.join(d, f))
    for link, target in (("c:", os.path.join(d, "drive_c")), ("z:", "/")):
        p = os.path.join(d, "dosdevices", link)
        if not os.path.islink(p):
            os.symlink(target, p)
    for e in ("ProgramData", "Program Files", "Program Files (x86)", "users"):
        s, t = os.path.join(src, "drive_c", e), os.path.join(d, "drive_c", e)
        if os.path.isdir(s) and not os.path.exists(t):
            shutil.copytree(s, t, symlinks=True)
    win = os.path.join(src, "drive_c", "windows")
    for e in os.listdir(win):
        s, t = os.path.join(win, e), os.path.join(d, "drive_c", "windows", e)
        if os.path.lexists(t):
            continue
        if e in _SHARED:
            os.symlink(s, t)                       # large and read-only at run time
        elif os.path.isdir(s):
            shutil.copytree(s, t, symlinks=True)
        else:
            shutil.copy(s, t)
    _map_tree(cfg, d)
    open(os.path.join(d, ".ssm"), "w").close()


def _map_tree(cfg, d):
    """C:\\BC5 in prefix d is the build's compiler tree (cfg.bc): a prefix made for another tree is pointed
    at this one, so two toolchains never share one by mistake.  A Microsoft build's tree is C:\\VC6 (msvc.py)."""
    from . import msvc
    if msvc.enabled(cfg):
        return msvc.map_tree(cfg, d)
    link = os.path.join(d, "drive_c", "BC5")
    if not (os.path.islink(link) and os.readlink(link) == cfg.bc):
        if os.path.lexists(link):
            os.unlink(link)
        os.symlink(cfg.bc, link)
    drv = studio(cfg).get("drive")
    if drv:                                 # the studio's drive (`studio.drive`): its merged include directory
        p = os.path.join(d, "dosdevices", drv["letter"].lower() + ":")
        want = msvc.drive_dir(cfg)
        if not (os.path.islink(p) and os.readlink(p) == want):
            if os.path.lexists(p):
                os.unlink(p)
            os.symlink(want, p)
    t = studio(cfg).get("borland")
    if t:                                   # the studio's compiler directory (`studio.borland`): the same tree
        if not t.upper().startswith("C:\\"):
            raise SystemExit("ssm: studio.borland must be a directory of drive C: (%s)" % t)
        p = os.path.join(d, "drive_c", *[x for x in t[3:].split("\\") if x])
        if not (os.path.islink(p) and os.readlink(p) == cfg.bc):
            if os.path.lexists(p):
                os.unlink(p)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            os.symlink(cfg.bc, p)


def studio(cfg):
    """A Borland build's `studio` key, or {}: the studio's own build environment where the original's strings
    show it.  A debug build compiles every assert in, and each names its file by __FILE__: an engine header as
    the make file's include path found it, `inc\\tVector.h` from the library's own `inc` (BUILTINS.MAK's
    `INCdir = inc;$(PhoenixInc)`) or `D:\\Phoenix\\Inc\\tvector.h` from the directory every library copied its
    headers to.  `{"drive": {"letter": "D", "as": "Phoenix", "inc": [dirs under src]}, "include": ["inc",
    "D:\\Phoenix\\Inc"]}`: `drive` as msvc.drive (a scratch directory of links, its `inc` the listed directories'
    headers merged, the first of a name winning), mapped as that drive letter in the private prefixes;
    `include`, the -I path as given, a relative directory taken in the directory bcc32 runs in.
    `borland`: the directory the studio's compiler was installed in (BORLAND.MAK's `BORLAND`), mapped in the
    private prefixes to the build's compiler tree beside C:\\BC5; bcc32 is given its INCLUDE and LIB under that
    name (`tree_options`).  No string of the original's shows it, but its length is in the code: the path of
    each header bcc32 opens goes to its small heap, and Borland C++ 5.3 lays out a local array or struct of 1
    to 3 bytes by a byte of a recycled heap block it never sets (reference/BCC32-53-FRAMES.md)."""
    if (getattr(cfg, "raw", None) or {}).get("toolchain", "").lower() == "msvc":
        return {}
    return (getattr(cfg, "raw", None) or {}).get("studio") or {}


def _studio_host(cfg, cwd, d):
    """A directory or file as bcc32 was given or recorded it (relative to cwd, on the studio's drive, or Z:)
    -> host path, or None."""
    from . import msvc
    drv = studio(cfg).get("drive")
    if len(d) > 1 and d[1] == ":":
        if drv and d[0].upper() == drv["letter"].upper():
            parts = [x for x in d[2:].split("\\") if x]
            return _real(os.path.join(msvc.drive_dir(cfg), *parts))
        return _host(d)
    return _real(os.path.join(cwd, *d.split("\\")))


def prefixes_down(cfg):
    if not os.path.isdir(cfg.work):
        return
    for n in os.listdir(cfg.work):
        if n.startswith("wine-"):
            subprocess.run(["wineserver", "-k"], env=_env(os.path.join(cfg.work, n)),
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _win(p):
    return "Z:" + os.path.abspath(p).replace("/", "\\")


def _host(dep):
    """A dependency path as recorded in the object -> host path."""
    d = dep.replace("\\", "/")
    if len(d) > 2 and d[1] == ":":
        d = d[2:] if d[0] in "zZ" else None
    return d


_hashes = {}
_dirs = {}


def _real(p):
    """A path as the file system spells it.  bcc32 records an include as the source wrote it
    (`simterrain.h` for simTerrain.h) and wine finds it whatever its case; on the host that spelling
    names no file, so a header would never be seen to change."""
    if os.path.exists(p):
        return p
    head, tail = os.path.split(p)
    if not tail or head == p:
        return p
    head = _real(head)
    if head not in _dirs:
        try:
            _dirs[head] = {n.lower(): n for n in sorted(os.listdir(head), reverse=True)}
        except OSError:
            _dirs[head] = {}
    return os.path.join(head, _dirs[head].get(tail.lower(), tail))



def _content(p):
    """sha1 of a file's content, remembered for as long as its size and mtime stay the same."""
    try:
        p = _real(p)
        st = os.stat(p)
    except OSError:
        return "missing"
    key = (p, st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns)   # a view's link turned to another version's copy: another file
    if key not in _hashes:
        with open(p, "rb") as f:
            _hashes[key] = hashlib.sha1(f.read()).hexdigest()
    return _hashes[key]


def _stamp(paths):
    """What an object was built from, by content: the same in every checkout that has the same files."""
    h = hashlib.sha1()
    for p in paths:
        h.update(_content(p).encode())
    return h.hexdigest()


def seed(cfg):
    """A new worktree starts with the main checkout's objects instead of compiling everything: copy
    its cache once and point the records at this checkout's files.  `fresh` then keeps each object
    whose source and headers have the same content here."""
    if os.path.isdir(cfg.obj) or not cfg.donor or not os.path.isdir(os.path.join(cfg.donor[1], "obj")):
        return 0
    droot, dwork = cfg.donor
    os.makedirs(cfg.work, exist_ok=True)
    tmp = cfg.obj + ".seed"
    shutil.rmtree(tmp, ignore_errors=True)
    def copy(src, dst):
        # the donor may be rebuilding while this copies: an object it replaces mid-copy is simply not seeded
        try:
            shutil.copy2(src, dst)
        except FileNotFoundError:
            pass
    shutil.copytree(os.path.join(dwork, "obj"), tmp, copy_function=copy)
    n = 0
    for d, _, names in os.walk(tmp):
        for name in names:
            if not name.endswith(".obj.json"):
                continue
            q = os.path.join(d, name)
            try:
                with open(q) as f:
                    m = json.load(f)
            except ValueError:
                os.unlink(q)
                continue
            dview = os.path.join(dwork, "view")             # the donor's merged view (versions.py): ours
            here = lambda x: (cfg.root + x[len(droot):] if x == droot or x.startswith(droot + os.sep) else
                              cfg.view + x[len(dview):] if getattr(cfg, "view", None) and x.startswith(dview + os.sep) else x)
            m["source"] = here(m.get("source", ""))
            m["deps"] = [here(x) for x in m.get("deps", [])]
            if "after" in m:
                m["after"] = [[here(p), [here(x) for x in pd]] for p, pd in m["after"]]
            with open(q, "w") as f:
                json.dump(m, f)
            n += 1
    os.rename(tmp, cfg.obj)
    return n


def chain(cfg, source):
    """The files compiled before `source` in its bcc32 run, the first first (ssm.json's `after`: FILE ->
    the file compiled right before it; a -> b -> c runs `bcc32 a b c`).  [] for a file not listed: it is
    compiled alone.  bcc32's scheduler carries stale state from one file of a run into the next
    (reference/BCC32-ALLOCATOR.md, "The state across windows, functions and files")."""
    source = os.path.abspath(source)
    out, seen, s = [], {source}, source
    while s in cfg.after:
        s = cfg.after[s]
        if s in seen:
            raise SystemExit("ssm.json: `after` has a cycle through %s" % os.path.relpath(s, cfg.src))
        if not os.path.exists(s):
            raise SystemExit("ssm.json: `after` names %s, which does not exist" % os.path.relpath(s, cfg.src))
        if any(os.path.basename(x).lower() == os.path.basename(s).lower() for x in seen):
            raise SystemExit("ssm.json: `after` puts two files named %s in one run" % os.path.basename(s))
        seen.add(s)
        out.append(s)
    return out[::-1]


def dependents(cfg, source):
    """The listed files whose bcc32 run includes `source` before them."""
    source = os.path.abspath(source)
    return sorted(f for f in cfg.after if source in chain(cfg, f))


def _after_stamp(after):
    """The predecessors' part of an object's stamp: each one's source and the headers it read."""
    return [p for pred, pdeps in after for p in [pred] + pdeps]


def _dep_moved(cfg, deps):
    """True when a header the object read (its real path, recorded) is no longer the file the build's view
    takes for that name: a version of the build's chain gained or lost its own copy, or the build now names
    another version.  The record's content stamp cannot see that: the old file is unchanged."""
    if not getattr(cfg, "view", None):
        return False
    from .versions import locate
    return any(locate(cfg, d)[0] is None for d in deps)


def fresh(cfg, source):
    """True when the cached object was built from the current source, headers and recipe, and (for a
    file listed under `after`) after the same predecessors, from their current text and headers."""
    obj = cfg.obj_for(source)
    meta = obj + ".json"
    if not (os.path.exists(obj) and os.path.exists(meta) and os.path.exists(obj + ".procs")):
        return False
    try:
        with open(meta) as f:
            m = json.load(f)
    except ValueError:
        return False
    after = m.get("after", [])
    if [p for p, _ in after] != chain(cfg, source):
        return False
    if _dep_moved(cfg, m.get("deps", [])):
        return False
    return (m.get("recipe") == recipe_for(cfg, source)
            and m.get("stamp") == _stamp([source] + m.get("deps", []) + _after_stamp(after)))


def after_key(cfg, source):
    """What a variant of `source` is compiled after, by content ('' for a file compiled alone): for the
    keys of caches that hold results of compiling it (`ssm try`)."""
    pre = chain(cfg, source)
    if not pre:
        return ""
    try:
        with open(cfg.obj_for(source) + ".json") as f:
            after = json.load(f).get("after", [])
    except (OSError, ValueError):
        after = []
    if [p for p, _ in after] != pre:
        after = [(p, deps(cfg, p) or []) for p in pre]
    return "after " + " ".join(os.path.relpath(p, cfg.src) for p in pre) + " " + _stamp(_after_stamp(after))


def _root_rel(cfg, d):
    """A directory as the checkout names it: a path in the build's view (versions.py) as the same path under
    the versions directory (`src/engine/Core/inc`), so the recipe is one in every checkout and every view."""
    if getattr(cfg, "view", None) and (d == cfg.view or d.startswith(cfg.view + os.sep)):
        return os.path.normpath(os.path.join(os.path.relpath(cfg.versions, cfg.root), os.path.relpath(d, cfg.view)))
    return os.path.relpath(d, cfg.root)


def recipe_for(cfg, source):
    """A source's recipe: a Microsoft build's assembly source has the assembler's (msvc.asm_recipe)."""
    from . import msvc
    if msvc.enabled(cfg) and msvc.is_asm(source):
        return msvc.asm_recipe(cfg)
    return recipe(cfg, source)


def recipe(cfg, source=None):
    """The compiler recipe of `source`'s object (of the build's `flags` when None): a `file_flags` entry
    changes only its own file's."""
    inc = [_root_rel(cfg, d) for d in cfg.include]                      # the same in every checkout
    tree = tree_options(cfg)                                            # [] for BC5: its recipe as before
    ms = cfg.raw.get("msvc") if (cfg.raw.get("toolchain") or "").lower() == "msvc" else None   # msvc.py's groups, names
    if ms and "asm" in ms:
        ms = {k: v for k, v in ms.items() if k != "asm"}      # the assembler's flags: its own recipe (asm_recipe)
    ms = ms or (["studio", studio(cfg)] if studio(cfg) else None)
    cf = getattr(cfg, "cflags", None)
    own = cfg.own_flags(source) if source and hasattr(cfg, "own_flags") else []
    return hashlib.sha1(json.dumps([cfg.flags + own, inc, cfg.bc, PLAIN, DEBUG, 7] + ([tree] if tree else [])
                                   + ([ms] if ms else []) + ([["cflags", cf]] if cf is not None else [])
                                   ).encode()).hexdigest()


def flags_for(cfg, source):
    """The build's flags for a source: `cflags` for a C file where the build gives them (config.cflags), then
    the file's own `file_flags`."""
    cf = getattr(cfg, "cflags", None)
    own = cfg.own_flags(source) if hasattr(cfg, "own_flags") else []
    return (cf if cf is not None and source.lower().endswith(".c") else cfg.flags) + own


def command(cfg, source, mode, outdir, extra=None, at=None):
    """bcc32's arguments for compiling `source` (`mode` -c or -S) into outdir -> (directory to run in,
    arguments after the program, the run's files: (host path, stem), `source` last).

    A file listed under `after` is compiled in the same run after its predecessors.  They are named
    relative to the directory the run is in (the file's library directory, so a predecessor in the same
    library has its own __FILE__), by absolute path when a copy is compiled (`at`).  Each predecessor's
    directory is put on the include path AFTER the file's own: bcc32 takes the first directory that has a
    header, so whatever the file finds alone it finds there again, and only a name it would not find
    at all could come from a predecessor's directory (scripts/test_after.py checks the objects)."""
    source = os.path.abspath(source)
    cwd = cfg.libdir(source)
    rel = os.path.relpath(source, cwd)
    if at:
        cwd, rel = at[0], at[1]
    pre = chain(cfg, source)
    dirs = list(cfg.include) + [os.path.dirname(source)]
    for p in pre:
        if os.path.dirname(p) not in dirs:
            dirs.append(os.path.dirname(p))
    names = [(_win(p) if at else os.path.relpath(p, cwd)) for p in pre] + [_studio_name(cfg, rel)]
    inc = ["-I" + _win(d) for d in dirs]
    if studio(cfg).get("include"):
        inc = ["-I" + ";".join(_studio_include(cfg, source, cwd))]
    args = ([mode] + flags_for(cfg, source) + inc + tree_options(cfg) + ["-n" + _win(outdir)]
            + (PLAIN if extra is None else list(extra)) + [n.replace("/", "\\") for n in names])
    files = [(p, os.path.splitext(os.path.basename(p))[0]) for p in pre]
    files.append((source, os.path.splitext(os.path.basename(rel))[0]))
    return cwd, args, files


def _studio_name(cfg, rel):
    """The name bcc32 is given for a source (its __FILE__): `studio.srcdir`'s spelling of the library's source
    directory (BUILTINS.MAK's `SRCdir = code`), whatever the tree's directory is called (Starsiege's `Ts3/Code`)."""
    sd = studio(cfg).get("srcdir")
    parts = rel.replace("\\", "/").split("/")
    if sd and len(parts) == 2 and parts[0].lower() == sd.lower():
        return sd + "/" + parts[1]
    return rel


def _studio_include(cfg, source, cwd):
    """`studio.include` as bcc32 is to be given it.  A variant runs in a copy of the library's directory
    (trial.layout): a relative directory of the path is linked there to the library's own, so a header's
    __FILE__ is the same."""
    out = []
    lib = cfg.libdir(os.path.abspath(source))
    for d in studio(cfg)["include"]:
        if not (len(d) > 1 and d[1] == ":") and os.path.abspath(cwd) != os.path.abspath(lib):
            real, here = os.path.join(lib, *d.split("\\")), os.path.join(cwd, *d.split("\\"))
            if os.path.isdir(real) and not os.path.lexists(here):
                os.makedirs(os.path.dirname(here), exist_ok=True)
                try:
                    os.symlink(real, here)
                except FileExistsError:
                    pass
        out.append(d)
    return out


def _find(d, name):
    """A file in d by name, whatever its case (wine writes files case-insensitively)."""
    for n in os.listdir(d) if os.path.isdir(d) else []:
        if n.lower() == name.lower():
            return os.path.join(d, n)
    return None


def tree_options(cfg):
    """What the compiler tree's BCC32.CFG says, when it has none: its own INCLUDE and LIB.  Borland's
    installer writes that file (BC5's two lines, `-IC:\\BC5\\INCLUDE` and `-LC:\\BC5\\LIB`); a tree copied from
    a CD (C++Builder 3's) has none.  The file's directories are searched after the command line's (both
    trees have a `bitset.h` of their own, and the game finds the engine's), so they go after them.  A build
    whose `studio` names the compiler's directory (`borland`) gets the two under that name."""
    from . import msvc
    if msvc.enabled(cfg):
        return []
    t = studio(cfg).get("borland")
    if t:                                   # the tree under the studio's name for it (_map_tree)
        t = t.rstrip("\\")
        return ["-I" + t + "\\INCLUDE", "-L" + t + "\\LIB"]
    if _find(os.path.join(cfg.bc, "BIN"), "bcc32.cfg"):
        return []
    return ["-IC:\\BC5\\INCLUDE", "-LC:\\BC5\\LIB"]


def compile_one(cfg, source, prefix, extra=None, out=None, at=None):
    """Compile one translation unit.  Returns (object path or None, compiler log, seconds).
    `at` = (directory to run in, the file to compile relative to it): a copy of `source` with other
    text, laid out so that __FILE__ and the include search come out as for `source` itself.
    A file listed under `after` is compiled after its predecessors in one run, into a scratch directory
    of its own; only its object is kept (a predecessor's cached object comes from its own compile)."""
    from . import msvc
    if msvc.enabled(cfg):
        return msvc.compile_one(cfg, source, prefix, extra, out, at)
    source = os.path.abspath(source)
    obj = out or cfg.obj_for(source)
    outdir = os.path.dirname(obj)
    os.makedirs(outdir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(source))[0]
    # wine creates files case-insensitively: remove every case variant of the object first
    for n in os.listdir(outdir):
        if n.lower() in (stem.lower() + ".obj", stem.lower() + ".obj.json"):
            os.unlink(os.path.join(outdir, n))
    pre = chain(cfg, source)
    rundir = outdir
    if pre:
        import threading
        rundir = os.path.join(outdir, ".run-%s-%d-%d" % (stem, os.getpid(), threading.get_ident()))
        shutil.rmtree(rundir, ignore_errors=True)
        os.makedirs(rundir)
    cwd, args, files = command(cfg, source, "-c", rundir, extra, at)
    t = time.time()
    started = time.time_ns()
    r = subprocess.run(["wine", "C:\\BC5\\BIN\\bcc32.exe"] + args, cwd=cwd, env=_env(prefix), stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, errors="replace")
    dt = time.time() - t
    log = "\n".join(l for l in (r.stdout + r.stderr).splitlines()
                    if l.startswith(("Error", "Fatal")) or (l.startswith("Warning") and "inline" not in l))
    after = []
    try:
        if pre:
            for p, pstem in files[:-1]:
                po = _find(rundir, pstem + ".obj")
                if po is None or not os.path.getsize(po):
                    return None, "the predecessor %s did not compile in this run:\n%s" % (
                        os.path.relpath(p, cfg.src), log or (r.stdout + r.stderr)[-2000:]), dt
                if out is None:
                    after.append([p, _deps_of(cfg, cwd, po)])
        produced = _find(rundir, stem + ".obj") if pre else os.path.join(outdir, stem + ".obj")
        if produced is None or not os.path.exists(produced) or not os.path.getsize(produced):
            return None, log or (r.stdout + r.stderr)[-2000:], dt
        if produced != obj:
            os.replace(produced, obj)
    finally:
        if pre:
            shutil.rmtree(rundir, ignore_errors=True)
    if out is None:
        deps = _deps_of(cfg, cwd, obj)
        # The stamp is computed from the files as they are now.  A file rewritten while bcc32 ran (a
        # mutation restored by `git checkout`, another process's edit) would stamp an object built from
        # its old text as built from the new: no stamp then, and the next use compiles again.
        if any(_mtime(f) >= started for f in [source] + deps + [p for p, _ in after]):
            return obj, log, dt
        m = {"recipe": recipe(cfg, source), "deps": deps, "stamp": _stamp([source] + deps + _after_stamp(after)),
             "source": source}
        if after:
            m["after"] = after
        with open(obj + ".json", "w") as f:
            json.dump(m, f)
    return obj, log, dt


def _deps_of(cfg, cwd, obj):
    """The headers an object's dependency records name, as host paths (a studio build's are relative to the
    directory bcc32 ran in, or on the studio's drive: the real file each stands for)."""
    if not studio(cfg):
        return sorted({_real(h) for h in (_host(d) for d in omf.load(obj)[0].deps) if h})
    out = set()
    for d in omf.load(obj)[0].deps:
        h = _studio_host(cfg, cwd, d)
        if h:
            out.add(h)              # in the view or the drive's directory, not resolved: a version that takes
    return sorted(out)              # the header over later is a change of what the link names


def _mtime(p):
    try:
        return os.stat(_real(p)).st_mtime_ns
    except OSError:
        return 0


def preprocess(cfg, source, prefix, out, at=None):
    """Run the compiler's own preprocessor (cpp32) on a translation unit, laid out as compile_one
    lays it out (`at` the same).  Every line of the result starts `/* FILE LINE: */`: which file and
    line each piece of text came from, headers included, in the order the compiler reads them.
    Returns (path of the text or None, log)."""
    source = os.path.abspath(source)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.unlink(out)
    cwd = cfg.libdir(source)
    rel = os.path.relpath(source, cwd).replace("/", "\\")
    if at:
        cwd, rel = at[0], at[1].replace("/", "\\")
    flags = [f for f in flags_for(cfg, source) if f.startswith(("-D", "-U"))]
    cmd = (["wine", "C:\\BC5\\BIN\\cpp32.exe"] + flags + ["-I" + _win(d) for d in cfg.include]
           + ["-I" + _win(os.path.dirname(source))] + tree_options(cfg)[:1] + ["-o" + _win(out), rel])
    r = subprocess.run(cmd, cwd=cwd, env=_env(prefix), stdin=subprocess.DEVNULL, capture_output=True,
                       text=True, errors="replace")
    log = "\n".join(l for l in (r.stdout + r.stderr).splitlines() if l.startswith(("Error", "Fatal")))
    return (out if os.path.exists(out) and os.path.getsize(out) else None), log


def _carry(d, o):
    """The debug twin's function list, carried over to the plain object: (exact, procs).

    Debug flags sometimes change the code (a dead local kept alive, a temporary not shared), so the
    twin's offsets cannot be used as they are.  Its fixups can: both compiles emit the same
    references in the same order.  Each function is placed in the plain object by its first and
    last fixup, a function without fixups by the gap to the one before it, and the result is
    accepted only if every gap between functions and the tail of the section come out as in the
    twin, or the plain object's line record for the function's first line settles it."""
    plain = {s.name: s for s in o.sections if not s.virtual}
    out = []
    for sec in d.sections:
        if sec.virtual:
            continue
        ps = sorted((off, size, name) for (s_, off, size, name) in d.procs if s_ is sec)
        if not ps:
            continue
        q = plain.get(sec.name)
        kind = lambda f: (f[1], f[2] if isinstance(f[2], str) else f[2].name)
        if q is None or [kind(f) for f in sec.fixups] != [kind(f) for f in q.fixups]:
            return False, []
        if len(sec.data) == len(q.data) and [f[0] for f in sec.fixups] == [f[0] for f in q.fixups]:
            out += [[sec.name, off, size, name] for (off, size, name) in ps]
            continue
        df, pf = [f[0] for f in sec.fixups], [f[0] for f in q.fixups]
        k, dend, pend = 0, 0, 0
        for off, size, name in ps:
            while k < len(df) and df[k] < off:
                k += 1
            i = k
            while k < len(df) and df[k] < off + size:
                k += 1
            if k > i:
                start = pf[i] - (df[i] - off)
                end = pf[k - 1] + (off + size - df[k - 1])
            else:
                start = pend + (off - dend)
                end = start + size
            want = pend + (off - dend)
            if start != want:
                # the code changed length at the end of the function before, or at the head of this
                # one.  The line record of the function's first line says which.
                here = {(f, l) for (s_, o_, f, l) in d.lines if s_ is sec and o_ == off}
                low = pf[i - 1] if i else -1
                marks = {o_ for (s_, o_, f, l) in o.lines if s_ is q and (f, l) in here and low < o_}
                if k > i and start in marks and out and out[-1][0] == sec.name:
                    out[-1][2] = start - (off - dend) - out[-1][1]
                elif want in marks:
                    start = want
                else:
                    return False, []
            if end <= start:
                return False, []
            out.append([sec.name, start, end - start, name])
            dend, pend = off + size, end
        if len(q.data) - pend != len(sec.data) - dend:
            return False, []
    return True, out


def _twin_again(cfg, source, prefix, obj, tmp, at=None):
    """The plain compile worked and the debug twin did not: on a loaded machine bcc32 under wine
    sometimes produces nothing.  Try once more; if that fails too, drop the cache record so the next
    scan compiles the file again instead of keeping inferred boundaries."""
    dbg = compile_one(cfg, source, prefix, extra=DEBUG, out=os.path.join(tmp, os.path.basename(obj)), at=at)[0]
    if dbg is None and os.path.exists(obj + ".json"):
        os.unlink(obj + ".json")
    return dbg


def boundaries(cfg, source, prefix, obj, at=None):
    """Compile the debug twin and, if its code equals obj's, write obj + '.procs': the exact functions
    of each real code segment.  Returns True when exact boundaries were written.  `at`: the copy obj was
    compiled from (a variant), which the twin must compile too."""
    side = obj + ".procs"
    tmp = os.path.join(os.path.dirname(obj), ".dbg-" + os.path.basename(obj))
    dbg, log, dt = compile_one(cfg, source, prefix, extra=DEBUG,
                               out=os.path.join(tmp, os.path.basename(obj)), at=at)
    if dbg is None:
        dbg = _twin_again(cfg, source, prefix, obj, tmp, at)
    exact, procs = False, []
    if dbg is not None:
        d = omf.load(dbg)[0]
        exact, procs = _carry(d, omf.load(obj)[0])
    shutil.rmtree(tmp, ignore_errors=True)
    with open(side, "w") as f:
        json.dump({"exact": exact, "procs": procs}, f)
    return exact


def _own_procs(obj):
    """When the project's flags already ask for debug records (the shipped image was built with
    them: see HANDOFF.md), the object carries its own function list and no twin is needed."""
    try:
        o = omf.load(obj)[0]
    except Exception:
        return False
    procs = [[sec.name, off, size, name] for (sec, off, size, name) in o.procs if not sec.virtual]
    if not procs:
        return False
    with open(obj + ".procs", "w") as f:
        json.dump({"exact": True, "procs": procs}, f)
    return True


def compile_pair(cfg, source, prefixes, out=None, at=None, extra=None):
    """Plain compile and debug twin; concurrent when two prefixes are given.  Same result as compile_one.
    `extra`: more options for the plain compile (a precompiled header), only where no twin is needed.
    A Microsoft object carries its own function list (msvc.compile_one writes it): no twin."""
    from . import msvc
    if msvc.enabled(cfg):
        return compile_one(cfg, source, prefixes[0], out=out, at=at, extra=list(extra) if extra else None)
    if "-v" in cfg.flags:
        r = compile_one(cfg, source, prefixes[0], out=out, at=at, extra=PLAIN + list(extra) if extra else None)
        if r[0] is None or _own_procs(r[0]):
            return r
    if len(prefixes) < 2:
        r = compile_one(cfg, source, prefixes[0], out=out, at=at)     # `at` kept: a variant's copy, not the file
        if r[0]:
            boundaries(cfg, source, prefixes[0], r[0], at)
        return r
    obj = out or cfg.obj_for(source)
    tmp = os.path.join(os.path.dirname(obj), ".dbg-" + os.path.basename(obj))
    with ThreadPoolExecutor(2) as ex:
        fd = ex.submit(compile_one, cfg, source, prefixes[1], DEBUG, os.path.join(tmp, os.path.basename(obj)), at)
        r = compile_one(cfg, source, prefixes[0], out=out, at=at)
        dbg = fd.result()[0]
    if r[0] and not dbg:
        dbg = _twin_again(cfg, source, prefixes[1], obj, tmp, at)
    exact, procs = False, []
    if r[0] and dbg:
        d = omf.load(dbg)[0]
        exact, procs = _carry(omf.load(dbg)[0], omf.load(r[0])[0])
    shutil.rmtree(tmp, ignore_errors=True)
    if r[0]:
        with open(r[0] + ".procs", "w") as f:
            json.dump({"exact": exact, "procs": procs}, f)
    return r


AUTO_LANES = range(60, 76)             # clear of shapes_all's 1..P and solve_all's --lane-base 20
_CLAIM = {}                            # the lane this process holds: {"lane": n, "lock": the open lock file}


def lane(cfg=None):
    """Which of several concurrent searches in one checkout this process is: each lane has its own
    wine prefixes and scratch directories.  `SSM_LANE` names it (scripts/shapes_all.py sets it per
    job).  Without it, and given `cfg`, the process CLAIMS one: lane 0 when no other run holds it,
    else the first free of AUTO_LANES (a lock file per lane under cfg.work, held until the process
    and its pool exit), so `ssm try` beside a `try --climb` running in the background of the same
    checkout no longer removes that run's scratch.  The claim is exported as SSM_LANE, so every later
    call, with cfg or without, and every child process gives the same lane."""
    if "SSM_LANE" not in os.environ and cfg is not None and not _CLAIM:
        _claim(cfg)
    try:
        return int(os.environ.get("SSM_LANE", "0"))
    except ValueError:
        return 0


def _claim(cfg):
    import fcntl
    import sys
    os.makedirs(cfg.work, exist_ok=True)
    for n in [0] + list(AUTO_LANES):
        lk = open(os.path.join(cfg.work, "lane-%d.lock" % n), "w")
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            lk.close()
            continue
        _CLAIM.update(lane=n, lock=lk)
        if n:
            os.environ["SSM_LANE"] = str(n)
            print("ssm: another run holds this checkout's scratch; this one works in lane %d" % n, file=sys.stderr)
        return
    raise SystemExit("ssm: %d runs already compile variants in this checkout (lanes 0, %d..%d): wait for one to end"
                     % (len(AUTO_LANES) + 1, AUTO_LANES[0], AUTO_LANES[-1]))


def lane_prefix(n, cfg=None):
    """Worker n's prefix number in this process's lane (lane 0: the numbers `ssm try` always used)."""
    k = lane(cfg)
    return n if not k else 100 + 40 * k + n                    # n below 40: the pool, and live.PREFIX


def deps(cfg, source):
    """The headers the last compile of `source` read (its cache record; a new worktree seeds its cache
    from the main checkout's first), or None."""
    for attempt in range(2):
        try:
            with open(cfg.obj_for(source) + ".json") as f:
                return json.load(f).get("deps", [])
        except (OSError, ValueError):
            if attempt == 0:
                seed(cfg)
    return None


def pch(cfg, source, prefix, text, layout):
    """A precompiled header for the variants of `source` (`ssm try`): -> the options that use it, or
    [] when the file's headers do not precompile (one of them defines data or code: the game's header
    statics lead most modules, and bcc32 then writes none).  Generated once, from `text` laid out as
    the variants are (`layout(text, dir)` -> (copy, at)), and kept in cfg.work/pch under the content
    of the headers and of the file's text up to its last #include; bcc32 checks it against what it
    reads and does not use one that differs.  Measured on twenty files (scripts/test_sweep.py): the
    objects are byte for byte the plain compile's; a compile takes a quarter of the time.  None for a
    file listed under `after`: the run's first file would generate the header and use it.  None for a C
    file either: compiled as C (a build's `cflags`), bcc32 5.3 lays out a function's frame by the state a
    precompiled header leaves (picaNew's `png_do_bgr` and libpng's `png_handle_*`: other frame sizes and
    offsets with one), so a variant would be judged on code the plain compile does not give."""
    import re
    from . import msvc
    if chain(cfg, source) or msvc.enabled(cfg) or source.lower().endswith(".c"):
        return []
    hdrs = deps(cfg, source)
    if hdrs is None:
        return []
    head = text[:max((m.end() for m in re.finditer(r"^[ \t]*#[ \t]*include\b.*$", text, re.M)), default=0)]
    key = hashlib.sha1((recipe(cfg, source) + _stamp(hdrs) + head).encode("utf-8", "replace")).hexdigest()[:20]
    d = os.path.join(cfg.work, "pch")
    os.makedirs(d, exist_ok=True)
    csm = os.path.join(d, key + ".csm")
    use = ["-Hu", "-H=" + _win(csm)]
    if os.path.exists(csm):
        return use
    if os.path.exists(csm + ".none"):
        return []
    tmp = os.path.join(d, key + ".%d" % os.getpid())
    shutil.rmtree(tmp, ignore_errors=True)
    copy, at = layout(text, tmp)
    gen = os.path.join(tmp, "h.csm")
    obj = compile_one(cfg, source, prefix, out=os.path.join(tmp, "o", "x.obj"), at=at, extra=PLAIN + ["-H=" + _win(gen)])[0]
    if obj and os.path.exists(gen) and os.path.getsize(gen):
        os.replace(gen, csm)
    elif obj:
        open(csm + ".none", "w").close()
    shutil.rmtree(tmp, ignore_errors=True)
    return use if os.path.exists(csm) else []


def load_procs(obj_path, o):
    """Attach the debug twin's function list to a loaded object.  Returns True/False (exact or not),
    or None when the object has no boundary record (a library member)."""
    from . import coff
    if o.translator == coff.TRANSLATOR:
        return True                       # a Microsoft object's symbol table is its function list (coff.py)
    try:
        with open(obj_path + ".procs") as f:
            m = json.load(f)
    except (OSError, ValueError):
        return None
    by = {s.name: s for s in o.sections if not s.virtual}
    o.procs = [(by[n], off, size, name) for (n, off, size, name) in m["procs"] if n in by]
    return m["exact"]


def build(cfg, sources, jobs=None, force=False, progress=None):
    """Compile every stale source in parallel.  Returns {source: (obj or None, log, seconds)}."""
    seed(cfg)
    todo = [s for s in sources if force or not fresh(cfg, s)]
    results = {s: (cfg.obj_for(s), "", 0.0) for s in sources if s not in set(todo)}
    if not todo:
        return results
    jobs = max(1, min(jobs or os.cpu_count(), len(todo)))
    pool = Queue()
    with ThreadPoolExecutor(jobs) as ex:
        for p in ex.map(lambda k: prefix_up(cfg, k), range(jobs)):
            pool.put(p)

        def one(s):
            p = pool.get()
            try:
                return s, compile_pair(cfg, s, [p])
            finally:
                pool.put(p)

        for s, r in ex.map(one, todo):
            results[s] = r
            if progress:
                progress(s, r)
    return results
