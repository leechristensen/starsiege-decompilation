"""Microsoft COFF objects and a Microsoft-linked image: `ssm/coff.py`, `ssm/msvc.py`, pe.Image's
incremental-link table, and the resolver following it (`--build matilda2`).

    PYTHONPATH=. python3 scripts/test_coff.py

Needs the build's compiler tree (`vc6`, README.md "What it needs"); compiles two of Matilda's files and one of Zed's.

- LINK.EXE's incremental layout as mslink.py states it (no tree needed): the rooms, a code group's end after
  its pad, the .textbss reserve, against the values read under a debugger and measured (reference/MSLINK.md);
- the image: matilda2.exe opens .text with 288 `jmp` thunks (5 `int3` first); a Borland image has none;
- the import libraries: MFC42D.LIB's entries are ordinals, KERNEL32.LIB's names; MSVCRTD's `_exit` and
  `__exit` are two slots (`__imp__exit`, `__imp___exit`), never one; OLDNAMES.LIB's weak externals make
  `__imp__stricmp` (the header's `stricmp`) the slot of the entry `_stricmp`;
- palHelp.obj read: one section per function, named by its COMDAT symbol, the symbol table's function list
  (exact), `__imp__malloc` an ABS fixup, `.bss` a section target, the string literals virtual data, the COFF
  line records (`RealizeSysPalette`'s `if` on line 21);
- matilda2Dlg.obj read: `fs:[__except_list]` is fixed bytes (MSVCRTD's absolute symbol), not a fixup; a
  virtual table's `??_E` weak external is its default `??_G`; a function's `.text$x` funclets are a section
  of their own split at their labels (`__ehhandler$..`);
- palHelp.cpp judged alone: `initMapPalette` MATCHes at 0x0040c500 through its calls into thunks, and
  `RealizeSysPalette` at 0x0040c420, which is also where its placed neighbour puts it: the `int3` padding
  before initMapPalette, back to the 16-byte alignment its section asks for;
- the precompiled header (`--build zed`, msvc.pch): ChildFrm.cpp compiled /Yu keeps the name cl is given in
  its THIS_FILE (`D:\\darkstar\\Tools\\zed\\ChildFrm.cpp`, Zed.exe's); without it /ZI writes it in lower case;
- the assembler (msvc.assemble_one, MASM 6.11d): g_bm.asm's object is the original's bytes at 0x004413a0 and
  MATCHes there; its recipe is the assembler's and its `include` lines are dependencies;
- the project's builds (msproj.py, msvc.project): matilda2's sixteen files compiled one after another with one
  automatic precompiled header, twice: the seven files that make the header in the first build, and in the
  second, of three files, gfxPreviewWind.cpp and matilda2Dlg.cpp; a maker's THIS_FILE is in lower case, a
  user's as given; the first build's objects hold the earlier text's four functions (550, 947, 574 and 1330
  bytes), the cache the last build's; a variant of a file that used the header is compiled with it;
- the link (mslink.py): two runs of the link history (a full link of the first build's objects, an incremental
  one of the second's three, each relinked: its stamp differs and the image changes) differ only in the fields
  the stamp sets (the time stamps, the PDB's signature
  and age), which it sets to the original's and touches nothing else; the image's Rich header, .rsrc, .idata,
  288 thunks and every function's and constant's address and room are the original's, and what is left is
  g_font.cpp's two statics (33 bytes);
- the COMDAT fill (`--build zed`): GlobalEnvironment.cpp's static initialisers, which nothing refers to by
  name, laid out back from the inline destructor after them in section order; a function's funclets one
  block, at the base its handler's reference says (CBrushGroupDialog's constructor's).

The objects are compiled into the build's scratch under a name keyed by the build's flags."""
import hashlib
import os
import sys

from ssm import bcc, coff, pe, scan as scanmod
from ssm.config import Config
from ssm.match import Resolver, MATCH, ABS, REL

MATILDA = "tools/Matilda/code/"


def build_cfg():
    os.environ["SSM_BUILD"] = "matilda2"
    return Config()


def compiled(cfg, name):
    src = os.path.join(cfg.src, *(MATILDA + name).split("/"))
    tag = hashlib.sha1(" ".join(cfg.flags).encode()).hexdigest()[:8]          # another build's flags: another object
    out = os.path.join(cfg.work, "test_coff", tag, name.replace(".cpp", ".obj"))
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
        obj, log, _ = bcc.compile_pair(cfg, src, [bcc.prefix_up(cfg, 0)], out=out)
        assert obj, log
    return src, out


def test_image(cfg):
    im = pe.Image(cfg.exe)
    assert im.microsoft and len(im.ilt) == 288, (im.linker, len(im.ilt))
    first = min(im.ilt)
    assert first == 0x00401005, hex(first)
    assert all(im.in_text(t) for t in im.ilt.values())
    assert im.follow(first) == im.ilt[first] and im.follow(0x0040c500) == 0x0040c500
    slots = im.slot_names()
    assert slots["__imp__exit"] != slots["__imp___exit"]
    assert slots["__imp__stricmp"] == slots["__imp___stricmp"]
    names = im.import_names()
    assert any(dll == "MFC42D.DLL" and entry.startswith("#") for dll, entry, _ in names.values())
    borland = os.path.join(cfg.root, "reference", "tools", "Launch.exe")
    if os.path.exists(borland):
        b = pe.Image(borland)
        assert not b.microsoft and b.ilt == {}
    print("image: %d incremental-link thunks from 0x%08x, %d import slots" % (len(im.ilt), first, len(names)))


def test_libs(cfg):
    lib = cfg.tree("VC98", "MFC", "LIB", "MFC42D.LIB")
    d = coff.impdefs(lib)
    assert d["??0CPalette@@QAE@XZ"][0] == "MFC42D.DLL" and d["??0CPalette@@QAE@XZ"][1].startswith("#")
    k = coff.impdefs(cfg.tree("VC98", "LIB", "KERNEL32.LIB"))
    assert k["_SetFilePointer@16"] == ("KERNEL32.dll", "SetFilePointer"), k["_SetFilePointer@16"]
    assert coff.absolutes().get("__except_list") == 0
    print("libraries: MFC42D.LIB %d entries (ordinals), KERNEL32.LIB %d" % (len(d), len(k)))


def test_reader(cfg):
    _, path = compiled(cfg, "palHelp.cpp")
    o = coff.load(path)[0]
    by = {s.name: s for s in o.sections}
    f = by["?initMapPalette@@YAXXZ"]
    assert f.is_code and not f.virtual and f.align == 16
    kinds = {(k, t if isinstance(t, str) else t.name) for (_, k, t, _) in f.fixups}
    assert (ABS, "__imp__malloc") in kinds and (ABS, ".bss") in kinds, kinds
    assert (REL, "?CreatePalette@CPalette@@QAEHPAUtagLOGPALETTE@@@Z") in kinds
    assert any(s.virtual and not s.is_code and s.name.startswith("??_C@") for s in o.sections)
    procs = {n: (s, off, size) for (s, off, size, n) in o.procs}
    assert procs["?initMapPalette@@YAXXZ"] == (f, 0, f.size)
    rs = by["?RealizeSysPalette@@YAHAAVCClientDC@@@Z"]
    lines = sorted((off, line) for (s, off, fn, line) in o.lines if s is rs)
    assert lines[0] == (0, 19) and lines[1][1] == 21, lines[:3]
    nsec = len(o.sections)

    _, path = compiled(cfg, "matilda2Dlg.cpp")
    o = coff.load(path)[0]
    by = {s.name: s for s in o.sections}
    paint = by["?OnPaint@CMatilda2Dlg@@IAEXXZ"]
    names = {t for (_, _, t, _) in paint.fixups if isinstance(t, str)}
    assert "__except_list" not in names, "an absolute symbol read as a fixup"
    assert paint.data[paint.data.find(b"\x64\xa1") + 2:][:4] == b"\0\0\0\0"          # mov eax,fs:[0]
    vt = next(s for s in o.sections if s.name == "??_7CMatilda2Dlg@@6B@")
    tnames = {t if isinstance(t, str) else t.name for (_, _, t, _) in vt.fixups}
    assert not any(n.startswith("??_E") for n in tnames) and any(n.startswith("??_GCMatilda2Dlg") for n in tnames)
    funclets = [(s, off, n) for (s, off, size, n) in o.procs if n.startswith("__ehhandler$?OnPaint@CMatilda2Dlg")]
    assert len(funclets) == 1 and funclets[0][1] > 0 and funclets[0][0].is_code
    print("reader: palHelp %d sections, matilda2Dlg %d functions and funclets" % (nsec, len(o.procs)))


def test_judge(cfg):
    src, path = compiled(cfg, "palHelp.cpp")
    image = pe.Image(cfg.exe)
    scanmod._IMG, scanmod._ROOT, scanmod._SOURCES = image, None, {}
    _, err, loaded = scanmod._load(path)
    assert err is None, err
    units = [u for _, us in loaded for u in us]
    r = Resolver(image, units, None, None)
    r.placed = {}
    r.all_objs = [o for o, _ in loaded]
    r.run()
    by = {u.name: u for u in units}
    u = by["?initMapPalette@@YAXXZ"]
    assert (u.status, u.va) == (MATCH, 0x0040c500), (u.status, u.va, u.badrefs)
    u = by["?RealizeSysPalette@@YAHAAVCClientDC@@@Z"]
    assert (u.status, u.va) == (MATCH, 0x0040c420), (u.status, u.va, u.badrefs)
    # where its placed neighbour puts it: after initMapPalette's padding back to the 16-byte boundary
    # before it, whatever it is (a function of another size is placed there for its diff)
    keep, u.va = u.va, None
    assert 0x0040c420 in r._comdat_neighbours(u), [hex(v) for v in r._comdat_neighbours(u)]
    u.va = keep
    print("judge: initMapPalette MATCH at 0x0040c500, RealizeSysPalette MATCH at 0x0040c420, its neighbour's place")


def test_claimed(cfg):
    """match.claimed on a Microsoft image: the `int3` runs between two claimed functions are padding (any
    length: link.exe's room to grow), each import thunk is claimed alone (its six bytes; the import libraries'
    groups have code between them), and nothing else: every claimed byte is a MATCH function's, a 0xCC or a
    thunk's.  The same 0xCC run in a Borland image is not padding."""
    from types import SimpleNamespace as NS
    from ssm import match
    im = pe.Image(cfg.exe)
    units = []
    with open(os.path.join(cfg.state, "functions.tsv")) as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) >= 5 and p[0].startswith("0x") and p[1] == "MATCH":
                units.append(NS(status=MATCH, is_code=True, va=int(p[0], 16), size=int(p[2])))
    seen, kinds = match.claimed(im, units)
    lo, hi = im.text
    fn = bytearray(hi - lo)
    for u in units:
        if lo <= u.va < hi:
            fn[u.va - lo:u.va - lo + u.size] = b"\1" * u.size
    th = set()
    for va in im.import_thunks():
        th.update(range(va - lo, va - lo + 6))
    other = [x for x in range(hi - lo) if seen[x] and not fn[x] and x not in th and im.mem[lo - im.base + x] != 0xCC]
    assert kinds["padding"] > 0 and not other, (kinds, other[:4])
    assert kinds["thunks"] == 6 * len(im.import_thunks()) - sum(1 for x in th if fn[x]), kinds
    assert not kinds.get("fill"), kinds
    # a synthetic image: two functions with 0x24 bytes of int3 between them, claimed only when it is Microsoft's
    mem = bytearray(b"\xc3" * 16 + b"\xcc" * 0x24 + b"\xc3" * 16)

    def img(ms):
        return NS(text=(0x1000, 0x1000 + len(mem)), mem=mem, base=0x1000, microsoft=ms, import_thunks=lambda: {},
                  bytes_at=lambda va, n: mem[va - 0x1000:va - 0x1000 + n])
    two = [NS(status=MATCH, is_code=True, va=0x1000, size=16), NS(status=MATCH, is_code=True, va=0x1034, size=16)]
    assert match.claimed(img(True), two)[1]["padding"] == 0x24 and not match.claimed(img(False), two)[1]["padding"]
    assert not match.claimed(img(True), two[:1])[1]["padding"]          # one side unclaimed: not padding
    print("claimed: %d functions, %d int3 padding, %d thunk bytes; %.2f%% of .text" % (
        kinds["functions"], kinds["padding"], kinds["thunks"], 100.0 * sum(seen) / (hi - lo)))


def _data_strings(path):
    o = coff.load(path)[0]
    return b"".join(bytes(s.data) for s in o.sections if s.name == ".data")


def test_pch():
    """msvc.pch (`--build zed`): StdAfx.cpp creates the precompiled header, a file of its `dirs` that includes
    stdafx.h uses it, an engine file does not.  Under /ZI cl writes __FILE__ in lower case unless the file is
    compiled /Yu: ChildFrm's THIS_FILE is `D:\\darkstar\\Tools\\zed\\ChildFrm.cpp`, as Zed.exe has it, with the
    header, and `d:\\darkstar\\tools\\zed\\childfrm.cpp` without."""
    from ssm import msvc
    os.environ["SSM_BUILD"] = "zed"
    cfg = Config()
    src = os.path.join(cfg.src, "tools", "Zed", "ChildFrm.cpp")
    assert msvc.pch_role(cfg, src) == "use"
    assert msvc.pch_role(cfg, os.path.join(cfg.src, "tools", "Zed", "StdAfx.cpp")) == "create"
    assert msvc.pch_role(cfg, os.path.join(cfg.src, "Core", "code", "base.cpp")) is None
    prefix = bcc.prefix_up(cfg, 0)
    out = os.path.join(cfg.work, "test_coff", "pch", "ChildFrm.obj")
    obj, log, _ = bcc.compile_pair(cfg, src, [prefix], out=out)
    assert obj, log
    data = _data_strings(obj)
    assert b"D:\\darkstar\\Tools\\zed\\ChildFrm.cpp\0" in data, data
    pch = cfg.raw["msvc"].pop("pch")
    try:
        out2 = os.path.join(cfg.work, "test_coff", "nopch", "ChildFrm.obj")
        obj, log, _ = bcc.compile_pair(cfg, src, [prefix], out=out2)
        assert obj, log
        data = _data_strings(obj)
        assert b"d:\\darkstar\\tools\\zed\\childfrm.cpp\0" in data, data
    finally:
        cfg.raw["msvc"]["pch"] = pch
    # msvc.file_flags: Matcanvs.cpp is compiled without /DDEBUG, and so is the header it uses (one made with
    # /DDEBUG would define DEBUG in it): its copy of RenderContext::setSurface has no AssertFatal, 29 bytes
    # as Zed.exe's at 0x004462f0
    mc = os.path.join(cfg.src, "tools", "Zed", "Matcanvs.cpp")
    assert "/DDEBUG" not in msvc.file_flags(cfg, mc).split()
    assert msvc.pch_dir(cfg, prefix, mc) != msvc.pch_dir(cfg, prefix, src)
    out3 = os.path.join(cfg.work, "test_coff", "pch", "Matcanvs.obj")
    obj, log, _ = bcc.compile_pair(cfg, mc, [prefix], out=out3)
    assert obj, log
    sizes = {s.name: size for (s, off, size, n) in coff.load(obj)[0].procs}
    assert sizes["?setSurface@RenderContext@TS@@QAEXPAVGFXSurface@@@Z"] == 29, sizes
    os.environ["SSM_BUILD"] = "matilda2"
    print("pch: ChildFrm's THIS_FILE as given with /Yu, in lower case without; Matcanvs's header without DEBUG")


def test_fill():
    """Resolver._comdat_fill (`--build zed`): GlobalEnvironment.cpp's four static initialisers come first in
    its section order, before ~CGlobalEnvironment (an inline, placed by its bytes); nothing places them by a
    reference or by a neighbour of their own, so they are laid out back from the destructor, each ending
    where the `int3` padding before the next begins: 0x00433820, 0x00433840, 0x00433860, 0x00433890."""
    os.environ["SSM_BUILD"] = "zed"
    try:
        cfg = Config()
        image = pe.Image(cfg.exe)
        scanmod._IMG, scanmod._ROOT, scanmod._SOURCES = image, None, {}
        loaded = []
        for name in ("GlobalEnvironment", "BrushGroupDialog"):
            src = os.path.join(cfg.src, "tools", "Zed", name + ".cpp")
            out = os.path.join(cfg.work, "test_coff", "pch", name + ".obj")
            obj, log, _ = bcc.compile_pair(cfg, src, [bcc.prefix_up(cfg, 0)], out=out)
            assert obj, log
            _, err, got = scanmod._load(obj)
            assert err is None, err
            loaded += got
        units = [u for _, us in loaded for u in us]
        r = Resolver(image, units, None, None)
        r.placed = {}
        r.all_objs = [o for o, _ in loaded]
        r.run()
        by = {u.name: u for u in units}
        assert by["??1CGlobalEnvironment@@QAE@XZ"].va == 0x004338b0
        want = {"_$E207": 0x00433820, "_$E204": 0x00433840, "_$E206": 0x00433860, "_$E205": 0x00433890}
        got = {n: by[n].va for n in want}
        assert got == want, {n: v and hex(v) for n, v in got.items()}
        assert all(by[n].how == "between" for n in want), {n: by[n].how for n in want}
        # Resolver._split_sections: the constructor's funclets are one block, at the base its handler's
        # reference says (0x004f4333 less 0x33), not on its destructor's funclets of the same bytes at 0x004f4350
        ctor = "??0CBrushGroupDialog@@QAE@PAVCWnd@@@Z"
        f = {u.name: u.va for u in units if ctor in u.name and u.name != ctor}
        assert f["__unwindfunclet$%s$0" % ctor] == 0x004f4300, {n: v and hex(v) for n, v in f.items()}
        assert f["__ehhandler$%s" % ctor] == 0x004f4333
    finally:
        os.environ["SSM_BUILD"] = "matilda2"
    print("fill: GlobalEnvironment's four initialisers laid out back from ~CGlobalEnvironment at 0x004338b0; "
          "CBrushGroupDialog's constructor's funclets from 0x004f4300")


def test_masm(cfg):
    """An assembly source through ML.EXE (msvc.assemble_one, MASM 6.11d, the config's `masm`): Dgfx's g_bm.asm
    from the library's directory as `code\\g_bm.asm` (its `.file` symbol), a COFF object whose `.text` is the
    original's 48 bytes at 0x004413a0 and whose function list is its PROC, `_gfxBitmapInvert`, judged MATCH there;
    its recipe is the assembler's (bcc.recipe_for), not cl's, and its include lines are its dependencies."""
    from ssm import msvc
    if not cfg.masm:
        print("masm: no assembler (`masm` in the config: scripts/ssm_config.py --masm): skipped")
        return
    src = os.path.join(cfg.src, "Dgfx", "code", "g_bm.asm")
    out = os.path.join(cfg.work, "test_coff", "masm", "g_bm.obj")
    obj, log, _ = bcc.compile_pair(cfg, src, [bcc.prefix_up(cfg, 0)], out=out)
    assert obj, log
    with open(obj, "rb") as f:
        data = f.read()
    assert b"code\\g_bm.asm" in data, "the name ML was given"
    o = coff.load(obj)[0]
    text = next(s for s in o.sections if s.name == ".text")
    image = pe.Image(cfg.exe)
    assert bytes(image.bytes_at(0x004413a0, text.size)) == text.data and text.size == 48
    assert [n for (_, _, _, n) in o.procs] == ["_gfxBitmapInvert"], o.procs
    assert bcc.recipe_for(cfg, src) == msvc.asm_recipe(cfg) != bcc.recipe(cfg)
    m = os.path.join(cfg.src, "Ml", "Code", "m_matf.asm")
    assert any(os.path.basename(d).lower() == "m_mat.inc" for d in msvc.includes(cfg, m)), msvc.includes(cfg, m)
    scanmod._IMG, scanmod._ROOT, scanmod._SOURCES = image, None, {}
    _, err, loaded = scanmod._load(obj)
    assert err is None, err
    units = [u for _, us in loaded for u in us]
    r = Resolver(image, units, None, None)
    r.placed = {}
    r.all_objs = [o for o, _ in loaded]
    r.run()
    u = next(u for u in units if u.name == "_gfxBitmapInvert")
    assert (u.status, u.va) == (MATCH, 0x004413a0), (u.status, u.va)
    # its module (`Dgfx/code/g_bm`, no extension) is a live source, never an emptied one: `ssm tu` of a C++ file
    # must not report the assembler's addresses as left by a deleted file (xref.owed)
    from ssm import msvc, xref
    live = xref.live_sources(cfg)
    assert live.get("Dgfx/code/g_bm", "").endswith("g_bm.asm") and not xref.emptied(live["Dgfx/code/g_bm"])
    # the assembler is 6.11d: its objects are the studio's as written, nothing is rewritten for the link.  Under
    # `.486` at `.MODEL` the simplified segments are PARA aligned (ML 6.11 writes DWORD under every processor),
    # under `.386` DWORD; and an EXTERNDEF the module never uses is no external (ML 6.11 writes types.inc's
    # `_RealF_One` .. into ts_fast.obj, which then pulls Core's types.obj, which the original does not link)
    assert text.align == 16, text.align
    for rel, want in (("Ts3/code/ts_fast.asm", 16), ("Dgfx/code/l_raster.asm", 4)):
        s = os.path.join(cfg.src, *rel.split("/"))
        out2 = os.path.join(cfg.work, "test_coff", "masm", os.path.basename(rel)[:-4] + ".obj")
        obj2, log, _ = bcc.compile_pair(cfg, s, [bcc.prefix_up(cfg, 0)], out=out2)
        assert obj2, log
        o2 = coff.load(obj2)[0]
        got = {x.name: x.align for x in o2.sections if x.name in (".text", ".data")}
        assert got and all(v == want for v in got.values()), (rel, got)
        assert not any(e.startswith("_RealF") for e in o2.externals), (rel, o2.externals)
    print("masm: g_bm.asm assembled, _gfxBitmapInvert MATCH at 0x004413a0; m_matf.asm reads m_mat.inc; ML 6.11d's "
          "sections at 16 under .486 and 4 under .386, no external for an unused EXTERNDEF")


def test_rules():
    """mslink.py's statement of LINK.EXE 6.00's incremental layout (reference/MSLINK.md), against what was read
    and measured: the rooms (a toy's functions of 116..129 bytes), the group's end (matilda2's first link under
    a debugger: A 0x41910, B 0x2d76, the original's .text group ending at 0x4f680; the final objects' full link
    A 0x41950, B 0x2d82; a toy's A 0x1b1, B 0x58 and its map's 0x11af), the .textbss reserve (Zed's sum 0xf5e00
    and its map's 0x7af00; a small program's 0x10000)."""
    from ssm import mslink
    assert [mslink.room(s) for s in (16, 19, 116, 128, 129, 216, 516, 1016)] == [32, 32, 160, 160, 176, 272, 656, 1280]
    assert [mslink.sizes_for_room(r) for r in (688, 720, 1184, 1664)] == [(539, 551), (564, 576), (936, 947), (1320, 1331)]
    assert [mslink.room(s) for s in (560, 583, 960, 1343)] == [704, 736, 1200, 1680]     # the final sizes' rooms
    assert mslink.group_end(0x1b1, 0x58) == 0x11af
    assert mslink.group_end(0x41910, 0x2d76) == 0x4f680
    # one quarter fewer: .text$x (at a multiple of 16) 16 bytes later; up to twelve more: the same place
    end16 = lambda b: (mslink.group_end(0x41910, b) + 15) // 16 * 16
    assert end16(0x2d76 - 1) == 0x4f690 and all(end16(0x2d76 + k) == 0x4f680 for k in range(13)) and end16(0x2d76 + 13) == 0x4f670
    assert mslink.textbss(0xf5e00) == 0x7af00 and mslink.textbss(0x200) == 0x10000
    print("rules: rooms, the group's end and the .textbss reserve as read and measured")


def test_mscrt(cfg):
    """mscrt.py: the forwarder DLL it writes is a PE whose export table names every forward, sorted; the stage
    holds LINK.EXE beside an MSVCRT.dll that forwards every export of wine's msvcrt, `qsort` to the DLL linked
    from LIBC.LIB's member; LINK.EXE runs from it."""
    import struct
    import subprocess
    from ssm import mscrt, mslink, msvc
    d = os.path.join(cfg.work, "test_coff", "mscrt")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "FWD.dll")
    fw = {"qsort": "VCQSORT.qsort", "abs": "WINECRT.abs", "_onexit": "WINECRT._onexit", "bsearch": "WINECRT.bsearch"}
    mscrt.forwarder_dll(p, "FWD.dll", list(fw.items()))
    assert mscrt.exports(p) == sorted(fw), mscrt.exports(p)
    b = open(p, "rb").read()
    assert all(v.encode() + b"\0" in b for v in fw.values())
    pe = struct.unpack_from("<I", b, 0x3C)[0]
    assert b[pe:pe + 4] == b"PE\0\0" and struct.unpack_from("<H", b, pe + 4)[0] == 0x14C
    assert struct.unpack_from("<H", b, pe + 22)[0] & 0x2000, "not a DLL"
    prefix = mslink.prefix_up(cfg)
    if True:
        st = mscrt.stage(cfg, prefix)
        assert st, "no stage: LIBC.LIB or the prefix's 32-bit msvcrt.dll is missing"
        names = set(os.listdir(st))
        assert {"MSVCRT.dll", "WINECRT.dll", "VCQSORT.dll", "LINK.EXE", "LIB.EXE"} <= names, sorted(names)
        ours, wine = mscrt.exports(os.path.join(st, "MSVCRT.dll")), mscrt.exports(os.path.join(st, "WINECRT.dll"))
        assert ours == sorted(set(wine) | {"qsort"}) and "bsearch" in ours, len(ours)
        m = open(os.path.join(st, "MSVCRT.dll"), "rb").read()
        assert b"VCQSORT.qsort\0" in m and b"WINECRT.qsort\0" not in m and b"WINECRT.bsearch\0" in m
        assert mscrt.exports(os.path.join(st, "VCQSORT.dll")) == ["qsort"]
        exe, env = mscrt.tool(cfg, prefix, "LINK.EXE")
        assert env["WINEDLLOVERRIDES"].startswith("msvcrt=n,b"), env
        r = subprocess.run(["wine", exe, "/lib", "/nologo", "/list", "C:\\%s\\VC98\\LIB\\OLDNAMES.LIB" % msvc.TREE],
                           env=dict(msvc.env(prefix), **env), stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           errors="replace")
        assert r.returncode == 0 and "strdup" in r.stdout.lower(), (r.returncode, r.stdout[-300:], r.stderr[-300:])
    print("mscrt: the forwarder DLL's %d exports read back; the stage's MSVCRT.dll forwards %d names, qsort to "
          "LIBC.LIB's; LINK.EXE runs from it" % (len(fw), len(ours)))


def _this_file(obj):
    """The file's own name as cl wrote it into the object's data (`static char THIS_FILE[] = __FILE__;`, an
    assert's literal), or None; the debug records' copies are not data."""
    import re
    for sec in coff.load(obj)[0].sections:
        if sec.name == ".data" or sec.name.startswith("??_C@"):
            m = re.search(rb"(?i)d:\\darkstar\\tools\\matilda\\code\\\w+\.cpp\0", bytes(sec.data))
            if m:
                return m.group()[:-1].decode()
    return None


def test_project(cfg):
    """msproj.py: the project's two builds (ssm.json, msvc.project) and what each file did with the precompiled
    header; the objects the scan judges are the last build's."""
    from ssm import msproj
    prefix = bcc.prefix_up(cfg, 0)
    srcs = msproj.sources(cfg)
    assert len(srcs) == 16 and all(msproj.member(cfg, s) for s in srcs), len(srcs)
    assert not msproj.member(cfg, os.path.join(cfg.src, "Core", "code", "base.cpp"))
    ses = msproj.sessions(cfg)
    assert len(ses) == 2 and len(ses[0]["sources"]) == 16 and len(ses[0]["texts"]) == 3, ses
    assert [msproj.stem(s) for s in ses[1]["sources"]] == ["gfxPreviewWind", "matilda2Dlg", "Mledit"] and not ses[1]["texts"]
    d, rec = msproj.record(cfg, prefix)
    makers = [{n for n, e in s.items() if e["role"] == "make"} for s in rec["sessions"]]
    assert makers[0] == {"ChangeLighting", "gfxPreviewWind", "matilda2", "NullEditDlg", "palEditDlg", "RGBEditDlg",
                         "StdAfx"}, makers[0]
    assert makers[1] == {"gfxPreviewWind", "matilda2Dlg"} and rec["sessions"][1]["Mledit"]["role"] == "use", rec["sessions"][1]
    assert all(e["obj"] and e["role"] for s in rec["sessions"] for e in s.values()), rec
    # __FILE__ under /ZI: lower case in a file that made the header, as given in one that used it
    objs = msproj.sessions_objects(cfg, prefix)
    lower = set()
    for s in srcs:
        k, e = msproj.last(rec, s)
        name = _this_file(objs[k][s])
        if name is None:
            continue
        given = "D:\\darkstar\\Tools\\Matilda\\Code\\%s.cpp" % msproj.stem(s)
        assert name == (given.lower() if e["role"] == "make" else given), (s, name, e["role"])
        if name == given.lower():
            lower.add(msproj.stem(s))
    assert lower == {"ChangeLighting", "gfxPreviewWind", "matilda2", "matilda2Dlg", "NullEditDlg", "palEditDlg",
                     "RGBEditDlg"}, lower                          # the original's seven (StdAfx.cpp has no __FILE__)
    # the earlier text's functions, whose sizes the original's rooms and the end of its .text keep
    sizes = {}
    for k in (0, 1):
        for s in ses[1]["sources"]:
            for (sec, off, size, n) in coff.load(objs[k][s])[0].procs:
                sizes[(k, n)] = size
    want = {"?Refresh@gfxPreviewWind@@QAEXXZ": (550, 560), "?OnDblclkMaterialList@CMatilda2Dlg@@IAEXXZ": (947, 960),
            "?OnEditasTexture@CMatilda2Dlg@@IAEXXZ": (574, 583), "?szNameOfMaterial@MaterialListEdit@@QAEPBDJ@Z": (1330, 1343)}
    for n, (a, b) in want.items():
        assert (sizes[(0, n)], sizes[(1, n)]) == (a, b), (n, sizes[(0, n)], sizes[(1, n)])
        assert (a + a // 4 + 15) // 16 == (b + b // 4 + 15) // 16 - 1, n       # a room 16 bytes smaller than a full link's
    # the cache's object is the last build's, and its record names everything the project reads
    for s in srcs:
        obj, log, _ = bcc.compile_pair(cfg, s, [prefix])
        k, e = msproj.last(rec, s)
        assert obj == cfg.obj_for(s) and open(obj, "rb").read() == open(objs[k][s], "rb").read(), s
    assert bcc.fresh(cfg, srcs[0])
    # a variant of a file that used the header: compiled alone with a copy of it, the same code
    src = next(s for s in srcs if msproj.stem(s) == "Mledit")
    out = os.path.join(cfg.work, "test_coff", "variant", "Mledit.obj")
    obj, log, _ = bcc.compile_pair(cfg, src, [prefix], out=out)
    assert obj, log
    a_ = {n: bytes(sec.data[off:off + size]) for (sec, off, size, n) in coff.load(obj)[0].procs}
    b_ = {n: bytes(sec.data[off:off + size]) for (sec, off, size, n) in coff.load(cfg.obj_for(src))[0].procs}
    assert a_ == b_ and len(a_) > 50, len(a_)
    assert _this_file(obj) == "D:\\darkstar\\Tools\\Matilda\\Code\\Mledit.cpp", _this_file(obj)
    print("project: 16 files in 2 builds; the header made by %d files of the first and %d of the second; THIS_FILE in "
          "lower case in %d; the earlier text's four functions 550, 947, 574, 1330 bytes; a variant compiled with "
          "the header its file used" % (len(makers[0]), len(makers[1]), len(lower)))


def test_link(cfg):
    """`ssm link` and `ssm image` for a Microsoft build (mslink.py): two runs of the link history (msproj.py's
    builds: a full link, then an incremental one) differ only in the stamped fields; the stamp writes nothing
    else; the image's Rich header, .rsrc, thunk table and layout are the original's (the Rich header counts the
    assembler's objects: 17 without a compiler id, which ML 6.11d's give as written, test_masm)."""
    import argparse
    import contextlib
    import io
    import struct
    from ssm import mslink, link
    # the link history twice, no stamp
    outs = []
    for k in range(2):
        out = os.path.join(cfg.work, "test_coff", "link%d" % k)
        a = argparse.Namespace(out=out, jobs=None, no_stamp=True, state=None, derive_order=False)
        with contextlib.redirect_stdout(io.StringIO()) as f:
            rc = link.cmd_link(cfg, a)
        assert rc == 0, f.getvalue()
        assert "unresolved externals: 0" in f.getvalue(), f.getvalue()
        assert "history: 2 links" in f.getvalue() and "then 3 objects of the next build" in f.getvalue(), f.getvalue()
        assert "does not relink" not in f.getvalue() and "left the image as it was" not in f.getvalue(), f.getvalue()
        outs.append(mslink.exe_path(cfg, out))
    a_, b_ = (open(x, "rb").read() for x in outs)
    fields = mslink.fields(outs[0])
    assert struct.unpack_from("<I", a_, fields[-1].off)[0] == 2                    # the PDB's age: two links wrote it
    inside = set()
    for fl in fields:
        inside.update(range(fl.off, fl.off + fl.size))
    diff = [i for i in range(len(a_)) if a_[i] != b_[i]]
    assert len(a_) == len(b_) and diff and all(i in inside for i in diff), [hex(i) for i in diff if i not in inside][:8]
    assert {fl.key for fl in fields} >= {"coff.TimeDateStamp", "debug[0].TimeDateStamp", "debug[0].NB10.signature",
                                         "debug[0].NB10.age"}, [fl.key for fl in fields]
    # the stamp writes the original's values there and nothing else
    s = mslink.stamp(outs[1], cfg.exe, cfg)
    c_ = open(outs[1], "rb").read()
    g = open(cfg.exe, "rb").read()
    assert all(c_[i] == b_[i] for i in range(len(c_)) if i not in inside), "the stamp wrote outside its fields"
    for fl in fields:
        assert c_[fl.off:fl.off + fl.size] == g[fl.off:fl.off + fl.size], fl.key
    assert struct.unpack_from("<I", g, fields[-1].off)[0] == 4                     # the original's PDB age
    # the image beside the original
    r = mslink.compare(cfg, outs[1])
    assert r["stub_rich"], "Rich header"
    # each DLL's imports in the original's order: LINK.EXE sorted them with the C runtime's qsort (mscrt.py)
    assert len(r["imports"]) == 5 and all(x[4] for x in r["imports"]), [(x[0], x[4]) for x in r["imports"]]
    assert r["bytes"][".idata"][0] == 0, r["bytes"][".idata"]
    assert r["bytes"][".rsrc"][0] == 0, r["bytes"][".rsrc"]
    to, tg, at, _, _ = r["thunks"]
    assert to == tg == at == 288, r["thunks"]
    same, tot, runs = r["layout"][".rdata"]
    assert same == tot and len(runs) == 1, (same, tot, runs[:3])
    # every function has the original's room: the four the last build changed kept the earlier text's
    assert len(r["rooms"]) == 0, r["rooms"]
    # one body named by two symbols in state/ (identical code): any of its addresses is the original's
    _, _, alts = mslink.originals(cfg)
    assert {0x00402c60, 0x0042bff0} <= alts["??0Point2I@@QAE@JJ@Z"], alts["??0Point2I@@QAE@JJ@Z"]
    same, tot, runs = r["layout"][".text"]
    assert same == tot and len(runs) == 1, (same, tot, runs[:7])
    # nothing is left: g_font.cpp's .bss in the original's order too (src/1999-02_matilda2), the stamped file the
    # original's byte for byte
    left = {n: x for n, (x, _) in r["bytes"].items() if x}
    assert left == {}, left
    assert c_ == g, "the stamped link is not the original"
    print("link: two runs of the history differ in %d bytes, all in the %d stamped fields; Rich header, .rsrc, "
          ".idata, the %d thunks, every address and room as the original's; stamped, the original byte for byte"
          % (len(diff), len(fields), to))


def main():
    cfg = build_cfg()
    test_rules()
    if not os.path.isdir(cfg.bc):
        print("test_coff: no compiler tree at `vc6` (the config: scripts/ssm_config.py --vc6): skipped")
        return 0
    test_image(cfg)
    test_claimed(cfg)
    test_libs(cfg)
    test_reader(cfg)
    test_judge(cfg)
    test_masm(cfg)
    test_mscrt(cfg)
    test_project(cfg)
    test_link(cfg)
    test_pch()
    test_fill()
    print("test_coff: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
