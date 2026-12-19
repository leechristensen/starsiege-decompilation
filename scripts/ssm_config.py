#!/usr/bin/env python3
"""Write an ssm config for one build variant beside ./ssm.json, from the machine's tool paths.

    python3 scripts/ssm_config.py VARIANT --bc DIR --wine-template DIR [--tasm DIR] [--work DIR] [--out FILE]
                                  [--bcb3 DIR] [--vc6 DIR] [--masm DIR]

VARIANT is one of VARIANTS: the originals to compare with and the flags that build them.  The variants
differ in one file's flags (`file_flags`), so every other object is the same and the object cache
serves both.  One config serves every release the tree builds: `exe` is the variant's 1.003, and each
entry of ssm.json's `builds` (`bin/ssm --build 1004`, or SSM_BUILD=1004) gets the variant's original of
that release.  A release that has one variant only (1.000 and 1.002, Dynamix's) keeps its own original
and its own `file_flags`, and a build that is another program (`mstrsvr`, the studio's tools) keeps its
own original and gets an empty `file_flags`, which keeps the variant's flags out of it: those are the
same builds whichever variant's config is used.  `${SSM_BC}` in a build's `libs` is its compiler tree,
resolved by ssm itself.  The tools built by other compilers need their trees: `--bcb3` (C++Builder 3's
Borland C++ 5.3), `--vc6` (Visual C++ 6.0) and `--masm` (MASM 6.11d); a build whose tree is not given
says so when it is used, and the others work without it.  The config is written in the repository's root (ssm takes the root from the config's
directory; ssm.*.json is ignored by git), ssm.<VARIANT>.json unless --out says otherwise; point
SSM_CONFIG at it.  It also downloads the prebuilt engine libraries the link needs
(scripts/fetch_libs.py).  Used by the CI workflow and the Dockerfile's ssm-config.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_libs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# variant: {file under src: flags}; its originals are reference/exe/Starsiege_<release>_<variant>.exe
# (reference/exe/README.md)
VARIANTS = {
    "ssp": {},
    "dynamix": {"engine/Dgfx/code/glLoader.cpp": "-DSTARSIEGE_DYNAMIX"},
}
DEFAULT_RELEASE = "1003"                 # the build ssm.json's own keys describe


def original(release, variant):
    return "reference/exe/Starsiege_%s_%s.exe" % (release, variant)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("variant", choices=sorted(VARIANTS))
    ap.add_argument("--bc", required=True, help="Borland C++ 5.02's directory")
    ap.add_argument("--wine-template", required=True, help="the wine prefix ssm copies from")
    ap.add_argument("--tasm", help="Turbo Assembler's directory (default: TASM beside --bc)")
    ap.add_argument("--work", help="ssm's scratch (default: /dev/shm/ssm-<uid>/<checkout>)")
    ap.add_argument("--bcb3", help="C++Builder 3's Borland C++ 5.3 (BIN, LIB, INCLUDE): the 5.3 tool builds")
    ap.add_argument("--vc6", help="Visual C++ 6.0 (VC98/, MSDEV98/): matilda2 and zed")
    ap.add_argument("--masm", help="MASM 6.11d (BIN/ML.EXE): matilda2's and zed's assembly sources")
    ap.add_argument("--out", help="the config to write (default: ssm.VARIANT.json in the root)")
    a = ap.parse_args()

    exe, file_flags = original(DEFAULT_RELEASE, a.variant), VARIANTS[a.variant]
    bc = os.path.abspath(a.bc)
    with open(os.path.join(ROOT, "ssm.json")) as f:
        c = json.load(f)
    c["exe"] = exe
    for release, b in c.get("builds", {}).items():
        if b.get("exe") == original(release, "ssp"):      # a release of the game in both variants
            b["exe"] = original(release, a.variant)
        elif not b.get("exe", "").startswith("reference/exe/"):
            b.setdefault("file_flags", {})                # another program: the variant's flags stay out
    c["bc"] = bc
    for k in ("bcb3", "vc6", "masm"):
        if getattr(a, k):
            c[k] = os.path.abspath(getattr(a, k))
    fetch_libs.fetch()
    c["wine_template"] = os.path.abspath(a.wine_template)
    if a.tasm:
        c["tasm"] = os.path.abspath(a.tasm)
    if a.work:
        c["work"] = a.work
    if file_flags:
        c["file_flags"] = dict(c.get("file_flags", {}), **file_flags)
    c.pop("kuna", None)
    out = a.out or os.path.join(ROOT, "ssm.%s.json" % a.variant)
    if os.path.dirname(os.path.abspath(out)) != ROOT:
        sys.exit("ssm_config: %s must be in the repository's root (%s)" % (out, ROOT))
    with open(out, "w") as f:
        json.dump(c, f, indent=1)
    print("ssm_config: %s (%s) -> %s" % (a.variant, ", ".join(
        [exe] + [b["exe"] for _, b in sorted(c.get("builds", {}).items())]), out))


if __name__ == "__main__":
    main()
