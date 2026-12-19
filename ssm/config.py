"""Project configuration: one JSON file, found by walking up from the current directory."""
import hashlib
import json
import os

DEFAULT = "ssm.json"
# SSM_CONFIG names the config to read instead (scripts/ssm_config.py writes one per variant with this
# machine's paths); SSM_BUILD which build is the target (a key of ssm.json's `builds`; `ssm --build NAME`
# sets it): unset, the default build.  A path in the config may start with `~`; `${SSM_BC}` in one names
# the build's compiler tree (`bc`, or the tree its `compiler` key names).


def scratch_root():
    """The directory every checkout's scratch sits under, unless the config gives `work`."""
    return "/dev/shm/ssm-%d" % os.getuid()


class Config:
    def __init__(self, path=None):
        path = path or os.environ.get("SSM_CONFIG") or self._find()
        self.path = os.path.abspath(path)
        self.root = os.path.dirname(self.path)
        with open(self.path) as f:
            c = json.load(f)
        # A build is another original measured from the same sources (`"builds": {"1004": {..}}`, chosen by
        # `ssm --build 1004` or SSM_BUILD): its keys replace the config's (`exe` is the
        # build's own original, under reference/exe; `version` the sources' version it compiles), `flags+` is
        # appended to `flags` (-DSTARSIEGE_DYNAMIX), `order` names its link order.  Everything written per original is the
        # build's own: its state directory, its function starts, its link order, its scratch (below), and
        # its address markers in the sources, `//@1004 0xVA` (match.mark_for).  With no build chosen nothing
        # changes: the default build's markers are `//@ 0xVA`.
        self.build = os.environ.get("SSM_BUILD") or None
        if self.build:
            builds = c.get("builds", {})
            if self.build not in builds:
                raise SystemExit("ssm: no build %r in %s (builds: %s)" % (
                    self.build, os.path.basename(self.path), ", ".join(sorted(builds)) or "none"))
            b = dict(builds[self.build])
            more = b.pop("flags+", "")
            c.update(b)
            if more:
                c["flags"] = c["flags"] + " " + more
        # A build compiled and linked by another Borland tree names it: `"compiler": "bcb3"` takes `bc` from
        # the config's key `bcb3` (ssm.json's placeholder; the machine's path in the config
        # scripts/ssm_config.py writes), so the machine's path stays out of the tracked file as `bc`'s does.  Everything that follows `bc` follows
        # it: the tree mapped as C:\BC5 in the private prefixes, `${SSM_BC}` in `libs`, the object cache's
        # recipe, import32.lib, the startup object, the linker.
        self.compiler = c.get("compiler") or None
        if self.compiler:
            v = c.get(self.compiler)
            if not v or v.startswith("/path/to"):
                raise SystemExit("ssm: build %r names compiler %r: set `%s` in the config "
                                 "(scripts/ssm_config.py --%s DIR)" % (self.build, self.compiler, self.compiler,
                                                                        self.compiler))
            # the assembler is not the compiler's: Turbo Assembler stays where `tasm` (or BC5's tree) says
            # (C++Builder 3 has no TASM32; mpMerger's vector.asm is assembled as the game's .asm sources are)
            if not c.get("tasm") and c.get("bc"):
                c["tasm"] = os.path.join(os.path.dirname(os.path.expanduser(c["bc"])), "TASM")
            c["bc"] = v
        self.raw = c
        x = lambda p: os.path.normpath(os.path.join(self.root, os.path.expanduser(p.replace("${SSM_BC}", c["bc"]))))
        # scratch is per checkout: two worktrees of this repository must not share objects or wine prefixes
        suffix = "-" + self.build if self.build else ""        # a build's objects, prefixes and link are its own
        tag = hashlib.sha1(self.root.encode()).hexdigest()[:8] + suffix
        # a `work` the config gives names the default build's; another build's is `<work>-<build>`
        self.work = os.path.expanduser(
            c["work"].rstrip("/") + suffix if c.get("work") else os.path.join(scratch_root(), tag))
        # The sources' versions (ssm/versions.py): `versions` is the directory of version directories, `version`
        # the build's (a build's own key replaces the config's).  The build compiles from a merged view in its
        # scratch, `<work>/view`, a link per file to the nearest version's copy; every path under `versions`
        # that the config names (src, include, after, libs) is read in the view.  Without `version` the
        # sources are `src` itself, as before.
        from . import versions
        # `mounts` (versions.py): directories outside the versions, each in every build's view under its name
        # (`tools/`: the studio's tools' own files, src/tools); `was` is where they were under the versions.
        self.versions, self.version, self.chain, self.view = None, c.get("version") or None, [], None
        self.mounts, self.moved = {}, {}
        if self.version:
            self.versions = x(c.get("versions", "src"))
            self.chain = versions.chain(self.versions, self.version)
            self.view = os.path.join(self.work, "view")
            # a mount that is one of the build's own versions (`darkstar`, the engine's Tribes branch, whose
            # assembler sources every build links) is in the view already: not mounted again
            self.mounts = {n: d for n, d in versions.mounts_of(c, x).items() if d not in self.chain}
            self.moved = versions.moved_of(c)
            versions.sync(self.view, self.chain, mounts=self.mounts)

        # A path under the versions directory is read in the view (`src/engine/Dgfx/lib/x.lib`), except one
        # that names a version directory itself (`src/1999-08_1.004/engine/Dgfx/lib/rbgfxio.lib`): that is the
        # file as it is, so a build of another tree (src/darkstar) can link a prebuilt library the game's
        # version holds without a copy of it in its own.
        vnames = set(versions.names(self.versions)) if self.view else set()

        def vx(p):
            q = x(p)
            if self.view and (q == self.versions or q.startswith(self.versions + os.sep)):
                if q == self.versions:
                    return self.view
                rel = os.path.relpath(q, self.versions)
                if rel.split(os.sep, 1)[0] in vnames:
                    return q
                return os.path.join(self.view, rel)
            return q
        self.exe = x(c["exe"])
        self.src = vx(c["src"])
        self.include = [vx(os.path.join(c["src"], d)) for d in c["include"]]
        self.flags = c["flags"].split()
        # "file_flags": {FILE: "FLAGS"} (paths under src): flags for those files only, after `flags`.  A
        # build variant that one file tells apart (-DSTARSIEGE_DYNAMIX) then shares every other object.
        self.file_flags = {vx(os.path.join(c["src"], k)): v.split() for k, v in c.get("file_flags", {}).items()}
        # `cflags`: the flags of a build's C files (BORLAND.MAK's CCFLAGS: a studio library of C, zlib, libpng);
        # with it, the `.c` files its link order names are compiled too, by bcc32 as C
        self.cflags = c["cflags"].split() if c.get("cflags") else None
        from . import match
        match.DEFINES = dict((f[2:].split("=", 1) + ["1"])[:2] for f in self.flags if f.startswith(("-D", "/D")))   # which `#if` branch a `#line` pin sits in
        self.bc = x(c["bc"])
        from . import pe
        self.wine_template = x(c["wine_template"])
        from .bcc import _real
        self.libs = [_real(vx(p)) for p in c.get("libs", [])]     # as the file system spells it (BCB3/LIB/CW32MT.LIB)
        # the names imports are called by: import32.lib's, and those of a build's import library
        # (cw32mti.lib, the runtime DLL's); the other libraries have no IMPDEF records and add none
        pe.IMPORT_LIBS = [self.tree("LIB", "import32.lib")] + [
            p for p in self.libs if p.lower().endswith(".lib")]
        if (c.get("toolchain") or "").lower() == "msvc":
            # Microsoft's import libraries name the imports (their own `libs`; no import32.lib), and the C
            # runtime's absolute symbols are fixed bytes in the objects that name them (coff.ABSOLUTE_LIBS)
            from . import coff
            pe.IMPORT_LIBS = [p for p in self.libs if p.lower().endswith(".lib")]
            coff.ABSOLUTE_LIBS = list(pe.IMPORT_LIBS)
        self.exclude = c.get("exclude", [])
        # "after": {FILE: PRED} (paths under src): FILE is compiled in one bcc32 run after PRED (bcc.chain)
        self.after = {vx(os.path.join(c["src"], k)): vx(os.path.join(c["src"], v))
                      for k, v in c.get("after", {}).items()}
        self.state = x(c.get("state", "state"))
        self.functions = x(c["functions"]) if c.get("functions") else None     # original function starts, one per line
        self.kuna = x(c["kuna"]) if c.get("kuna") else None   # `kuna signatures`, for --flow only
        # MASM 6.11d (`BIN/ML.EXE`), for a Microsoft build's assembly sources (msvc.py), mapped as C:\MASM611
        self.masm = x(c["masm"]) if c.get("masm") and not c["masm"].startswith("/path/to") else None
        self.order = x(c.get("order", "link.order"))           # the original's module order, for `ssm link`
        from . import match
        match.mark_for(self.build)
        self.obj = os.path.join(self.work, "obj")
        self.donor = None                         # (root, scratch) of the main checkout, when this is a worktree of it
        if not c.get("work"):
            main = self._main_checkout()
            if main and main != self.root:
                self.donor = (main, os.path.join(scratch_root(), hashlib.sha1(main.encode()).hexdigest()[:8] + suffix))

    def real(self, p):
        """The file a source path stands for: in a build of versions, the version's copy a path in the view
        links to (what git knows, what an editor should open); any other path as it is."""
        if not self.view:
            return os.path.abspath(p)
        from . import versions
        return versions.real(self.view, self.chain, p, self.mounts)

    def sync_view(self):
        """Bring the build's view up to date with the version directories again (a file added or removed
        since this process started)."""
        if self.view:
            from . import versions
            versions.sync(self.view, self.chain, force=True, mounts=self.mounts)

    def tree(self, *parts):
        """A file of the compiler tree (cfg.bc), found whatever its case: BC5's are lower case, the
        C++Builder 3 CD's upper (LIB/IMPORT32.LIB)."""
        from .bcc import _real
        return _real(os.path.join(self.bc, *parts))

    def _main_checkout(self):
        """The checkout whose .git directory this worktree hangs off, or None."""
        g = os.path.join(self.root, ".git")
        if not os.path.isfile(g):
            return None
        try:
            with open(g) as f:
                d = f.read().split("gitdir:", 1)[1].strip()          # <main>/.git/worktrees/<name>
        except (OSError, IndexError):
            return None
        d = os.path.normpath(os.path.join(self.root, d))
        k = d.find(os.sep + ".git" + os.sep)
        return d[:k] if k > 0 else None

    @staticmethod
    def _find():
        d = os.getcwd()
        while True:
            p = os.path.join(d, DEFAULT)
            if os.path.exists(p):
                return p
            if d == "/":
                raise SystemExit("ssm: no %s found here or above (or set SSM_CONFIG)" % DEFAULT)
            d = os.path.dirname(d)

    def libdir(self, source):
        """Directory bcc32 runs in for a source: its library directory, so __FILE__ is `code\\x.cpp`
        exactly as in the shipped image."""
        rel = os.path.relpath(source, self.src).split(os.sep)
        for k in range(len(rel) - 1, 0, -1):
            if rel[k - 1].lower() == "code":
                return os.path.join(self.src, *rel[:k - 1])
        return os.path.dirname(source)

    def linked_sources(self):
        """`"sources": "order"`: the module lines of the build's link order that are files under src (.cpp,
        .asm, .obj), or None.  A program that links a few of the engine's modules from its libraries (the
        volume tools) compiles and assembles those and no other, so nothing else is judged EXTRA.  A list
        (`"sources": ["tools/Matilda/code/x.cpp", ..]`, paths under src) names them where there is no
        link order to read (a Microsoft build: `ssm link` drives ilink32 only)."""
        if isinstance(self.raw.get("sources"), list):
            return {os.path.normcase(os.path.normpath(k)) for k in self.raw["sources"]}
        if self.raw.get("sources") != "order":
            return None
        keys = set()
        try:
            with open(self.order) as f:
                for line in f:
                    k = line.split("#", 1)[0].strip()
                    if k and ":" not in k:
                        keys.add(os.path.normcase(os.path.normpath(k)))
        except OSError:
            pass
        return keys

    def mounted(self, rel):
        """Whether a path relative to src is in a mount (versions.py: `tools/..`), which a build that walks the
        whole tree for its sources does not compile."""
        return bool(self.mounts) and self.src == self.view and rel.split(os.sep, 1)[0] in self.mounts

    def sources(self):
        only = self.linked_sources()
        if isinstance(self.raw.get("sources"), list):
            # a list is the build's order as well (it stands for a link order: which copy of an inline or
            # template instance is the first, `Resolver.kept`); its files, in the list's order
            out = []
            for k in self.raw["sources"]:
                p = os.path.join(self.src, *k.split("/"))
                if os.path.isfile(p) and not any(e in os.path.relpath(p, self.src) for e in self.exclude):
                    out.append(p)
            return out
        out = []
        for root, dirs, names in os.walk(self.src):
            dirs.sort()
            for n in sorted(names):
                if n.lower().endswith(".cpp") or (n.lower().endswith(".c") and self.cflags is not None
                                                   and only is not None):
                    p = os.path.join(root, n)
                    rel = os.path.relpath(p, self.src)
                    if only is not None and os.path.normcase(rel) not in only:
                        continue
                    if only is None and self.mounted(rel):
                        continue
                    if not any(e in rel for e in self.exclude):
                        out.append(p)
        return out

    def flags_for(self, source):
        """The compiler flags for one source: `flags`, then its `file_flags`."""
        return self.flags + self.own_flags(source)

    def own_flags(self, source):
        """A source's `file_flags` alone ([] for most)."""
        return self.file_flags.get(os.path.normpath(os.path.abspath(source)), []) if source else []

    def obj_for(self, source):
        rel = os.path.relpath(os.path.abspath(source), self.src)
        return os.path.join(self.obj, os.path.splitext(rel)[0] + ".obj")
