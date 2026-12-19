"""The original executable as a flat, VA-addressed image plus its exact set of relocation sites.

The .reloc table is ground truth for which four-byte fields hold absolute addresses, so an operand
never has to be guessed at: a site is an address if and only if the linker recorded it.
"""
import os
import struct

# The libraries whose IMPDEF records give each imported entry the name our objects call it by
# (config.Config sets them: BC5/LIB/import32.lib, then the build's own libraries, of which those that
# import, cw32mti.lib for the runtime DLL, give names and the rest none).  Without them an import is named
# by its entry name.
IMPORT_LIBS = []
_IMPDEFS = {}


def _impdefs(path):
    if path not in _IMPDEFS:
        from . import coff, omf
        if not os.path.exists(path):
            _IMPDEFS[path] = {}
        else:
            with open(path, "rb") as f:
                ms = f.read(8) == b"!<arch>\n"          # a Microsoft import library (short import members)
            _IMPDEFS[path] = coff.impdefs(path) if ms else omf.impdefs(path)
    return _IMPDEFS[path]


_ALIASES = {}


def _aliases(path):
    """A Microsoft library's weak-external aliases (coff.aliases); {} for any other file."""
    if path not in _ALIASES:
        from . import coff
        _ALIASES[path] = {}
        if os.path.exists(path):
            with open(path, "rb") as f:
                if f.read(8) == b"!<arch>\n":
                    _ALIASES[path] = coff.aliases(path)
    return _ALIASES[path]


# The key an operand pointing at an import's address table slot is judged by: the linker name with this
# prefix (`__imp__cout`), apart from the name's thunk, which a call or an address taken points at.
IAT_KEY = "__imp_"


class Image:
    def __init__(self, path):
        with open(path, "rb") as f:
            raw = f.read()
        pe = struct.unpack_from("<I", raw, 0x3C)[0]
        nsec = struct.unpack_from("<H", raw, pe + 6)[0]
        opt = pe + 24
        optsize = struct.unpack_from("<H", raw, pe + 20)[0]
        self.base = struct.unpack_from("<I", raw, opt + 28)[0]
        self.sections = []
        hi = 0
        for k in range(nsec):
            h = opt + optsize + 40 * k
            name = raw[h:h + 8].rstrip(b"\0").decode()
            vsize, rva, rsize, roff = struct.unpack_from("<IIII", raw, h + 8)
            self.sections.append((name, self.base + rva, vsize, rsize, roff))
            hi = max(hi, rva + max(vsize, rsize))
        self.lo = self.base
        self.hi = self.base + hi
        mem = bytearray(hi)
        for name, va, vsize, rsize, roff in self.sections:
            mem[va - self.base:va - self.base + rsize] = raw[roff:roff + rsize]
        self.mem = bytes(mem)
        sec = {s[0]: s for s in self.sections}
        self.text = (sec[".text"][1], sec[".text"][1] + sec[".text"][2])
        self.import_dir = struct.unpack_from("<I", raw, opt + 96 + 8)[0]   # data directory 1: the imports
        self._thunks = None
        self._names = None
        self.data = (sec[".data"][1], sec[".data"][1] + sec[".data"][2])
        # Microsoft's link (6.00) puts the constants (string literals, virtual tables) in an .rdata before
        # .data; a data unit is searched in both.  ilink32 (2.25) writes .data first, and .rdata holds
        # only its debug directory there.
        self.linker = struct.unpack_from("<BB", raw, opt + 2)
        self.microsoft = self.linker[0] >= 6
        if self.microsoft and ".rdata" in sec and sec[".rdata"][1] < sec[".data"][1]:
            self.data = (sec[".rdata"][1], self.data[1])
        # relocation sites: a byte flag per image byte and a prefix count for O(1) range queries
        flag = bytearray(hi)
        _, rva, vsize, rsize, roff = sec[".reloc"]
        j, end = roff, roff + min(vsize, rsize)
        while j + 8 <= end:
            page, size = struct.unpack_from("<II", raw, j)
            if size < 8:
                break
            for k in range(j + 8, j + size, 2):
                e = struct.unpack_from("<H", raw, k)[0]
                if e >> 12 == 3:
                    flag[page + (e & 0xFFF)] = 1
            j += size
        self.reloc = bytes(flag)
        self.nreloc = flag.count(1)
        self.ilt = self._ilt()

    ILT_MIN = 8               # `jmp` entries in a row, from the head of .text, that make an incremental-link table

    def _ilt(self):
        """{thunk va: the function it jumps to} of an incrementally linked image (Microsoft's link
        /incremental:yes): .text opens with a table of `jmp rel32` entries, one per function the link may
        move, after a few `int3`s, and every call or pointer to such a function in the image points at its
        entry.  A unit's operand is followed through it (`follow`).  {} for an image without one (every
        Borland image: c0w32's code opens .text)."""
        lo, hi = self.text
        m, b = self.mem, self.base
        o = lo - b
        while o < hi - b and m[o] == 0xCC:
            o += 1
        out = {}
        while o + 5 <= hi - b and m[o] == 0xE9:
            t = o + 5 + struct.unpack_from("<i", m, o + 1)[0] + b
            if not lo <= t < hi:
                break
            out[o + b] = t
            o += 5
        return out if len(out) >= self.ILT_MIN else {}

    def follow(self, va):
        """va, or the function an incremental-link thunk at va jumps to."""
        return self.ilt.get(va, va)

    def off(self, va):
        return va - self.base

    def bytes_at(self, va, n):
        return self.mem[va - self.base:va - self.base + n]

    def u32(self, va):
        return struct.unpack_from("<I", self.mem, va - self.base)[0]

    def i32(self, va):
        return struct.unpack_from("<i", self.mem, va - self.base)[0]

    def relocs_in(self, va, n):
        o = va - self.base
        return self.reloc.count(1, o, o + n)

    def is_reloc(self, va):
        return self.reloc[va - self.base] == 1

    def in_text(self, va):
        return self.text[0] <= va < self.text[1]

    def in_image(self, va):
        return self.lo <= va < self.hi

    def imports(self):
        """{IAT slot va: (DLL, entry name or `#ordinal`)} from the import directory."""
        out = {}
        d = self.import_dir
        while d:
            ilt, _, _, name, first = struct.unpack_from("<IIIII", self.mem, d)
            if not name:
                break
            dll = self.mem[name:self.mem.index(0, name)].decode("latin1")
            k = 0
            while True:
                e = struct.unpack_from("<I", self.mem, (ilt or first) + 4 * k)[0]
                if not e:
                    break
                if e & 0x80000000:
                    entry = "#%d" % (e & 0xFFFF)
                else:
                    entry = self.mem[e + 2:self.mem.index(0, e + 2)].decode("latin1")
                out[self.base + first + 4 * k] = (dll, entry)
                k += 1
            d += 20
        return out

    def import_names(self):
        """{IAT slot va: (DLL, entry, [linker names])}: the names the import libraries give each entry
        (`SearchPathA`; `_wsprintfA` for USER32's wsprintfA), first the one equal to the entry, then the
        entry name itself: the names our objects' references carry, so both sides print alike."""
        if self._names is not None:
            return self._names
        names, defs = {}, {}
        for lib in IMPORT_LIBS:
            for internal, (dll, entry) in _impdefs(lib).items():
                defs.setdefault(internal, (dll, entry))
                k = names.setdefault((dll.lower(), entry), [])
                if internal not in k:
                    k.append(internal)
        if self.microsoft:
            # OLDNAMES.LIB's weak externals: `stricmp` is the runtime's `_stricmp` entry
            for lib in IMPORT_LIBS:
                for alias, name in _aliases(lib).items():
                    if name in defs and alias not in defs:
                        k = names[(defs[name][0].lower(), defs[name][1])]
                        if alias not in k:
                            k.append(alias)
        out = {}
        for slot, (dll, entry) in self.imports().items():
            known = sorted(names.get((dll.lower(), entry), []), key=lambda n: (n != entry, n))
            if entry not in known and not entry.startswith("#") and not self.microsoft:
                # an object naming the entry itself (a .asm source's `wsprintfA`); never in a Microsoft image,
                # whose objects name every import by its decorated name (`_exit` is MSVCRTD's `exit`, and
                # the entry `_exit` is `__exit`'s)
                known.append(entry)
            out[slot] = (dll, entry, known)
        self._names = out
        return out

    def import_thunks(self):
        """{thunk va: (DLL, entry, [linker names])}: each `jmp dword ptr [IAT slot]` in .text whose operand is a
        relocation site holding an IAT slot (ilink32 emits one per imported entry), named as `import_names`."""
        if self._thunks is not None:
            return self._thunks
        iat = self.import_names()
        out = {}
        lo, hi = self.text
        mem, base = self.mem, self.base
        i = mem.find(b"\xff\x25", lo - base, hi - base)
        while i >= 0:
            slot = struct.unpack_from("<I", mem, i + 2)[0]
            if self.reloc[i + 2] and slot in iat:
                out[base + i] = iat[slot]
            i = mem.find(b"\xff\x25", i + 1, hi - base)
        self._thunks = out
        return out

    def slot_names(self):
        """{IAT_KEY + linker name: IAT slot va}: where a variable imported from a DLL (`cout`, declared
        `__import`) is read through, for the operands ilink32 points at the slot (omf.Obj.import_flags)."""
        return {IAT_KEY + n: va for va, (_, _, ns) in self.import_names().items() for n in ns}

    def thunk_names(self):
        """{linker name: thunk va} for every import thunk (several names may share one thunk)."""
        return {n: va for va, (_, _, ns) in self.import_thunks().items() for n in ns}
