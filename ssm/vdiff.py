"""`ssm versions`: the versions of the sources (README.md, "Versions"), and what changed from one to another.

    ssm versions                           the versions as a tree: parent, files of its own, removals, builds
    ssm versions A B [PATH ..]             what changed from version A to version B: a summary, then a unified diff
    ssm versions A B --stat | --names      the summary alone, or the paths alone
    ssm versions --write DIR               one file per dated parent and child, older first (reference/versions/)

A and B are compared as their MERGED trees (`versions.merged`: the version's own files over its parent's, and so
on, less what a version removes), so any two versions can be compared, not only a parent and its child; the
mounts (`src/tools`) are in no version and are not compared.  A name may be given whole (`1999-06_1.003`) or by
a part that names one version only (`1.003`).

What is left out unless `--all` is given, because it is the tree's bookkeeping and not the studio's text:
- blank lines: where a version dropped lines above an `AssertISV` or a `__LINE__`, blank lines stand in their
  place so the line keeps its number (the pads; HANDOFF.md, "the sources as versions"), and a diff of the text
  would show each as a removed or added line.  Blank lines are taken out of both sides before the comparison,
  so a pad shows nothing and the lines it stands for show as what they are; line numbers in the hunks are
  the files' own;
- the address markers, lines of their own that read `//@ 0xVA`, `//@1004 0xVA` or `//@WRITTEN 0xVA ..`: they
  say where a function sits in one original, which the studio never wrote; a file whose only differences are
  marker lines is not listed, and marker lines are in no count.
`-w` also leaves out differences of whitespace inside a line (the lines are compared with their whitespace
removed, as `diff -w`); the default shows them.  The output is deterministic: files in the order of their paths,
the comparison `difflib`'s with no heuristic junk."""
import difflib
import fnmatch
import json
import os
import re

from . import versions

MARKER = re.compile(r"^\s*//\s*@\w*\s+0x[0-9a-fA-F]{8}\b")
CONTEXT = 3


def resolve(root, name):
    """A version's directory name from a whole name or an unambiguous part of one."""
    names = versions.names(root)
    if name in names:
        return name
    hits = [n for n in names if name.lower() in n.lower()]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        raise SystemExit("ssm versions: no version %r (the versions: %s)" % (name, ", ".join(names)))
    raise SystemExit("ssm versions: %r names %d versions: %s" % (name, len(hits), ", ".join(hits)))


def build_versions(cfg):
    """{build name ("default" for the build with no --build): the version it compiles}, from ssm.json and the
    local file as Config read them (a build with no `version` of its own takes the top level's)."""
    with open(cfg.path) as f:
        c = json.load(f)
    top = c.get("version")
    out = {"default": top}
    for name, b in sorted((c.get("builds") or {}).items()):
        out[name] = b.get("version", top)
    return out


def tree(cfg, out):
    root = cfg.versions
    names = versions.names(root)
    info = {}
    for n in names:
        m = versions.manifest(os.path.join(root, n))
        info[n] = (m.get("parent"), len(versions._files(os.path.join(root, n))), len(m.get("removed") or []))
    builds = build_versions(cfg)
    own, through = {n: [] for n in names}, {n: [] for n in names}
    for b, v in builds.items():
        if not v:
            continue
        for k, d in enumerate(versions.chain(root, v)):
            (own if k == 0 else through)[os.path.basename(d)].append(b)
    kids = {n: sorted(k for k in names if info[k][0] == n) for n in names}
    rows = []

    def walk(n, depth):
        rows.append((depth, n))
        for k in kids[n]:
            walk(k, depth + 1)
    for n in names:
        if not info[n][0] or info[n][0] not in info:
            walk(n, 0)
    w = max(len("version"), max((2 * d + len(n) for d, n in rows), default=0))
    print("%-*s  %-16s %6s %8s  %s" % (w, "version", "parent", "files", "removed",
                                       "builds that compile it (naming it; through a child)"), file=out)
    for d, n in rows:
        parent, nf, nr = info[n]
        b = ", ".join(own[n]) or "-"
        if through[n]:
            b += "; " + ", ".join(through[n])
        print("%-*s  %-16s %6d %8d  %s" % (w, "  " * d + n, parent or "-", nf, nr, b), file=out)
    for name, d in sorted((getattr(cfg, "mounts", None) or {}).items()):
        if os.path.isfile(os.path.join(d, versions.MANIFEST)):
            print("mount %s/: %s, the version %s, in the view of every build whose versions do not hold it" % (
                name, os.path.relpath(d, cfg.root), os.path.basename(d)), file=out)
        else:
            print("mount %s/: %s, in every build's view, in no version (not compared)" % (
                name, os.path.relpath(d, cfg.root)), file=out)


def _read(p):
    with open(p, "rb") as f:
        b = f.read()
    if b"\0" in b:
        return None, b
    return b.decode("latin-1").splitlines(), b


def _keep(lines, everything):
    """[(line number, text)] of the lines compared: all of them, or none blank and no address marker."""
    if lines is None:
        return None
    return [(k + 1, t) for k, t in enumerate(lines)
            if everything or (t.strip() and not MARKER.match(t))]


def _key(t, ws):
    return "".join(t.split()) if ws else t


def compare(root, a, b, paths=(), everything=False, ws=False):
    """[(path, status, a's real file, b's real file, opcodes or None, a's kept lines, b's kept lines)] for the
    files that differ, in path order; status M (changed), A (added), D (removed), B (binary, changed).  And the
    number of files whose only differences were left out (blank lines, markers, whitespace)."""
    ca, cb = versions.chain(root, a), versions.chain(root, b)
    ma = versions.merged(ca)
    mb = versions.merged(cb)
    # A version's copy of a mounted version's file (the demo's `darkstar/Dgfx/code/b_blit.asm`) is compared with
    # the file it replaces: on the side that has no copy, the mounted version's own.
    tops = set(versions.names(root))
    for mine, theirs, chain in ((ma, mb, ca), (mb, ma, cb)):
        held = {os.path.basename(d) for d in chain}
        have = {k.lower() for k in mine}
        for rel in list(theirs):
            top, _, rest = rel.partition(os.sep)
            if rel.lower() not in have and rest and top in tops and top not in held:
                p = os.path.join(root, top, rest)
                if os.path.isfile(p):
                    mine[rel] = p
    la = {k.lower(): k for k in ma}
    lb = {k.lower(): k for k in mb}
    keys = sorted(set(la) | set(lb), key=lambda k: ((lb.get(k) or la.get(k)).replace(os.sep, "/"), k))

    def wanted(rel):
        rel = rel.replace(os.sep, "/")
        for p in paths:
            p = p.replace(os.sep, "/").rstrip("/")
            if any(ch in p for ch in "*?["):
                if fnmatch.fnmatch(rel.lower(), p.lower()) or fnmatch.fnmatch(rel.lower(), p.lower() + "/*"):
                    return True
            elif rel.lower() == p.lower() or rel.lower().startswith(p.lower() + "/"):
                return True
        return not paths
    out, hidden = [], 0
    for k in keys:
        rel = lb.get(k) or la.get(k)
        if not wanted(rel):
            continue
        pa = ma[la[k]] if k in la else None
        pb = mb[lb[k]] if k in lb else None
        if pa and pb and os.path.realpath(pa) == os.path.realpath(pb):
            continue
        ta, ba = _read(pa) if pa else (None, None)
        tb, bb = _read(pb) if pb else (None, None)
        if pa and pb and ba == bb:
            continue
        if (pa and ta is None) or (pb and tb is None):
            out.append((rel, "B" if pa and pb else ("A" if pb else "D"), pa, pb, None, [], []))
            continue
        ka, kb = _keep(ta, everything) or [], _keep(tb, everything) or []
        sm = difflib.SequenceMatcher(None, [_key(t, ws) for _, t in ka], [_key(t, ws) for _, t in kb], autojunk=False)
        ops = sm.get_opcodes()
        if pa and pb and all(op == "equal" for op, *_ in ops):
            hidden += 1
            continue
        if not pa and not kb or not pb and not ka:
            hidden += 1                                   # a file of blank lines and markers alone
            continue
        out.append((rel, "M" if pa and pb else ("A" if pb else "D"), pa, pb, ops, ka, kb))
    return out, hidden


def _counts(ops):
    add = sum(j2 - j1 for op, i1, i2, j1, j2 in ops if op in ("insert", "replace"))
    rem = sum(i2 - i1 for op, i1, i2, j1, j2 in ops if op in ("delete", "replace"))
    return add, rem


def _src(cfg, p):
    return os.path.relpath(p, cfg.root).replace(os.sep, "/") if p else "/dev/null"


def _hunks(ops, ka, kb, n):
    """Unified hunks over the kept lines: [(header, [lines])]."""
    sm = difflib.SequenceMatcher(None, [], [])
    sm.get_opcodes = lambda: ops
    out = []
    for group in sm.get_grouped_opcodes(n):
        i1, i2, j1, j2 = group[0][1], group[-1][2], group[0][3], group[-1][4]

        def span(kept, lo, hi):
            if hi > lo:
                return "%d,%d" % (kept[lo][0], hi - lo)
            return "%d,0" % (kept[lo - 1][0] if lo else 0)
        body = []
        for op, a1, a2, b1, b2 in group:
            if op == "equal":
                body += [" " + t for _, t in kb[b1:b2]]
                continue
            body += ["-" + t for _, t in ka[a1:a2]]
            body += ["+" + t for _, t in kb[b1:b2]]
        out.append(("@@ -%s +%s @@" % (span(ka, i1, i2), span(kb, j1, j2)), body))
    return out


def report(cfg, a, b, paths=(), stat=False, names=False, everything=False, ws=False, context=CONTEXT, out=None):
    root = cfg.versions
    files, hidden = compare(root, a, b, paths, everything, ws)
    if names:
        for rel, *_ in files:
            print(rel.replace(os.sep, "/"), file=out)
        return files
    left = [] if everything else ["blank lines", "address-marker lines"]
    if ws:
        left.append("whitespace inside a line")
    print("%s -> %s%s%s" % (a, b, " (%s left out; --all shows them)" % ", ".join(left) if left else " (every line)",
                            ", restricted to %s" % " ".join(paths) if paths else ""), file=out)
    tot_a = tot_r = 0
    kinds = {"M": 0, "A": 0, "D": 0, "B": 0}
    width = max([len(r) for r, *_ in files] + [20])
    for rel, st, pa, pb, ops, ka, kb in files:
        kinds[st] += 1
        if ops is None:
            print("  %s  %-*s  binary" % (st, width, rel.replace(os.sep, "/")), file=out)
            continue
        ad, rm = _counts(ops)
        tot_a, tot_r = tot_a + ad, tot_r + rm
        print("  %s  %-*s  %s" % (st, width, rel.replace(os.sep, "/"),
                                   " ".join(x for x in ("+%d" % ad if ad else "", "-%d" % rm if rm else "") if x)),
              file=out)
    print("%d files differ: %d changed, %d added, %d removed%s; lines +%d -%d%s" % (
        len(files), kinds["M"] + kinds["B"], kinds["A"], kinds["D"],
        " (%d binary)" % kinds["B"] if kinds["B"] else "", tot_a, tot_r,
        "; %d more differ only in what is left out" % hidden if hidden else ""), file=out)
    if stat:
        return files
    for rel, st, pa, pb, ops, ka, kb in files:
        r = rel.replace(os.sep, "/")
        print("", file=out)
        print("--- %s\t%s" % ("%s/%s" % (a, r) if pa else "/dev/null", _src(cfg, pa)), file=out)
        print("+++ %s\t%s" % ("%s/%s" % (b, r) if pb else "/dev/null", _src(cfg, pb)), file=out)
        if ops is None:
            print("Binary files differ", file=out)
            continue
        for head, body in _hunks(ops, ka, kb, context):
            print(head, file=out)
            for line in body:
                print(line, file=out)
    return files


def pairs(root):
    """[(older, newer)] for each version with a parent, by the dates their names begin with (a version whose
    name has no date, `darkstar`, sorts after the dated ones).  Of two of the same month the child is the older:
    a version hangs off the next newer one (`1999-02_remapart`, the engine RemapArt links, off `1999-02_1.000`)."""
    out = []
    for n in versions.names(root):
        p = versions.manifest(os.path.join(root, n)).get("parent")
        if p:
            out.append((n, p) if n[:8] == p[:8] else tuple(sorted((n, p))))
    return sorted(out)


def diff_name(older, newer):
    return "%s..%s.diff" % (older, newer)


def write(cfg, d, out=None):
    """One file per parent and child (`pairs`), the default report (summary and diff), into d; files of the
    same form there that no pair gives are removed.  -> [paths written]."""
    import io
    os.makedirs(d, exist_ok=True)
    done = []
    for older, newer in pairs(cfg.versions):
        buf = io.StringIO()
        report(cfg, older, newer, out=buf)
        p = os.path.join(d, diff_name(older, newer))
        with open(p, "w", encoding="latin-1", newline="\n") as f:
            f.write(buf.getvalue())
        done.append(p)
        print("wrote %s (%d bytes)" % (os.path.relpath(p, cfg.root), len(buf.getvalue().encode("latin-1"))), file=out)
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        if n.endswith(".diff") and p not in done:
            os.unlink(p)
            print("removed %s (no such pair)" % os.path.relpath(p, cfg.root), file=out)
    return done


def cmd(cfg, a):
    if not cfg.versions:
        print("ssm versions: this configuration has no versions directory")
        return 2
    if a.write:
        write(cfg, a.write)
        return 0
    if not a.a:
        tree(cfg, None)
        return 0
    if not a.b:
        print("ssm versions: give two versions, A and B (`ssm versions` lists them)")
        return 2
    report(cfg, resolve(cfg.versions, a.a), resolve(cfg.versions, a.b), a.paths, stat=a.stat, names=a.names,
           everything=a.all, ws=a.ignore_whitespace, context=a.unified)
    return 0
