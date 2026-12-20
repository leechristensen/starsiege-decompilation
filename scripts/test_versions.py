"""The sources' versions (ssm/versions.py): the chain, the merged view, the compile from it.

    PYTHONPATH=. python3 scripts/test_versions.py

In a scratch tree of two versions, `base` (complete) and `child` (parent `base`):
- the view links each file to the nearest version's copy, keeps the parent's spelling of a name the child
  spells in another case, leaves out what the child's manifest `removed` names, drops a link whose file is
  gone, and moves a regular file found in the view aside;
- a `#include "x.h"` in quotes, in a file only the base has, of a header both versions have: compiled for
  `child` it reads the child's header, for `base` the base's (the object's bytes say which);
- `cfg.real` takes a path in the view to the version's file; `versions.locate` takes a real file to the view
  and refuses the base's copy of a module the child has, naming the child's file;
- the build's `src`, `include`, `after` and `libs` under the versions directory are read in the view, and the
  compile recipe names include directories as before the versions (`src/lib/inc`); a `libs` path that names
  a version directory (`src/base/lib/x.lib`) is that file, not a path in the view;
- msvc's drive with `"root": ""` is the view itself (D:\\darkstar\\lib\\inc), its mount still D:\\darkstar\\Tools;
- a `removed` directory leaves everything under it out of the view;
- a mount (`mounts`: src/tools as `tools/`) is in every version's view, is not a version, is not among the
  sources of a build that walks the tree and is among those a list names; `cfg.real`, `locate` and `moved`
  (the old place, `src/lib/Tools/..`, and a version's `src/base/lib/Tools/..`) take its files to and from the
  view; a mount with the name of a version's directory is refused; msvc's drive maps a mount (D:\\darkstar\\Tools);
  a version mounted (`darkstar`) is in another chain's view without its manifest, and not in its own chain's;
- a mount's file compiles from its library directory as `code\\t.cpp` (its __FILE__ in the object).
- `ssm versions A B` (ssm/vdiff.py): pads (blank lines standing for dropped lines) and address markers are no
  change by default, a file differing in them alone is not listed, `--all` shows both; `-w` leaves out a
  whitespace-only change; a name by an unambiguous part; the tree lists each version's files and builds;
- the committed diffs, reference/versions/, are what `ssm versions --write` writes today (else: stale).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from ssm import bcc, config, omf, versions

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = 0


def check(ok, text):
    global bad
    print("%s %s" % ("ok  " if ok else "FAIL", text))
    bad += not ok


def write(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)


def tree(top):
    src = os.path.join(top, "src")
    write(os.path.join(src, "base", "version.json"), json.dumps({"parent": None}))
    write(os.path.join(src, "child", "version.json"), json.dumps({"parent": "base", "removed": ["lib/inc/gone.h", "lib/old"]}))
    write(os.path.join(src, "base", "lib", "old", "code", "o.cpp"), "int o() { return 3; }\n")
    write(os.path.join(src, "base", "lib", "old", "inc", "o.h"), "\n")
    write(os.path.join(src, "tools", "T", "code", "t.cpp"), 'const char *name = __FILE__;\nint t() { return 4; }\n')
    write(os.path.join(src, "base", "lib", "code", "a.cpp"),
          '#include "x.h"\nint value() { return X_VALUE; }\n')
    write(os.path.join(src, "base", "lib", "code", "x.h"), "#define X_VALUE 0x1234567\n")
    write(os.path.join(src, "child", "lib", "code", "x.h"), "#define X_VALUE 0x7654321\n")
    write(os.path.join(src, "base", "lib", "inc", "gone.h"), "\n")
    write(os.path.join(src, "base", "lib", "inc", "kept.h"), "\n")
    write(os.path.join(src, "base", "lib", "code", "P.CPP"), "int p() { return 1; }\n")
    write(os.path.join(src, "child", "lib", "code", "p.cpp"), "int p() { return 2; }\n")
    write(os.path.join(src, "base", "lib", "x.lib"), "")
    return src


def make_cfg(top, version, real, **more):
    c = {"exe": real.raw["exe"], "bc": real.raw["bc"], "wine_template": real.raw["wine_template"],
         "flags": " ".join(real.flags), "versions": "src", "version": version, "src": "src",
         "include": ["lib/inc"], "libs": ["src/lib/x.lib"], "after": {"lib/code/a.cpp": "lib/code/P.CPP"},
         "functions": "", "work": os.path.join(top, "work-" + version),
         "mounts": {"tools": {"dir": "src/tools", "was": "lib/Tools"}}}
    c.update(more)
    p = os.path.join(top, "ssm-%s%s.json" % (version, "-" + "-".join(sorted(more)) if more else ""))
    with open(p, "w") as f:
        json.dump(c, f)
    return config.Config(p)


def value_in(obj):
    data = b"".join(s.data for s in omf.load(obj)[0].sections)
    return {v for v, b in ((0x1234567, (0x1234567).to_bytes(4, "little")), (0x7654321, (0x7654321).to_bytes(4, "little")))
            if b in data}


def test_studio(top, src, real):
    """A Borland build's `studio` key (bcc.studio): the studio's include path as its make file gave it, a relative
    `inc` and the drive every library copied its headers to, so a debug build's asserts name a header as the
    original's strings do (`inc\\tVector.h`, `D:\\Phoenix\\Inc\\tvector.h`), and the source by `srcdir`'s spelling;
    the cache record's headers are the real files; a variant compiled from a copy (`at`) names them alike."""
    write(os.path.join(src, "base", "slib", "Code", "s.cpp"),
          '#include "s.h"\n#include "o.h"\nconst char *names[] = { s_h, o_h, __FILE__ };\n')
    write(os.path.join(src, "base", "slib", "inc", "s.h"), "static const char *s_h = __FILE__;\n")
    write(os.path.join(src, "base", "olib", "inc", "o.h"), "static const char *o_h = __FILE__;\n")
    c = make_cfg(top, "base", real, after={}, include=["slib/inc", "olib/inc"],
                 studio={"drive": {"letter": "D", "as": "Phoenix", "inc": ["slib/inc", "olib/inc"]},
                         "include": ["inc", "D:\\Phoenix\\Inc"], "srcdir": "code"})
    c.sync_view()
    source = os.path.join(c.view, "slib", "Code", "s.cpp")
    cwd, args, _ = bcc.command(c, source, "-c", os.path.join(top, "o"))
    check("-Iinc;D:\\Phoenix\\Inc" in args and args[-1] == "code\\s.cpp" and cwd == os.path.join(c.view, "slib"),
          "studio: bcc32 runs in the library's directory with -Iinc;D:\\Phoenix\\Inc on code\\s.cpp (%s)" % args[-3:])
    copy = os.path.join(top, "variant", "src", "slib", "Code", "s.cpp")
    write(copy, open(source).read())
    p = bcc.prefix_up(c, 0)
    try:
        obj, log, _ = bcc.compile_one(c, source, p)
        var, vlog, _ = bcc.compile_one(c, source, p, out=os.path.join(top, "variant", "obj", "s.obj"),
                                       at=(os.path.join(top, "variant", "src", "slib"), "Code/s.cpp"))
    finally:
        subprocess.run(["wineserver", "-k"], env=bcc._env(p), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for what, o, lg in (("the file", obj, log), ("a variant from a copy", var, vlog)):
        data = b"".join(s.data for s in omf.load(o)[0].sections) if o else b""
        check(all(n in data for n in (b"inc\\s.h\0", b"D:\\Phoenix\\Inc\\o.h\0", b"code\\s.cpp\0")),
              "studio, %s: the strings name inc\\s.h, D:\\Phoenix\\Inc\\o.h and code\\s.cpp (%s)" % (what, lg or data[:80]))
    with open(obj + ".json") as f:
        deps = json.load(f)["deps"]
    want = {os.path.join(src, "base", "slib", "inc", "s.h"), os.path.join(src, "base", "olib", "inc", "o.h")}
    check(want <= {os.path.realpath(d) for d in deps} and not any(d.startswith(src + os.sep) for d in deps),
          "studio: the cache record's headers stand for the real files, named in the view or on the drive, so a "
          "version that takes one over later is a change (%s)" % deps)
    # `borland`: the studio's compiler directory, the build's tree under that name
    st = dict(c.raw["studio"], borland="C:\\Studio\\Borland")
    c2 = make_cfg(top, "base", real, after={}, include=["slib/inc", "olib/inc"], studio=st)
    c2.sync_view()
    _, args2, _ = bcc.command(c2, os.path.join(c2.view, "slib", "Code", "s.cpp"), "-c", os.path.join(top, "o"))
    bcc._map_tree(c2, p)
    link = os.path.join(p, "drive_c", "Studio", "Borland")
    check("-IC:\\Studio\\Borland\\INCLUDE" in args2 and "-LC:\\Studio\\Borland\\LIB" in args2
          and os.path.islink(link) and os.path.realpath(link) == os.path.realpath(c2.bc)
          and bcc.recipe(c2) != bcc.recipe(c),
          "studio.borland: bcc32 is given the tree's INCLUDE and LIB under the studio's directory, which the prefix "
          "maps to the build's tree, and the objects' recipe is another (%s)" % [a for a in args2 if a[:2] in ("-I", "-L")])


def test_vdiff(real):
    """ssm versions on a scratch pair of versions, and the committed diffs against the sources."""
    import io
    from types import SimpleNamespace as NS
    from ssm import vdiff
    top = tempfile.mkdtemp(prefix="test-vdiff-", dir=config.scratch_root() if os.path.isdir(config.scratch_root()) else None)
    try:
        src = os.path.join(top, "src")
        base = ["int a;", "//@ 0x00401000", "void f()", "{", "   g();", "   h();", "   AssertISV( x, \"y\" );", "}"]
        # the child dropped h(); a blank line keeps the assert's line; its marker names another address
        kid = ["int a;", "//@ 0x00402000", "void f()", "{", "   g();", "", "   AssertISV( x, \"y\" );", "}"]
        write(os.path.join(src, "1999-08_9.2", "version.json"), json.dumps({"parent": None, "removed": []}))
        write(os.path.join(src, "1999-01_9.1", "version.json"), json.dumps({"parent": "1999-08_9.2", "removed": ["gone.h"]}))
        write(os.path.join(src, "1999-08_9.2", "f.cpp"), "\n".join(base) + "\n")
        write(os.path.join(src, "1999-01_9.1", "f.cpp"), "\n".join(kid) + "\n")
        write(os.path.join(src, "1999-08_9.2", "m.cpp"), "//@ 0x00401000\nint m;\n")
        write(os.path.join(src, "1999-01_9.1", "m.cpp"), "//@1004 0x00403000\n\nint m;\n")
        write(os.path.join(src, "1999-08_9.2", "w.cpp"), "int  w;\n")
        write(os.path.join(src, "1999-01_9.1", "w.cpp"), "int w;\n")
        write(os.path.join(src, "1999-08_9.2", "gone.h"), "int gone;\n")
        cfg = NS(versions=src, root=top)
        old, new = vdiff.resolve(src, "9.1"), vdiff.resolve(src, "1999-08_9.2")
        rep = lambda **k: (lambda b: (vdiff.report(cfg, old, new, out=b, **k), b.getvalue())[1])(io.StringIO())
        text = rep()
        check(old == "1999-01_9.1" and "   h();" not in text.replace("+   h();", "") and "+   h();" in text
              and "\n-\n" not in text and "0x0040" not in text,
              "versions: the line the child dropped is the one change; its pad and the markers are not shown")
        check(" m.cpp" not in text and "1 more differ only in what is left out" in text,
              "versions: a file differing only in a marker and a blank line is not listed, and is counted apart")
        check("A  gone.h" in text and "M  w.cpp" in text and "lines +3 -1" in text,
              "versions: a file the older version removes is added; a whitespace change is shown by default")
        check("M  w.cpp" not in rep(ws=True), "versions -w: a whitespace-only change is left out")
        full = rep(everything=True)
        check("M  m.cpp" in full and "-//@ 0x00402000" in full and "\n-\n" in full,
              "versions --all: the markers and the pad are shown")
        names = io.StringIO()
        vdiff.report(cfg, old, new, names=True, out=names)
        check(names.getvalue().split() == ["f.cpp", "gone.h", "w.cpp"], "versions --names: the paths alone (%s)" % names.getvalue().split())
        try:
            vdiff.resolve(src, "9")
            check(False, "versions: an ambiguous name is refused")
        except SystemExit as e:
            check("names 2 versions" in str(e), "versions: an ambiguous name is refused (%s)" % e)
        t = io.StringIO()
        write(os.path.join(top, "ssm.json"), json.dumps({"version": "1999-01_9.1", "builds": {"n": {"version": "1999-08_9.2"}}}))
        vdiff.tree(NS(versions=src, root=top, path=os.path.join(top, "ssm.json"), mounts={}), t)
        check(re.search(r"^1999-08_9.2 +- +4 +0 +n; default$", t.getvalue(), re.M)
              and re.search(r"^  1999-01_9.1 +1999-08_9.2 +3 +1 +default$", t.getvalue(), re.M),
              "versions: the tree, each version's files, removals and builds:\n%s" % t.getvalue())
    finally:
        shutil.rmtree(top, ignore_errors=True)
    # the committed diffs are the sources' today
    d = tempfile.mkdtemp(prefix="test-vdiff-ref-", dir=config.scratch_root() if os.path.isdir(config.scratch_root()) else None)
    try:
        vdiff.write(real, d, out=io.StringIO())
        ref = os.path.join(ROOT, "reference", "versions")
        have = sorted(n for n in os.listdir(ref) if n.endswith(".diff"))
        want = sorted(os.listdir(d))
        stale = [n for n in want if n not in have or open(os.path.join(ref, n), "rb").read() != open(os.path.join(d, n), "rb").read()]
        check(have == want and not stale and len(want) >= 2,
              "reference/versions: %d diffs, each what `bin/ssm versions --write reference/versions` writes today "
              "(stale: %s; extra: %s)" % (len(want), stale, sorted(set(have) - set(want))))
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main():
    real = config.Config(os.environ.get("SSM_CONFIG") or os.path.join(ROOT, "ssm.json"))
    top = tempfile.mkdtemp(prefix="test-versions-", dir=config.scratch_root() if os.path.isdir(config.scratch_root()) else None)
    try:
        src = tree(top)
        cfg = make_cfg(top, "child", real)
        view = cfg.view
        check(cfg.chain == [os.path.join(src, "child"), os.path.join(src, "base")], "chain: child, then base")
        link = lambda rel: os.readlink(os.path.join(view, rel)) if os.path.islink(os.path.join(view, rel)) else None
        check(link("lib/code/x.h") == os.path.join(src, "child", "lib", "code", "x.h"), "x.h: the child's copy")
        check(link("lib/code/a.cpp") == os.path.join(src, "base", "lib", "code", "a.cpp"), "a.cpp: the base's (the child has none)")
        check(link("lib/code/P.CPP") == os.path.join(src, "child", "lib", "code", "p.cpp")
              and not os.path.lexists(os.path.join(view, "lib/code/p.cpp")),
              "P.CPP: the child's p.cpp under the base's spelling (the module keeps its name)")
        check(not os.path.lexists(os.path.join(view, "lib/inc/gone.h")) and link("lib/inc/kept.h"),
              "the child's manifest removes gone.h; kept.h stays")
        check(not os.path.lexists(os.path.join(view, "version.json")), "no manifest in the view")
        check(not os.path.lexists(os.path.join(view, "lib", "old")),
              "the child's manifest removes the directory lib/old: nothing under it is in the view")
        # the mount
        t_real = os.path.join(src, "tools", "T", "code", "t.cpp")
        t_view = os.path.join(view, "tools", "T", "code", "t.cpp")
        check(link("tools/T/code/t.cpp") == t_real, "the mount: tools/T/code/t.cpp in the view is src/tools's")
        check(versions.names(src) == ["base", "child"], "the mount is no version: %s" % versions.names(src))
        check(t_view not in cfg.sources() and os.path.join(view, "lib", "code", "a.cpp") in cfg.sources(),
              "a build that walks the tree does not compile the mount")
        listed = make_cfg(top, "child", real, sources=["tools/T/code/t.cpp", "lib/code/a.cpp"])
        check(listed.sources() == [os.path.join(listed.view, "tools", "T", "code", "t.cpp"),
                                   os.path.join(listed.view, "lib", "code", "a.cpp")],
              "a build whose sources name a mount's file compiles it, in the list's order")
        from ssm import scan as scanmod
        objs = [listed.obj_for(p) for p in listed.sources()]
        for p in objs:
            write(p, "")
        check(scanmod.collect(objs, True) == objs and scanmod.collect(objs) == sorted(objs),
              "a list build's objects are judged in the list's order (collect keep_order), others by path")
        check(cfg.real(t_view) == t_real
              and cfg.real(os.path.join(view, "tools", "T", "code", "new.cpp")) == os.path.join(src, "tools", "T", "code", "new.cpp"),
              "cfg.real: a mount's view path is its file (a new one: in the mount)")
        q, why = versions.locate(cfg, t_real)
        check(why is None and q == t_view, "locate: the mount's file is the view's")
        check(versions.moved(cfg, os.path.join(src, "lib", "Tools", "T", "code", "t.cpp")) == (t_view, t_real)
              and versions.moved(cfg, os.path.join(src, "base", "lib", "Tools", "T", "code", "t.cpp")) == (t_view, t_real)
              and versions.moved(cfg, os.path.join(src, "lib", "code", "a.cpp")) is None,
              "moved: the old place (src/lib/Tools/.., src/base/lib/Tools/..) is the mount's file")
        base_view = make_cfg(top, "base", real).view
        check(os.readlink(os.path.join(base_view, "tools", "T", "code", "t.cpp")) == t_real,
              "the mount is in the base's view too")
        # a version as a mount (`darkstar`: the engine's assembler sources in every build's view): in the view
        # of a build of another chain, and not given to a build whose chain holds it (its files are its top)
        vm = {"tools": {"dir": "src/tools", "was": "lib/Tools"}, "basetree": {"dir": "src/base"}}
        own = make_cfg(top, "child", real, mounts=vm)
        check("basetree" not in own.mounts and not os.path.lexists(os.path.join(own.view, "basetree")),
              "a mount that is one of the build's versions is not mounted (%s)" % sorted(own.mounts))
        write(os.path.join(src, "other", "version.json"), '{"parent": null, "removed": []}\n')
        write(os.path.join(src, "other", "olib", "code", "o.cpp"), "int o() { return 5; }\n")
        other = make_cfg(top, "other", real, mounts=vm)
        a_base = os.path.join(src, "base", "lib", "code", "a.cpp")
        check("basetree" in other.mounts
              and os.readlink(os.path.join(other.view, "basetree", "lib", "code", "a.cpp")) == a_base
              and not os.path.lexists(os.path.join(other.view, "basetree", "version.json"))
              and os.path.join(other.view, "basetree", "lib", "code", "a.cpp") not in other.sources(),
              "a version mounted in another chain's view: its files linked, its manifest not, its sources not compiled")
        shutil.rmtree(os.path.join(src, "other"))
        clash = subprocess.run([sys.executable, "-c", "from ssm import versions; import sys; "
                                "versions.merged([sys.argv[1]], {'lib': sys.argv[2]})", os.path.join(src, "base"),
                                os.path.join(src, "tools")], cwd=ROOT, capture_output=True, text=True)
        check(clash.returncode != 0 and "mount lib" in clash.stderr,
              "a mount with the name of a version's directory is refused")
        # a version's own copy of a mount's file (the demo's darkstar/Dgfx/code/b_blit.asm) replaces it
        own_t = os.path.join(top, "ov", "tools", "T", "code", "t.cpp")
        write(own_t, "int t() { return 9; }\n")
        ov = versions.merged([os.path.join(top, "ov"), os.path.join(src, "base")], {"tools": os.path.join(src, "tools")})
        check(ov.get(os.path.join("tools", "T", "code", "t.cpp")) == own_t
              and ov.get(os.path.join("lib", "code", "a.cpp")) == a_base,
              "a version's copy of a mount's file replaces the mount's, the rest as before")
        write(os.path.join(top, "ov", "tools", "T", "code", "new.cpp"), "int n;\n")
        stray = subprocess.run([sys.executable, "-c", "from ssm import versions; import sys; "
                                "versions.merged([sys.argv[1]], {'tools': sys.argv[2]})", os.path.join(top, "ov"),
                                os.path.join(src, "tools")], cwd=ROOT, capture_output=True, text=True)
        check(stray.returncode != 0 and "mount tools" in stray.stderr,
              "a version's file under a mount's name that the mount does not have is refused")
        shutil.rmtree(os.path.join(top, "ov"))
        from ssm import msvc
        ms = make_cfg(top, "child", real, msvc={"drive": {"letter": "D", "root": "lib", "as": "darkstar",
                                                          "mount": {"Tools": "tools"}}})
        check(msvc.win(ms, os.path.join(ms.view, "tools", "T", "code", "t.cpp")) == "D:\\darkstar\\Tools\\T\\code\\t.cpp"
              and msvc.win(ms, os.path.join(ms.view, "lib", "inc")) == "D:\\darkstar\\inc"
              and msvc._host_dir(ms, ms.view, "d:\\darkstar\\Tools\\T\\code") == os.path.join(ms.view, "tools", "T", "code"),
              "msvc's drive: D:\\darkstar\\Tools is the mount, D:\\darkstar the drive's root")
        top_ms = make_cfg(top, "child", real, msvc={"drive": {"letter": "D", "root": "", "as": "darkstar",
                                                              "mount": {"Tools": "tools"}}})
        check(msvc.win(top_ms, os.path.join(top_ms.view, "lib", "inc")) == "D:\\darkstar\\lib\\inc"
              and msvc.win(top_ms, os.path.join(top_ms.view, "tools", "T", "code", "t.cpp")) == "D:\\darkstar\\Tools\\T\\code\\t.cpp"
              and msvc._host_dir(top_ms, top_ms.view, "d:\\darkstar\\lib\\inc") == os.path.join(top_ms.view, "lib", "inc"),
              "msvc's drive with root \"\": D:\\darkstar is the view itself (a tree whose libraries sit at its top)")
        named = make_cfg(top, "child", real, libs=["src/lib/x.lib", "src/base/lib/x.lib"])
        check(named.libs == [os.path.join(named.view, "lib", "x.lib"), os.path.join(src, "base", "lib", "x.lib")],
              "libs: a path under src is read in the view, one naming a version directory is that file itself")
        check(cfg.src == view and cfg.include == [os.path.join(view, "lib", "inc")]
              and cfg.libs == [os.path.join(view, "lib", "x.lib")]
              and cfg.after == {os.path.join(view, "lib/code/a.cpp"): os.path.join(view, "lib/code/P.CPP")},
              "src, include, libs, after read in the view")
        check(json.loads(json.dumps([bcc._root_rel(cfg, d) for d in cfg.include])) == ["src/lib/inc"],
              "the recipe names include directories as the checkout does: src/lib/inc")
        check(cfg.real(os.path.join(view, "lib/code/x.h")) == os.path.join(src, "child", "lib", "code", "x.h")
              and cfg.real(os.path.join(view, "lib/code/new.cpp")) == os.path.join(src, "child", "lib", "code", "new.cpp"),
              "cfg.real: a view path is the version's file (a new one: in the build's own version)")
        q, why = versions.locate(cfg, os.path.join(src, "base", "lib", "code", "x.h"))
        check(q is None and why and "child" + os.sep + "lib" + os.sep + "code" + os.sep + "x.h" in why,
              "locate refuses the base's x.h for the child build, naming the child's: %s" % why)
        q, why = versions.locate(cfg, os.path.join(src, "child", "lib", "code", "x.h"))
        check(why is None and q == os.path.join(view, "lib", "code", "x.h"), "locate: the child's x.h is the view's")
        q, why = versions.locate(cfg, os.path.join(src, "base", "lib", "code", "a.cpp"))
        check(why is None and q == os.path.join(view, "lib", "code", "a.cpp"), "locate: the base's a.cpp is the view's")
        # a write through the view writes the version's file
        with open(os.path.join(view, "lib", "inc", "kept.h"), "w") as f:
            f.write("// kept\n")
        with open(os.path.join(src, "base", "lib", "inc", "kept.h")) as f:
            check(f.read() == "// kept\n", "writing through the view writes the version's file")
        # what changes on disk shows at the next sync
        os.unlink(os.path.join(src, "child", "lib", "code", "x.h"))
        write(os.path.join(view, "lib", "inc", "stray.h"), "\n")
        stray = subprocess.run([sys.executable, "-c", "from ssm import versions; import sys; "
                                "versions.sync(sys.argv[1], sys.argv[2:])", view, os.path.join(src, "child"),
                                os.path.join(src, "base")], cwd=ROOT, capture_output=True, text=True)
        check(link("lib/code/x.h") == os.path.join(src, "base", "lib", "code", "x.h"),
              "the child's x.h deleted: the view's x.h is the base's again")
        check(not os.path.lexists(os.path.join(view, "lib", "inc", "stray.h")) and "stray" in stray.stderr,
              "a regular file in the view is moved aside, with a warning")
        write(os.path.join(src, "child", "lib", "code", "x.h"), "#define X_VALUE 0x7654321\n")
        cfg.sync_view()
        # the compile: a quoted include beside a base file finds the child's header
        got = {}
        for version in ("child", "base"):
            c = make_cfg(top, version, real) if version != "child" else cfg
            c.after = {}
            p = bcc.prefix_up(c, 0)
            try:
                obj, log, _ = bcc.compile_one(c, os.path.join(c.view, "lib", "code", "a.cpp"), p)
            finally:
                subprocess.run(["wineserver", "-k"], env=bcc._env(p), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            got[version] = value_in(obj) if obj else log
        check(got["child"] == {0x7654321}, "compiled for child, a.cpp's \"x.h\" is the child's: %s" % got["child"])
        check(got["base"] == {0x1234567}, "compiled for base, it is the base's: %s" % got["base"])
        # a mount's file: run in its library directory, named code\t.cpp
        check(cfg.libdir(t_view) == os.path.join(view, "tools", "T"), "the mount's file's library directory: tools/T")
        p = bcc.prefix_up(cfg, 0)
        try:
            obj, log, _ = bcc.compile_one(cfg, t_view, p)
        finally:
            subprocess.run(["wineserver", "-k"], env=bcc._env(p), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        data = b"".join(s.data for s in omf.load(obj)[0].sections) if obj else b""
        check(b"code\\t.cpp\0" in data, "the mount's file compiles as code\\t.cpp: %s" % (log if not obj else data[:40]))
        test_studio(top, src, real)
    finally:
        shutil.rmtree(top, ignore_errors=True)
    test_vdiff(real)
    print("%d failed" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
