"""Microsoft COFF object and library reader (Visual C++ 6.0: cl 12.00, link 6.00).

Gives what omf.py gives for a Borland object, so that everything downstream (match, scan, tu, diff) reads
both alike: an omf.Obj of omf.Section objects, publics, fixups resolved to a section of the object or an
external name, line records and the function list.

How Microsoft's objects map onto that model:
  * a COMDAT section (IMAGE_SCN_LNK_COMDAT) holds one function or one datum, named by its COMDAT symbol
    (the first symbol after the section's own).  One whose selection is "no duplicates" (a function the
    unit defines, compiled with /Gy, which /ZI implies) is an ordinary section of the object, named by its
    symbol; any other selection ("any": an inline or template instance, a string literal under /GF, a
    virtual table) is a virtual segment in Borland's sense, one global symbol the link keeps once;
  * a common symbol (an external of section 0 with a size) is a virtual BSS segment of that size;
  * a relocation names a symbol: a symbol of a section of this object becomes that section, the symbol's
    value added to the stored addend (Borland's objects refer to their own definitions through their own
    segments in the same way); any other symbol is an external name.  DIR32 is ABS and REL32 is REL with
    the stored value as the addend (both linkers store target + addend, less the site's end for REL);
  * the debug sections (.debug$S, .debug$T, .debug$F), the linker directives and the sections the link
    removes are read for nothing and dropped;
  * the function list (omf.Obj.procs, the compiler's own boundaries) is the symbol table's functions
    (type 0x20), each up to the next one of its section or the section's end; line records come from the
    COFF line numbers (/ZI and /Zi write them), each relative to its function's `.bf` line.

An import library member in the short format (IMPORT_OBJECT_HEADER) defines no code: `impdefs` reads
them for pe.py, `load` skips them.
"""
import struct

from .omf import ABS, REL, Obj, Section

MACHINE_I386 = 0x14C
SCN_CODE, SCN_BSS, SCN_INFO, SCN_REMOVE, SCN_COMDAT = 0x20, 0x80, 0x200, 0x800, 0x1000
SEL_NODUPLICATES, SEL_ASSOCIATIVE = 1, 5
REL_DIR32, REL_REL32 = 0x06, 0x14
_KIND = {REL_DIR32: ABS, REL_REL32: REL}
TRANSLATOR = "Microsoft COFF"
# The libraries whose absolute symbols (`__except_list`, 0: the C runtime's dllsupp.obj) the objects' operands
# may name (config.Config sets them: a Microsoft build's `libs`).  The linker writes such a symbol's value
# and records no base relocation for it, so an operand naming one is fixed bytes, not a fixup.
ABSOLUTE_LIBS = []
_ABSOLUTE = None


def absolutes():
    """{name: value} of the absolute symbols ABSOLUTE_LIBS define."""
    global _ABSOLUTE
    if _ABSOLUTE is None:
        _ABSOLUTE = {}
        for lib in ABSOLUTE_LIBS:
            try:
                with open(lib, "rb") as f:
                    data = f.read()
            except OSError:
                continue
            for _, body in (_members(data) if data[:8] == b"!<arch>\n" else [("", data)]):
                if _short_import(body) or not is_coff(body):
                    continue
                for name, val, sec, typ, cls, aux in _symbols(body).values():
                    if sec == -1 and cls == 2:
                        _ABSOLUTE.setdefault(name, val)
    return _ABSOLUTE


def _symbols(data):
    """{index: (name, value, section number, type, class, aux bytes)} of a COFF object's symbol table."""
    mach, nsec, _, symoff, nsym, optsz, _ = struct.unpack_from("<HHIIIHH", data, 0)
    strtab = symoff + 18 * nsym
    out, i = {}, 0
    while i < nsym:
        raw = data[symoff + 18 * i:symoff + 18 * i + 18]
        val, sec, typ, cls, naux = struct.unpack_from("<IhHBB", raw, 8)
        aux = data[symoff + 18 * (i + 1):symoff + 18 * (i + 1 + naux)]
        if raw[:4] == b"\0\0\0\0":
            k = strtab + struct.unpack_from("<I", raw, 4)[0]
            name = data[k:data.index(b"\0", k)].decode("latin1")
        else:
            name = raw[:8].rstrip(b"\0").decode("latin1")
        out[i] = (name, val, sec, typ, cls, aux)
        i += 1 + naux
    return out


def is_coff(data):
    """True for an i386 COFF object or a COFF archive (`!<arch>`)."""
    return data[:8] == b"!<arch>\n" or (len(data) >= 20 and struct.unpack_from("<H", data, 0)[0] == MACHINE_I386)


def _dropped(name, ch):
    return bool(ch & (SCN_INFO | SCN_REMOVE)) or name.startswith(".debug$")


def parse(data, path="?", member=None):
    """One COFF object -> omf.Obj."""
    o = Obj(path, member)
    o.translator = TRANSLATOR
    o.exact = True
    mach, nsec, _, symoff, nsym, optsz, _ = struct.unpack_from("<HHIIIHH", data, 0)
    strtab = symoff + 18 * nsym

    heads = []
    for i in range(nsec):
        h = 20 + optsz + 40 * i
        raw = data[h:h + 8]
        name = raw.rstrip(b"\0").decode("latin1")
        if name.startswith("/") and name[1:].isdigit():
            k = strtab + int(name[1:])
            name = data[k:data.index(b"\0", k)].decode("latin1")
        vs, va, rs, ro, relo, lno, nrel, nln, ch = struct.unpack_from("<IIIIIIHHI", data, h + 8)
        heads.append(dict(name=name, size=rs, off=ro, relo=relo, nrel=nrel, lno=lno, nln=nln, ch=ch, sel=0,
                          comdat=None))

    syms = _symbols(data)
    order = sorted(syms)
    for k in order:
        name, val, sec, typ, cls, aux = syms[k]
        if 0 < sec <= nsec:
            h = heads[sec - 1]
            if cls == 3 and val == 0 and name == h["name"] and len(aux) >= 18 and not h.get("seen"):
                h["seen"] = True
                h["sel"] = aux[14] if h["ch"] & SCN_COMDAT else 0
                h["assoc"] = struct.unpack_from("<H", aux, 12)[0] if h["sel"] == SEL_ASSOCIATIVE else 0
            elif h["ch"] & SCN_COMDAT and h.get("seen") and h["comdat"] is None and cls in (2, 3, 6):
                h["comdat"] = name                     # the COMDAT symbol: the first after the section's own
            if h["ch"] & SCN_COMDAT and cls == 6 and name.startswith("__ehhandler$"):
                h["comdat"] = name                     # a function's exception funclets: named by their handler

    secs = {}
    names = set()
    for i, h in enumerate(heads):
        if _dropped(h["name"], h["ch"]):
            continue
        cls = "CODE" if h["ch"] & SCN_CODE else "BSS" if h["ch"] & SCN_BSS else (
            "TLS" if h["name"].lower().startswith(".tls") else "DATA")
        sel = h["sel"]
        if sel == SEL_ASSOCIATIVE and 0 < h.get("assoc", 0) <= nsec:
            # a section that goes with another (a function's exception funclets, `.text$x`, and tables,
            # `.xdata$x`): kept once per kept copy of it, so it is virtual when that one is
            sel = heads[h["assoc"] - 1]["sel"]
        virtual = bool(h["ch"] & SCN_COMDAT) and sel != SEL_NODUPLICATES
        name = h["comdat"] if h["ch"] & SCN_COMDAT and h["comdat"] else h["name"]
        if not virtual:
            base, n = name, 1
            while name in names:
                n += 1
                name = "%s#%d" % (base, n)
            names.add(name)
        s = Section(name, cls, virtual, h["size"], len(o.sections))
        s.align = 1 << max(0, ((h["ch"] >> 20) & 0xF) - 1) if (h["ch"] >> 20) & 0xF else 16
        if cls != "BSS" and h["size"]:
            s.data = bytearray(data[h["off"]:h["off"] + h["size"]])
        secs[i + 1] = s
        o.sections.append(s)

    # commons: a virtual BSS segment each
    commons = {}
    for k in order:
        name, val, sec, typ, cls, aux = syms[k]
        if sec == 0 and cls == 2 and val and name not in commons:
            s = Section(name, "BSS", True, val, len(o.sections))
            commons[name] = s
            o.sections.append(s)
            o.publics[name] = (s, 0)

    # publics, externals
    exts = []
    for k in order:
        name, val, sec, typ, cls, aux = syms[k]
        if cls == 2 and sec in secs:
            o.publics.setdefault(name, (secs[sec], val))
        elif cls in (2, 105) and sec == 0 and name not in commons and name not in exts:
            exts.append(name)
    for s in o.sections:
        if s.virtual and s.name not in o.publics:
            o.publics[s.name] = (s, 0)
    o.externals = exts

    # relocations
    for i, h in enumerate(heads):
        s = secs.get(i + 1)
        if s is None or not h["nrel"]:
            continue
        recs = []
        for r in range(h["nrel"]):
            site, si, ty = struct.unpack_from("<IIH", data, h["relo"] + 10 * r)
            name, val, sec, typ, cls, aux = syms.get(si, ("?", 0, 0, 0, 0, b""))
            kind = _KIND.get(ty, "coff%x" % ty)
            stored = struct.unpack_from("<i", s.data, site)[0] if site + 4 <= len(s.data) else 0
            absval = val if sec == -1 else absolutes().get(name) if sec == 0 and cls == 2 else None
            if absval is not None and kind == ABS:
                # an absolute symbol (`mov eax,fs:[__except_list]`): the linker writes its value, no relocation
                struct.pack_into("<I", s.data, site, (stored + absval) & 0xFFFFFFFF)
                continue
            if cls == 105 and sec == 0 and len(aux) >= 4:
                # a weak external (`??_EX@@UAEPAXI@Z`, the vector deleting destructor nobody defines): its
                # default, the tag symbol (`??_GX@@UAEPAXI@Z`, the scalar one)
                tag = syms.get(struct.unpack_from("<I", aux, 0)[0])
                if tag is not None:
                    name, val, sec, cls = tag[0], tag[1], tag[2], tag[4]
            if sec in secs:
                target, addend = secs[sec], stored + val
            elif name in commons:
                target, addend = commons[name], stored
            else:
                target, addend = name, stored
            recs.append((site, kind, target, addend))
        s.records = tuple(recs)
        s.fixups = sorted(recs, key=lambda f: f[0])

    # functions, and the file each is in (the `.file` symbol before it)
    by_sec = {}
    curfile = None
    fileof = {}
    bf = {}                                            # section number -> the .bf line of its function
    last_fn = None
    for k in order:
        name, val, sec, typ, cls, aux = syms[k]
        if cls == 103:                                 # .file: the name in the aux records
            curfile = aux.rstrip(b"\0").decode("latin1") or curfile
        elif (typ & 0x30) == 0x20 and sec in secs and secs[sec].is_code:
            by_sec.setdefault(sec, []).append((val, name, k))
            fileof[k] = curfile
            last_fn = k
        elif cls == 101 and name == ".bf" and sec in secs and len(aux) >= 6:
            bf[(sec, last_fn)] = struct.unpack_from("<H", aux, 4)[0]
    labels = {}
    for k in order:
        name, val, sec, typ, cls, aux = syms[k]
        if cls == 6 and sec in secs and secs[sec].is_code:
            labels.setdefault(sec, []).append((val, name, k))
    for sec, s in secs.items():
        if s.is_code and s.size and sec not in by_sec:
            # a function's exception funclets (`.text$x`): code with labels only, `__unwindfunclet$F$0`, ..
            # and `__ehhandler$F`, each of which the function's code or its tables refer to: one unit each
            fns = labels.get(sec, [])
            by_sec[sec] = fns + ([] if any(v == 0 for v, _, _ in fns) else [(0, s.name, None)])
    for sec, fns in by_sec.items():
        s = secs[sec]
        fns.sort()
        for j, (val, name, k) in enumerate(fns):
            end = fns[j + 1][0] if j + 1 < len(fns) else s.size
            o.procs.append((s, val, end - val, name))

    # line records: (symbol index of the function, 0) opens each function's run
    for i, h in enumerate(heads):
        s = secs.get(i + 1)
        if s is None or not h["nln"]:
            continue
        base, fname = None, None
        for r in range(h["nln"]):
            a, ln = struct.unpack_from("<IH", data, h["lno"] + 6 * r)
            if ln == 0:
                fn = a
                base = bf.get((i + 1, fn))
                fname = fileof.get(fn)
                if base is not None:
                    v = syms.get(fn, (None, 0))[1]
                    o.lines.append((s, v, fname, base))
                continue
            if base is not None:
                o.lines.append((s, a, fname, base + ln))
    for s in o.sections:
        s.data = bytes(s.data)
    for k, s in enumerate(o.sections):
        s.index = k
    if o.source is None:
        o.source = next((f for f in fileof.values() if f), None)
    return o


def _members(data):
    """(name, bytes) of each member of a COFF archive, the linker members and long-name table skipped."""
    i, longnames, out = 8, b"", []
    while i + 60 <= len(data):
        head = data[i:i + 60]
        name = head[:16].decode("latin1").rstrip()
        size = int(head[48:58].decode("latin1").strip() or 0)
        body = data[i + 60:i + 60 + size]
        i += 60 + size + (size & 1)
        if name == "//":
            longnames = body
            continue
        if name in ("/", "/<ECSYMBOLS>/"):
            continue
        if name.startswith("/") and name[1:].isdigit():
            k = int(name[1:])
            e = longnames.find(b"\0", k)
            name = longnames[k:e if e >= 0 else len(longnames)].decode("latin1").rstrip("/\n")
        else:
            name = name.rstrip("/")
        out.append((name, body))
    return out


def _short_import(body):
    return len(body) >= 20 and body[:4] == b"\0\0\xff\xff"


def load(path, data=None):
    """All objects in a COFF object or archive (its short import members define no code: skipped)."""
    if data is None:
        with open(path, "rb") as f:
            data = f.read()
    if data[:8] != b"!<arch>\n":
        return [parse(data, path)]
    out = []
    for name, body in _members(data):
        if _short_import(body) or not is_coff(body):
            continue
        o = parse(body, path, name.replace("\\", "/").rsplit("/", 1)[-1])
        out.append(o)
    return out


def impdefs(path):
    """A Microsoft import library's short import members: {the linker name a call carries: (DLL, the entry
    name or `#ordinal`)}.  An object calls `_GetFocus@0` through a thunk or reads `__imp__GetFocus@0`, the
    address table slot (pe.IAT_KEY + the name); MFC42D.DLL's entries are ordinals."""
    with open(path, "rb") as f:
        data = f.read()
    out = {}
    if data[:8] != b"!<arch>\n":
        return out
    for _, body in _members(data):
        if not _short_import(body):
            continue
        hint, info = struct.unpack_from("<HH", body, 16)
        e = body.index(b"\0", 20)
        sym = body[20:e].decode("latin1")
        dll = body[e + 1:body.index(b"\0", e + 1)].decode("latin1")
        ntype = (info >> 2) & 7
        if ntype == 0:
            entry = "#%d" % hint
        elif ntype == 1:
            entry = sym
        elif ntype == 2:
            entry = sym[1:] if sym[:1] in "?@_" else sym
        else:
            entry = (sym[1:] if sym[:1] in "?@_" else sym).split("@", 1)[0]
        out.setdefault(sym, (dll, entry))
    return out


def aliases(path):
    """{alias: name} of the weak externals a library's object members define with no section of their own:
    OLDNAMES.LIB's `_stricmp` for `__stricmp`, `__imp__stricmp` for `__imp___stricmp`.  The headers declare
    the old names (`stricmp`) and the link takes each to the runtime's entry, so the image imports `_stricmp`
    where the object names `__imp__stricmp`."""
    with open(path, "rb") as f:
        data = f.read()
    out = {}
    if data[:8] != b"!<arch>\n":
        return out
    for _, body in _members(data):
        # OLDNAMES.LIB's members are objects of no machine (0): symbols and nothing else
        if _short_import(body) or len(body) < 20 or struct.unpack_from("<H", body, 0)[0] not in (0, MACHINE_I386):
            continue
        syms = _symbols(body)
        for name, val, sec, typ, cls, aux in syms.values():
            if cls == 105 and sec == 0 and len(aux) >= 4:
                tag = syms.get(struct.unpack_from("<I", aux, 0)[0])
                if tag is not None:
                    out.setdefault(name, tag[0])
    return out
