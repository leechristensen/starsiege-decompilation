"""Versions of the sources, and the merged view a build compiles.

`src/` holds one directory per version of the program, named `yyyy-mm_version` (the compile date in the
executable, then the version): `src/1999-08_1.004/`, `src/1999-06_1.003/`.  Each holds whole files and no
version conditionals.  One version is the complete base; every other holds only the files that differ from
its parent's, and its `version.json` names the parent:

    {"parent": "1999-08_1.004", "removed": []}

(`removed`: paths, under the version directory, that the parent has and this version does not; a path names
a file or everything under a directory.  The base's `parent` is null.)  The manifest sits in the version's own
directory, not in ssm.json, so a version is self-contained: `ls src/1999-06_1.003` is what it changed, and a
new version is a directory, not a change to the tool's configuration; a build names only its version
(ssm.json's `version`, a build's own `version`).

A file is found in the build's version first, then its parent's, and so on.  The compilers do not search
that way by themselves: a `#include "x.h"` in quotes is looked for first in the directory of the including
file, so an unchanged base file including its neighbour would get the BASE's header even where the build's
version has its own.  So each build compiles from a merged view (`sync`): a directory in its scratch
(`<work>/view`) with the tree's directories as real directories and one symbolic link per file, to the
nearest version's copy.  The compilers, run in the view, see one tree as before: the same relative paths
(`code\\x.cpp`, __FILE__), the same include directories under it, every quoted include found beside the
file in the version that wins.  A module's name is its path in the view, the path under a version directory
(`game/code/turret`), as before the versions: state/, link.order and the function starts do not change.

A build's view also holds the MOUNTS (ssm.json's `mounts`, `{"tools": {"dir": "src/tools", "was": "engine/Tools"}}`):
directories outside every version, each linked file by file under its name at the top of the view
(`tools/Vt/code/vt.cpp`), in every build's view whatever its version.  The studio's tools' own files live there
(`src/tools/<tool>/`): a tool build compiles them beside the engine its version gives, under the same relative
names (`code\\vt.cpp`) and from the same kind of directory as before.  A module of a mount is named by its
path in the view (`tools/Vt/code/vt`).  A build that walks the whole tree for its sources (the game's) does not
compile a mount; a build of `"sources": "order"` or a list compiles what it names.  `was` is where the mount's
files lived under the versions before: a user's path there (`src/engine/Tools/Vt/code/vt.cpp`) is read as the
file's new place (`moved`).

Writing a file through its link writes the version's file; a tool that would replace a link (a rename onto
it) must write `cfg.real(path)` instead.  A regular file found in the view (nothing should put one there) is
moved aside to `<work>/view-stray/` with a warning, and the link restored.
"""
import fcntl
import json
import os
import shutil
import sys

MANIFEST = "version.json"
_SYNCED = set()


def manifest(vdir):
    """A version directory's version.json, {} when it has none."""
    p = os.path.join(vdir, MANIFEST)
    try:
        with open(p) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except ValueError as e:
        raise SystemExit("ssm: %s: %s" % (p, e))


def chain(root, name):
    """[version directories], the build's own first and the base last."""
    out, seen = [], set()
    while name:
        if name in seen:
            raise SystemExit("ssm: the versions under %s name each other as parents: %s" % (
                root, " -> ".join(os.path.basename(d) for d in out + [os.path.join(root, name)])))
        seen.add(name)
        d = os.path.join(root, name)
        if not os.path.isdir(d):
            raise SystemExit("ssm: no version %s: %s is not a directory%s" % (
                name, d, " (the parent of %s)" % os.path.basename(out[-1]) if out else ""))
        out.append(d)
        name = manifest(d).get("parent")
    return out


def names(root):
    """The version directories under root (those with a manifest: a mount such as src/tools is not one), by
    name."""
    try:
        return sorted(n for n in os.listdir(root) if os.path.isfile(os.path.join(root, n, MANIFEST)))
    except OSError:
        return []


def mounts_of(c, x):
    """{name in the view: absolute directory} from a config's `mounts` (a value is the directory, relative to
    the config's root, or {"dir": .., "was": ..}); x resolves a configured path."""
    out = {}
    for name, v in (c.get("mounts") or {}).items():
        d = v["dir"] if isinstance(v, dict) else v
        if os.sep in name or "/" in name or not name:
            raise SystemExit("ssm: mount %r: a mount is one directory at the top of the view" % name)
        out[name] = x(d)
    return out


def moved_of(c):
    """{old path under a version (engine/Tools): the mount's name (tools)} from a config's `mounts`."""
    return {os.path.normpath(v["was"]): name for name, v in (c.get("mounts") or {}).items()
            if isinstance(v, dict) and v.get("was")}


def _files(vdir):
    """{relative path: absolute path} of a version directory's files (its manifest left out)."""
    out = {}
    for d, dirs, ns in os.walk(vdir):
        dirs.sort()
        for n in ns:
            p = os.path.join(d, n)
            rel = os.path.relpath(p, vdir)
            if rel != MANIFEST:
                out[rel] = p
    return out


def merged(dirs, mounts=None):
    """{relative path in the view: the file it links to} for a chain (nearest first), and each mount's files
    under its name.  Names are compared whatever their case (the compilers find a file whatever its case): a
    version's copy replaces its parent's under the parent's spelling, so a module keeps its name.  A mount
    whose name a version also has at its top is refused."""
    want, spell = {}, {}            # lower-case rel -> (rel, target); lower-case dir -> its spelling

    def spelled(rel):
        parts = rel.split(os.sep)
        out = []
        for k in range(len(parts) - 1):
            low = os.sep.join(parts[:k + 1]).lower()
            spell.setdefault(low, parts[k])
            out.append(spell[low])
        return os.sep.join(out + [parts[-1]])

    for vdir in reversed(dirs):
        for r in manifest(vdir).get("removed") or []:
            low = os.path.normpath(r.replace("/", os.sep)).lower()
            for k in [k for k in want if k == low or k.startswith(low + os.sep)]:
                del want[k]
        for rel, p in _files(vdir).items():
            low = rel.lower()
            want[low] = (want[low][0] if low in want else spelled(rel), p)
    for name, mdir in sorted((mounts or {}).items()):
        if not os.path.isdir(mdir):
            raise SystemExit("ssm: the mount %s: %s is not a directory" % (name, mdir))
        files = {os.path.join(name, rel).lower(): (os.path.join(name, rel), p) for rel, p in _files(mdir).items()}
        # A version may hold its own copy of a mount's FILE, under the mount's name and the file's path
        # (the demo's `darkstar/Dgfx/code/b_blit.asm`): the copy replaces the mount's file in that version's
        # builds, as a version's copy replaces its parent's.  Anything else of a version under a mount's name
        # is a directory clash, and refused.
        clash = [k for k in want if k.split(os.sep)[0] == name.lower() and k not in files]
        if clash:
            raise SystemExit("ssm: the mount %s (%s) has the name of a directory the versions have: %s"
                             % (name, mdir, want[clash[0]][1]))
        for low, (rel, p) in files.items():
            want[low] = (rel, want[low][1]) if low in want else (rel, p)
    return dict(want.values())


def sync(view, dirs, force=False, mounts=None):
    """Make `view` the merged tree of `dirs` (nearest first) and the mounts: a link per file to the nearest
    version's copy or the mount's file, nothing else.  Cheap when nothing changed (a walk and a readlink per file); under a lock, so
    concurrent runs of one build do not race."""
    if view in _SYNCED and not force:
        return
    want = merged(dirs, mounts)
    os.makedirs(os.path.dirname(view), exist_ok=True)
    with open(view + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        have = {}
        for d, sub, ns in os.walk(view):
            for n in ns:
                p = os.path.join(d, n)
                have[os.path.relpath(p, view)] = p
        for rel, p in have.items():
            if os.path.islink(p):
                if rel not in want:
                    os.unlink(p)
                continue
            stray = os.path.join(os.path.dirname(view), "view-stray", rel)
            os.makedirs(os.path.dirname(stray), exist_ok=True)
            os.replace(p, stray)
            print("ssm: %s was a file of its own in the build's view, not a link to a version's copy: moved "
                  "to %s" % (p, stray), file=sys.stderr)
        for rel, target in want.items():
            q = os.path.join(view, rel)
            try:
                if os.readlink(q) == target:
                    continue
            except OSError:
                pass
            os.makedirs(os.path.dirname(q), exist_ok=True)
            tmp = q + ".ssm-%d" % os.getpid()
            if os.path.lexists(tmp):
                os.unlink(tmp)
            os.symlink(target, tmp)
            os.replace(tmp, q)
        for d, sub, ns in os.walk(view, topdown=False):      # directories no version has any more
            if d != view and not os.listdir(d):
                os.rmdir(d)
    _SYNCED.add(view)


def real(view, dirs, p, mounts=None):
    """The file a path in the view stands for: the version's copy (or the mount's file) it links to, or (a
    file not there yet) where it would be in its mount or in the build's own version."""
    p = os.path.abspath(p)
    if not (p == view or p.startswith(view + os.sep)):
        return p
    if os.path.islink(p):
        return os.readlink(p)
    rel = os.path.relpath(p, view)
    if rel == ".":
        return dirs[0]
    top, _, rest = rel.partition(os.sep)
    if top in (mounts or {}):
        return os.path.join(mounts[top], rest) if rest else mounts[top]
    for d in dirs:
        if os.path.exists(os.path.join(d, rel)):
            return os.path.join(d, rel)
    return os.path.join(dirs[0], rel)


def locate(cfg, p):
    """A file a user named -> (the path in the build's view, None) or (None, why it is refused).  A real
    file of a version directory names its module; when the build compiles another version's copy of that
    module, it is refused with the name of the file the build uses."""
    p = os.path.abspath(p)
    if not cfg.view or p == cfg.view or p.startswith(cfg.view + os.sep):
        return p, None
    for name, mdir in (getattr(cfg, "mounts", None) or {}).items():
        if p == mdir or p.startswith(mdir + os.sep):
            return os.path.join(cfg.view, name, os.path.relpath(p, mdir)) if p != mdir else os.path.join(cfg.view, name), None
    root = cfg.versions
    if not p.startswith(root + os.sep):
        return p, None
    rel = os.path.relpath(p, root)
    vname, _, inner = rel.partition(os.sep)
    if not inner:
        return p, None
    from .bcc import _real
    q = _real(os.path.join(cfg.view, inner))
    build = "build %s" % cfg.build if cfg.build else "the default build"
    chain_names = " -> ".join(os.path.basename(d) for d in cfg.chain)
    if not os.path.lexists(q):
        if os.path.exists(p):
            return None, "%s: %s's versions (%s) have no %s" % (os.path.relpath(p), build, chain_names, inner)
        return q, None                       # not there yet (`move` creates nothing, but says so itself)
    used = os.path.realpath(q)
    if os.path.exists(p) and used != os.path.realpath(p):
        return None, ("%s is not what %s compiles: its version chain (%s) takes %s from %s, %s"
                      % (os.path.relpath(p), build, chain_names, inner,
                         os.path.basename(_version_of(root, used)), os.path.relpath(used)))
    return q, None


def moved(cfg, v):
    """A path a user gave that names a mount's file at its old place under the versions (`was`): the old
    module path (`src/engine/Tools/Vt/code/vt.cpp`) or a version's (`src/1999-08_1.004/engine/Tools/..`), absolute
    or relative to the checkout -> (the path in the view, the file's real path), or None."""
    if not cfg.view:
        return None
    was = getattr(cfg, "moved", None) or {}
    p = os.path.normpath(os.path.abspath(v) if os.path.isabs(v) else os.path.join(cfg.root, v))
    if not p.startswith(cfg.versions + os.sep):
        return None
    rel = os.path.relpath(p, cfg.versions)
    cands = [rel]
    first, _, inner = rel.partition(os.sep)
    if inner and first in names(cfg.versions):
        cands.append(inner)
    for r in cands:
        for old, name in was.items():
            if r.lower() == old.lower() or r.lower().startswith(old.lower() + os.sep):
                rest = r[len(old) + 1:]
                q = os.path.join(cfg.view, name, rest) if rest else os.path.join(cfg.view, name)
                return q, real(cfg.view, cfg.chain, q, cfg.mounts)
    return None


def _version_of(root, p):
    rel = os.path.relpath(p, root)
    return os.path.join(root, rel.split(os.sep)[0])
