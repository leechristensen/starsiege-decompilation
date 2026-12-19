"""The post-link stamp: each field ilink32 fills with the link time or leaves holding whatever its
buffers held, set to the original's value.

ilink32 writes everything else from its input (the objects, libraries, resources and the output
name); these it does not:

  time stamps
    COFF header TimeDateStamp                 the link time
    export directory TimeDateStamp            0 in ours and in the original; stamped all the same
    resource directories' TimeDateStamp       the link time, in every directory of the tree
  uninitialised memory
    section headers: PointerToRelocations, PointerToLinenumbers, NumberOfRelocations,
      NumberOfLinenumbers                     unused in an image; buffer contents on some sections
    import descriptors: TimeDateStamp,
      ForwarderChain                          meaningless for unbound imports; buffer contents
    hint/name pad                             the byte that takes a hint/name entry to an even length
    import thunk pad                          the bytes that take one DLL's group of `jmp [IAT]`
                                              thunks to a multiple of 4 (ilink32 pads code with 0x90;
                                              here it leaves what was in the buffer)
    unwritten _DATA runs                      an assembled module's `dd ?` / `db N dup(?)`: no record
                                              writes them (`buffer_pairs`; found from the link's objects
                                              and map, paired by the original's own operands)
    unwritten _TEXT runs                      a library member's code pad given by an iterated-data
                                              record (the runtime's `xchg bx,bx`, 87 db), which ilink32
                                              does not write (`buffer_pairs`; paired at the member's
                                              original address)

Two links of identical input give the same bytes in all of these but the time stamps (ilink32's
garbage is deterministic), and differ nowhere else; the original's values are as arbitrary.

One kind more is not the linker's but the compiler's, and is counted apart on the `stamp:` line:

  compiler operands                           Borland C++ 5.3's `push imm32` of `_vector_new_ldtc_`'s
                                              destructor mode when there is no destructor: an address
                                              in bcc32's own process, whatever its memory held, which
                                              the runtime never reads to any effect (`_garbage_pairs`,
                                              omf.garbage_operands)

Each field is found by parsing OUR file's own headers and tables (never at an offset taken from the
original's layout), checked to lie where that structure says it does, and paired with the original's
field of the same identity: the same section (index and name), the same DLL, the same resource
directory path, the same imported name.  A field with no counterpart in the original is left alone
and reported.  Nothing outside these fields is written, so the step cannot hide a difference
anywhere else: every other byte is compared by `ssm image` as ilink32 wrote it.
"""
import collections
import struct

from . import image, pe

Field = collections.namedtuple("Field", "key off size kind")     # file offset, bytes; kind: "time stamp" | "uninitialised"

TIME, UNINIT = "time stamp", "uninitialised"
COMPILER = "compiler operand"          # bcc32 5.3's heap garbage in an object (`_garbage_pairs`): not the linker's


class Refused(Exception):
    """A field is not where its structure says: nothing is written."""


def _check(ok, what):
    if not ok:
        raise Refused(what)


def _section_of(p, rva):
    return next(((n, v) for n, v in p.sections if v["VirtualAddress"] <= rva < v["VirtualAddress"] + v["SizeOfRawData"]),
                (None, None))


def _off(p, rva, n, what):
    f = p.fileoff(rva)
    _check(f is not None and p.fileoff(rva + n - 1) == f + n - 1, "%s: RVA 0x%x is not in a section's raw data" % (what, rva))
    return f


def fields(path):
    """The noise fields of one PE, found from its own headers and tables: [Field]."""
    p = image.PE(path)
    raw = p.raw
    out = []
    lfanew = struct.unpack_from("<I", raw, 0x3C)[0]
    _check(raw[lfanew:lfanew + 4] == b"PE\0\0", "no PE signature at 0x%x" % lfanew)

    # COFF header
    off = next(o for n, o, _, _ in p.fields if n == "coff.TimeDateStamp")
    _check(off == lfanew + 8, "COFF TimeDateStamp is not at the PE header + 8")
    out.append(Field("coff.TimeDateStamp", off, 4, TIME))

    # section headers: the four fields an image does not use
    table = lfanew + 24 + p.get("coff.SizeOfOptionalHeader")
    for k, (name, _) in enumerate(p.sections):
        for fn, sz in (("PointerToRelocations", 4), ("PointerToLinenumbers", 4), ("NumberOfRelocations", 2),
                       ("NumberOfLinenumbers", 2)):
            off = next(o for n, o, _, _ in p.fields if n == "sec[%d].%s" % (k, fn))
            _check(table + 40 * k + 24 <= off < table + 40 * k + 36, "sec[%d].%s is not in its section header" % (k, fn))
            out.append(Field("sec[%d] %s %s" % (k, name, fn), off, sz, UNINIT))

    # imports: each descriptor's TimeDateStamp and ForwarderChain; the hint/name pads
    irva, isize = p.dirs[1]
    if irva:
        covered = set()                                 # rvas every import structure occupies
        entries = []                                    # (rva, dll, name) of the hint/name entries
        d = irva
        while True:
            _check(irva <= d and d + 20 <= irva + isize, "import descriptor at 0x%x is outside the import directory" % d)
            ilt, tds, fwd, name, first = struct.unpack_from("<IIIII", p.mem, d)
            covered.update(range(d, d + 20))
            if not name:
                break
            dll = p.cstr(name)
            covered.update(range(name, name + len(dll) + 1))
            o = _off(p, d + 4, 8, "import descriptor %s" % dll)
            out.append(Field("import %s TimeDateStamp" % dll, o, 4, UNINIT))
            out.append(Field("import %s ForwarderChain" % dll, o + 4, 4, UNINIT))
            for arr in {a for a in (ilt, first) if a}:
                k = 0
                while True:
                    e = p.u32(arr + 4 * k)
                    covered.update(range(arr + 4 * k, arr + 4 * k + 4))
                    if not e:
                        break
                    if not e & 0x80000000 and arr == (ilt or first):
                        entries.append((e, dll, p.cstr(e + 2)))
                    k += 1
            d += 20
        for e, dll, nm in entries:
            covered.update(range(e, e + 2 + len(nm) + 1))
        sec_name, sec = _section_of(p, irva)
        for e, dll, nm in entries:
            pad = e + 2 + len(nm) + 1
            if (2 + len(nm) + 1) % 2:                   # the entry's length, not its address: an import
                                                        # table whose names start odd (RemapArt.exe) is
                                                        # packed by length as one that starts even
                key = "hint/name pad %s %s" % (dll, nm)
                _check(pad not in covered, "%s: 0x%x belongs to another import structure" % (key, pad))
                _check(sec is not None and sec["VirtualAddress"] <= pad < sec["VirtualAddress"] + sec["SizeOfRawData"],
                       "%s: outside %s" % (key, sec_name))
                out.append(Field(key, _off(p, pad, 1, key), 1, UNINIT))

    # export directory TimeDateStamp
    erva, esize = p.dirs[0]
    if erva:
        _check(esize >= 40, "export directory shorter than its header")
        out.append(Field("export TimeDateStamp", _off(p, erva + 4, 4, "export directory"), 4, TIME))

    # resource directories' TimeDateStamp, by their path in the tree
    rrva, rsize = p.dirs[2]
    if rrva:
        def walk(o, path):
            _check(o + 16 <= rsize, "resource directory %s is outside the resource directory" % path)
            out.append(Field("resource directory %s TimeDateStamp" % path, _off(p, rrva + o + 4, 4, "resource directory"), 4, TIME))
            nn, ni = struct.unpack_from("<HH", p.mem, rrva + o + 12)
            for i in range(nn + ni):
                nm, sub = struct.unpack_from("<II", p.mem, rrva + o + 16 + 8 * i)
                if sub & 0x80000000:
                    if nm & 0x80000000:
                        q = rrva + (nm & 0x7FFFFFFF)
                        ln = struct.unpack_from("<H", p.mem, q)[0]
                        label = bytes(p.mem[q + 2:q + 2 + 2 * ln]).decode("utf-16le")
                    else:
                        label = str(nm)
                    walk(sub & 0x7FFFFFFF, path + label + "/")
        walk(0, "/")

    # import thunk group pads: after one DLL's run of `jmp [IAT]` thunks, to the next multiple of 4
    if irva:
        img = pe.Image(path)
        _, iat = p.imports()
        th = image.thunks(img, iat)
        starts = {va for va, _ in th}
        for i, (va, (dll, nm)) in enumerate(th):
            end = va + 6
            if end % 4 == 0 or end in starts:
                continue
            nxt = th[i + 1][0] if i + 1 < len(th) else None
            pad = (end + 3) & ~3
            key = "thunk pad after %s %s" % (dll, nm)
            _check(nxt is None or nxt == pad, "%s: the next thunk is at 0x%x, not at the next multiple of 4" % (key, nxt or 0))
            _check(img.in_text(end) and img.in_text(pad - 1), "%s: outside .text" % key)
            _check(not img.relocs_in(end - 3, pad - end + 3), "%s: a relocated operand reaches into it" % key)
            out.append(Field(key, _off(p, end - img.base, pad - end, key), pad - end, UNINIT))
    return out


def pair(ours, original):
    """[(our Field, the original's Field or None)]: by key, sizes equal."""
    g = {f.key: f for f in fields(original)}
    out = []
    for f in fields(ours):
        h = g.get(f.key)
        out.append((f, h if h is not None and h.size == f.size else None))
    return out


def buffer_pairs(cfg, exe, original):
    """The bytes of a module's _DATA that no enumerated-data record writes (an assembled module's `dd ?` and
    `db N dup(?)`: `omf.Section.unwritten`), each run paired with the same run of the same module in the
    original: [(our Field, the original's Field or None)].  ilink32 leaves there what its buffer held: in
    the original, the raw (unrelocated) _DATA of other library members, two modules holding the same copy
    (reference/image/README.md, "The unwritten bytes"); ours, zeros.

    Our runs come from our own link: the objects' records and the map's place of each module (never an
    address read from the original's layout).  The original's place of a module's _DATA is what the
    original's own code says: each relocated operand of the module's .text that points into its _DATA in
    ours, read at the same offset of the module's code in the original (its address from state/), less the
    operand's offset into the segment; all of them must agree, else the module's runs have no counterpart
    and are left as linked.  Each run is checked to lie inside its module's _DATA and .data's raw bytes, and
    to hold no relocated operand in either file.  No map next to exe (a copy): none."""
    import os
    from . import link
    out_dir = os.path.dirname(os.path.abspath(exe))
    mapfile = link.map_path(cfg, out_dir)
    if not os.path.exists(mapfile) or not os.path.exists(os.path.join(out_dir, link.TOKENS)):
        return []
    rows, _, _ = image._layout(cfg, out_dir, mapfile)
    lay = link.data_layout(cfg, out_dir)
    text = {r[2]: r for r in rows["_TEXT"]}
    data = {r[2]: r for r in rows["_DATA"]}
    io, ig = pe.Image(exe), pe.Image(original)
    po, pg = image.PE(exe), image.PE(original)
    out = []
    for key, segs in sorted(lay.items()):
        runs, pos = [], None
        if key not in data:
            continue
        dva, dln = data[key][0], data[key][1]
        pos = dva
        for kind, name, size, s in segs.get("_DATA", []):
            runs += [(pos + a, pos + b) for a, b in s.unwritten]
            pos += size
        if not runs:
            continue
        base = set()
        t = text.get(key)
        if t is not None and t[3] is not None:
            tva, tln, _, tg = t
            for v in range(tva, tva + tln - 3):
                if not io.reloc[v - io.base]:
                    continue
                x = struct.unpack_from("<I", io.mem, v - io.base)[0]
                if dva <= x < dva + dln:
                    w = v - tva + tg
                    base.add(struct.unpack_from("<I", ig.mem, w - ig.base)[0] - (x - dva)
                             if ig.reloc[w - ig.base] else None)     # no operand there: no agreement
        gbase = base.pop() if len(base) == 1 else None    # None also when the one value is None
        for a, b in runs:
            fk = "unwritten %s _DATA +0x%x" % (key, a - dva)
            _check(dva <= a < b <= dva + dln, "%s: outside the module's _DATA" % fk)
            _check(not any(io.reloc[v - io.base] for v in range(a - 3, b)), "%s: a relocated operand reaches into it" % fk)
            f = Field(fk, _off(po, a - io.base, b - a, fk), b - a, UNINIT)
            h = None
            if gbase is not None:
                ga = gbase + (a - dva)
                if not any(ig.reloc[v - ig.base] for v in range(ga - 3, ga + (b - a))):
                    h = Field(fk, _off(pg, ga - ig.base, b - a, fk + " (original)"), b - a, UNINIT)
            out.append((f, h))
    out += _code_pairs(cfg, out_dir, rows, io, ig, po, pg)
    out += _garbage_pairs(cfg, out_dir, rows, io, ig, po, pg)
    return out


def _garbage_pairs(cfg, out_dir, rows, io, ig, po, pg):
    """The operands Borland C++ 5.3 writes from its own heap (`omf.garbage_operands`: `_vector_new_ldtc_`'s
    destructor mode when there is no destructor, which the runtime never reads to any effect), each paired
    with the same operand of the same function in the original: [(our Field, the original's Field or None)].
    These the COMPILER leaves, not the linker, so they are a kind of their own (`COMPILER`), counted apart.

    Found from our link only: each site of our objects (never an address read from the original), its
    segment where the link lays it out (`relocs.places`, from the map), checked to lie inside its module's
    row of the map's `_TEXT`, with no relocated operand in the four bytes or the three before, the ctor's
    operand after it relocated, and the instruction bytes around it `6a 00 68 [....] 68`.  The original's
    place is the function's own original address (state/functions.tsv: the row of the same module and
    symbol) plus the same offset into the function; there the same instruction bytes and the same
    relocation pattern must hold, else the site has no counterpart and is left as linked."""
    import os
    from . import link, match, relocs
    objs = link._link_objects(cfg, out_dir)
    if not any(s.garbage for _, os_ in objs for o in os_ for s in o.sections):
        return []
    place = relocs.places(cfg, out_dir, objs)
    mods = {}
    for va, ln, key, og in rows["_TEXT"]:
        mods.setdefault(key, (va, ln))
    orig = {}
    try:
        with open(os.path.join(cfg.state, "functions.tsv")) as f:
            for line in f:
                p = line.rstrip("\n").split("\t")
                if len(p) >= 5 and p[0].startswith("0x"):
                    orig.setdefault((p[3], p[4]), int(p[0], 16))
    except OSError:
        pass

    def frame(img, v):
        m = img.mem
        b = v - img.base
        return (bytes(m[b - 3:b]) == b"\x6a\x00\x68" and m[b + 4] == 0x68 and img.reloc[b + 5]
                and not any(img.reloc[x - img.base] for x in range(v - 3, v + 4)))
    out = []
    for key, os_ in objs:
        stem = os.path.splitext(key)[0]
        for o in os_:
            if not any(s.garbage for s in o.sections):
                continue
            units = [u for u in match.split_units(o) if u.is_code]
            for s in o.sections:
                for a, b in s.garbage:
                    u = next((u for u in units if u.sec is s and u.off <= a and b <= u.off + u.size), None)
                    name = u.name if u is not None else "%s+0x%x" % (s.name, a)
                    fk = "compiler operand %s %s +0x%x" % (key, name, a - (u.off if u is not None else 0))
                    base = place.get(id(s))
                    if base is None:
                        continue                    # a segment nothing reaches: ilink32 discards it, no bytes
                    _check(key in mods, "%s: its module has no row in the map's _TEXT" % fk)
                    va = base + a
                    mva, mln = mods[key]
                    _check(mva <= va and va + 4 <= mva + mln, "%s: outside the module's _TEXT in the map" % fk)
                    _check(frame(io, va), "%s: not `6a 00 68 <operand> 68 <relocated>` with no relocation on it" % fk)
                    f = Field(fk, _off(po, va - io.base, 4, fk), 4, COMPILER)
                    h = None
                    start = None
                    if u is not None:
                        # a virtual segment's name is a global symbol: state/ lists a template instance's
                        # (an inline's, a type descriptor's) under `-`, a 5.3 unit's own function under its module
                        start = orig.get((stem, u.name)) or (orig.get(("-", u.name)) if s.virtual else None)
                    if start is not None:
                        g = start + (a - u.off)
                        if ig.in_text(g - 3) and ig.in_text(g + 8) and frame(ig, g):
                            h = Field(fk, _off(pg, g - ig.base, 4, fk + " (original)"), 4, COMPILER)
                    out.append((f, h))
    return out


def _code_pairs(cfg, out_dir, rows, io, ig, po, pg):
    """The bytes of a module's _TEXT segment that no enumerated-data record writes: a library member's pad
    given by an iterated-data record (the 5.02 runtime's `xchg bx,bx` between two functions: RAND.C,
    SETARGV.C), which ilink32 does not write; it leaves its buffer there, in ours another member's raw code
    at the same offset (RemapArt.exe: QSORT.C's at SETARGV.C's +0x192 and +0x221).  Each run is paired
    with the same run of the same module at its original address (`image._layout`: from state/), checked
    to lie inside the module's row in the map and to hold no relocated operand in either file.  The
    objects are the link's own and the members of the runtime library ilink32 pulls by itself."""
    import os
    from . import link, omf
    objs = dict(link._link_objects(cfg, out_dir))
    runtime = {}
    for lib, rt in link.libraries(cfg):
        if rt:
            for name, blob in link.lib_members(lib):
                runtime.setdefault("%s:%s" % (os.path.basename(lib), name), blob)
    out = []
    for va, ln, key, og in rows["_TEXT"]:
        if key in objs:
            os_ = objs[key]
        elif key in runtime:
            os_ = [omf.parse(runtime[key], key)[0]]
        else:
            continue
        text = [s for o in os_ for s in o.sections if s.cls == "CODE" and not s.virtual]
        if len(text) != 1 or not text[0].unwritten:
            continue
        for a, b in text[0].unwritten:
            fk = "unwritten %s _TEXT +0x%x" % (key, a)
            _check(0 <= a < b <= ln, "%s: outside the module's _TEXT" % fk)
            _check(not any(io.reloc[v - io.base] for v in range(va + a - 3, va + b)),
                   "%s: a relocated operand reaches into it" % fk)
            f = Field(fk, _off(po, va + a - io.base, b - a, fk), b - a, UNINIT)
            h = None
            if og is not None and not any(ig.reloc[v - ig.base] for v in range(og + a - 3, og + b)):
                h = Field(fk, _off(pg, og + a - ig.base, b - a, fk + " (original)"), b - a, UNINIT)
            out.append((f, h))
    return out


def all_pairs(cfg, exe, original):
    """`pair`'s header and table fields, then `buffer_pairs`."""
    return pair(exe, original) + (buffer_pairs(cfg, exe, original) if cfg is not None else [])


def stamp(exe, original, cfg=None):
    """Write the original's value into each noise field of exe.  -> summary dict; raises Refused (and
    writes nothing) when a field is not where its structure says."""
    pairs = all_pairs(cfg, exe, original)
    with open(original, "rb") as f:
        g = f.read()
    with open(exe, "rb") as f:
        o = bytearray(f.read())
    nbytes = changed = 0
    cbytes = cchanged = 0                               # the compiler's operands, counted apart
    unpaired = []
    kinds = collections.Counter()
    for f, h in pairs:
        if h is None:
            unpaired.append(f.key)
            continue
        new = g[h.off:h.off + h.size]
        d = sum(1 for a, b in zip(o[f.off:f.off + f.size], new) if a != b)
        o[f.off:f.off + f.size] = new
        if f.kind == COMPILER:
            cbytes += f.size
            cchanged += d
        else:
            nbytes += f.size
            changed += d
        kinds[f.kind] += 1
    with open(exe, "r+b") as f:
        f.write(o)
    linker = {k: n for k, n in kinds.items() if k != COMPILER}
    return {"fields": sum(linker.values()), "bytes": nbytes, "changed": changed, "kinds": linker, "unpaired": unpaired,
            "compiler": {"fields": kinds[COMPILER], "bytes": cbytes, "changed": cchanged}}


def line(s):
    c = s.get("compiler") or {}
    return ("stamp: %d fields, %d bytes set to the original's (%s); %d bytes changed%s%s" % (
        s["fields"], s["bytes"], ", ".join("%d %s" % (n, k) for k, n in sorted(s["kinds"].items())), s["changed"],
        "; and %d compiler operand%s (bcc32's own garbage: `_vector_new_ldtc_`'s destructor mode with no destructor), "
        "%d bytes set to the original's, %d changed" % (c["fields"], "" if c["fields"] == 1 else "s", c["bytes"], c["changed"])
        if c.get("fields") else "",
        "; %d with no counterpart in the original, left as linked: %s" % (len(s["unpaired"]), ", ".join(s["unpaired"][:4]))
        if s["unpaired"] else ""))
