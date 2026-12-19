"""The import thunks, named from the image's import directory (`pe.Image.import_thunks`), and how the
resolver holds a call into one to OUR symbol.

    PYTHONPATH=. python3 scripts/test_imports.py

- the image: 314 thunks, one per IAT slot; 0x006c5e28 is KERNEL32's SearchPathA (the call of
  ESBasePlugin::consoleCallback no matched code made before), USER32's wsprintfA is `_wsprintfA` (cdecl:
  import32.lib's name for it, the one our objects call);
- `load_symbols` names every thunk and drops a name the matched code put on another entry's thunk;
- `TheTeamDelegate::onNewContentControl` (ssTheTeamDelegate.cpp, calls GetTickCount) judged alone with
  seeds that know no thunk: MATCH, its call settled at the GetTickCount thunk by the image;
- its call renamed in the loaded object to another import (GetVersion): REF, the thunk is another
  entry's; renamed to a name no import has: REF (before: MATCH, the call voted the name onto the thunk);
- the master server (`--build mstrsvr`), which imports the runtime: cw32mti.lib names its entries, `_cout` and
  `__argc` are read through their import address table slots (`mov eax,[slot]`: the objects' import flags) and
  `_main` MATCHes; with the flag taken off the object, REF (the operand is the slot, the name's thunk is not);
- VMerge: cw32mti.lib's two strchr overloads, one body twice in one segment, each at its own place, and a call of
  the wrong one REF (`test_twins`)."""
import os
import sys

from ssm import bcc, scan as scanmod
from ssm.cli import load_symbols, label_of
from ssm.config import Config
from ssm.match import Resolver, MATCH, REF

FILE = "game/code/ssTheTeamDelegate.cpp"
FUNC = 0x0054d320


def judge(cfg, image, obj, src, seeds, rename=None):
    scanmod._IMG, scanmod._ROOT, scanmod._SOURCES = image, cfg.obj, {label_of(cfg, src): src}
    path, err, loaded = scanmod._load(obj)
    assert err is None, err
    units = [u for _, us in loaded for u in us]
    if rename:
        for o, _ in loaded:
            for s in o.sections:
                s.fixups = [(f, k, rename if t == "GetTickCount" else t, a) for (f, k, t, a) in s.fixups]
    r = Resolver(image, units, dict(seeds), None)
    r.placed = {}
    r.run()
    u = next(u for u in units if u.va == FUNC and u.is_code)
    return u, r


def test_twins(check):
    """VMerge links cw32mti.lib's __strchr.ASM, two overloads of one body, `jmp ___org_strchr`:
    `strchr(const char *, int)` at 0x00412aec and `strchr(char *, int)` at 0x00412af1, and both of its callers call
    the second.  With FindMatch::isMatch's call made the const one's (its `const char *` text before 2026-12-16),
    the resolver put that overload on its twin's address, both MATCHed there and so did the caller; now each
    overload sits at its place in the segment and the caller is REF (`Resolver._twin_at`, `_place_twin`)."""
    os.environ["SSM_BUILD"] = "vmerge"
    try:
        cfg = Config()
    finally:
        del os.environ["SSM_BUILD"]
    image = scanmod.pe.Image(cfg.exe)
    srcs = [os.path.join(cfg.src, f) for f in ("Core/code/volstrm.cpp", "Core/code/tagDictionary.cpp")]
    built = bcc.build(cfg, srcs)
    lib = os.path.join(cfg.tree("LIB/CW32MTI.LIB"))
    for const, lib_first in ((False, False), (True, False), (False, True), (True, True)):
        scanmod._IMG, scanmod._ROOT = image, cfg.obj
        scanmod._SOURCES = {label_of(cfg, s): s for s in srcs}
        units = []
        for s in (srcs[::-1] if lib_first else srcs):
            _, err, loaded = scanmod._load(built[s][0])
            assert err is None, err
            units += [u for _, us in loaded for u in us]
        _, err, loaded = scanmod._load(lib)
        assert err is None, err
        mine = [u for o, us in loaded if o.label.endswith("__strchr.ASM") for u in us]
        units = mine + units if lib_first else units + mine
        if const:
            for u in units:
                if "@FindMatch@isMatch$qpct1" in u.names:
                    u.sec.fixups = [(f, k, "@std@strchr$qpxci" if t == "@std@strchr$qpci" else t, a)
                                    for (f, k, t, a) in u.sec.fixups]
        r = Resolver(image, units, None, None)
        r.placed = {}
        r.run()
        at = {n: u for u in units for n in u.names}
        cx, nc, im = at["@std@strchr$qpxci"], at["@std@strchr$qpci"], at["@FindMatch@isMatch$qpct1"]
        check(cx.va == 0x00412aec and nc.va == 0x00412af1 and im.status == (REF if const else MATCH),
              "vmerge: strchr's twins at %s and %s, isMatch calling the %s one %s%s" % (
                  hex(cx.va or 0), hex(nc.va or 0), "const" if const else "non-const", im.status,
                  " (the objects in the other order)" if lib_first else ""))


def main():
    cfg = Config()
    image = scanmod.pe.Image(cfg.exe)
    bad = 0

    def check(ok, text):
        nonlocal bad
        print("%s %s" % ("ok  " if ok else "FAIL", text))
        bad += not ok

    th = image.import_thunks()
    names = image.thunk_names()
    check(len(th) == 314, "%d import thunks" % len(th))
    check(th.get(0x006c5e28, (None, None, []))[:2] == ("KERNEL32.dll", "SearchPathA")
          and names.get("SearchPathA") == 0x006c5e28, "0x006c5e28 is SearchPathA")
    check(names.get("_wsprintfA") == 0x006c6348 and th[0x006c6348][2][0] == "_wsprintfA",
          "USER32's wsprintfA is `_wsprintfA` (import32.lib's name)")
    check(all(image.bytes_at(va, 2) == b"\xff\x25" for va in th), "every thunk is `jmp dword ptr [slot]`")

    sym = load_symbols(cfg)
    check(all(sym.get(n) == va for n, va in names.items()), "load_symbols names every thunk")
    check(not any(va in set(names.values()) and names.get(n) != va for n, va in sym.items()),
          "load_symbols: no other name on a thunk")

    src = os.path.join(cfg.src, FILE)
    built = bcc.build(cfg, [src])
    obj = built[src][0]
    assert obj, built[src][1]
    at = set(names.values())
    bare = {n: va for n, va in sym.items() if va not in at}       # the seeds of a scan that knows no thunk
    u, r = judge(cfg, image, obj, src, bare)
    check(u.status == MATCH and r.symbols.get("GetTickCount") == names["GetTickCount"],
          "onNewContentControl alone, no thunk in the seeds: %s, GetTickCount at %s"
          % (u.status, hex(r.symbols.get("GetTickCount", 0))))
    u, r = judge(cfg, image, obj, src, bare, "GetVersion")
    check(u.status == REF and any(b[1] == "GetVersion" for b in u.badrefs),
          "the call renamed GetVersion: %s %s" % (u.status, u.badrefs))
    u, r = judge(cfg, image, obj, src, bare, "_ssmNotAnImport")
    check(u.status == REF and any(b[1] == "_ssmNotAnImport" and b[2] == names["GetTickCount"] for b in u.badrefs),
          "the call renamed to no import's name: %s %s" % (u.status, u.badrefs))

    os.environ["SSM_BUILD"] = "mstrsvr"
    cfg = Config()
    image = scanmod.pe.Image(cfg.exe)
    slots = image.slot_names()
    check(image.thunk_names().get("_cout") == 0x00403184 and slots.get("__imp__cout") == 0x004071f4
          and slots.get("__imp___argc") == 0x004071d4, "mstrsvr: _cout's thunk 0x00403184, its slot 0x004071f4")
    src = os.path.join(cfg.src, "tools/MasterServer/code/mstrsvr.cpp")
    built = bcc.build(cfg, [src])
    obj = built[src][0]
    assert obj, built[src][1]
    for drop in (False, True):
        scanmod._IMG, scanmod._ROOT, scanmod._SOURCES = image, cfg.obj, {label_of(cfg, src): src}
        _, err, loaded = scanmod._load(obj)
        assert err is None, err
        units = [u for _, us in loaded for u in us]
        if drop:
            for o, _ in loaded:
                o.import_flags.pop("_cout", None)
        r = Resolver(image, units, dict(load_symbols(cfg)), None)
        r.placed = {}
        r.run()
        u = next(u for u in units if "_main" in u.names)
        if drop:
            check(u.status == REF and any(b[1] == "_cout" and b[2] == 0x004071f4 for b in u.badrefs),
                  "mstrsvr: _main without _cout's import flag: %s %s" % (u.status, u.badrefs[:1]))
        else:
            check(u.status == MATCH and u.va == 0x00401108, "mstrsvr: _main %s at %s" % (u.status, hex(u.va or 0)))
    test_twins(check)
    print("FAILED %d" % bad if bad else "all passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
