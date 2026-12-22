#!/usr/bin/env python3
"""Build an OZW672 system definition that recognises the Broetje LMS15 (family 163).

Input : the official Siemens package OZW672_Systemdefinition_V02.36.1.sysdef2
Output: the same package plus two device descriptions for device family 163
        (0xA3), variant 5, derived from the LMS15 description D00C4014 that
        Siemens already ships (family 196, variant 1).

The ready-made result is in sysdef/. Use this script to rebuild it from the
official package, or to check that the published file is exactly that.

Requires Python 3.9+ and a 7-Zip command line tool (7zz, 7z or 7za).
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SOURCE = "D00C4014"  # LMS15, family 196 (0xC4), variant 1 - shipped by Siemens
SOURCE_SHA256 = "16c73e1b5594799f2c1d3434aab8c8377ab338255e2d930c88c3f9d34c9d2cdd"

# Each target is a copy of SOURCE with the two COzwVersionType records in the
# header (lowest and highest supported controller software version) rewritten.
# offset -> new bytes; the source has 00 01 06 at both places.
TARGETS: dict[str, dict[int, bytes]] = {
    # family 163, variant 5, index 0 - widened version range
    "D00A3050": {88: bytes.fromhex("000001"), 119: bytes.fromhex("010001")},
    # family 163, variant 5, index 1 - version 1.8
    "D00A3051": {88: bytes.fromhex("000108"), 119: bytes.fromhex("000108")},
}
EXPECTED_SHA256 = {
    "D00A3050": "8715f9a181ee6a0a07bf4853fb8a10f85ee0aaaf228b082ccf745c3484d32cef",
    "D00A3051": "50521b30043c44047215accf2e22d612275c0df3f742d6d96be94bb6f68fc2bb",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def find_7zip() -> str:
    for name in ("7zz", "7z", "7za"):
        path = shutil.which(name)
        if path:
            return path
    sys.exit("No 7-Zip found. Install 7zz (macOS: brew install sevenzip) or p7zip.")


def patch(src: bytes, changes: dict[int, bytes]) -> bytes:
    out = bytearray(src)
    for offset, new in changes.items():
        if out[offset:offset + len(new)] != bytes.fromhex("000106"):
            sys.exit(f"Unexpected bytes at offset {offset}; is this the 02.36.1 package?")
        out[offset:offset + len(new)] = new
    return bytes(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path, help="official OZW672_Systemdefinition_V02.36.1.sysdef2")
    ap.add_argument("output", type=Path, help="where to write the patched .sysdef2")
    ap.add_argument("--force", action="store_true", help="continue if the LMS15 source description differs")
    args = ap.parse_args()

    if args.output.exists():
        sys.exit(f"{args.output} exists; choose a new name (do not overwrite a file you may be uploading).")
    seven = find_7zip()

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        subprocess.run([seven, "x", "-y", f"-o{work}", str(args.source.resolve())],
                       check=True, stdout=subprocess.DEVNULL)
        sysdef = work / "sysdef"
        version = (sysdef / "sysdata.version").read_text(encoding="utf-8")
        if "<asn>OZW672</asn>" not in version or "<version>36</version>" not in version:
            print("warning: this does not look like the OZW672 02.36 package", file=sys.stderr)

        src = (sysdef / "dd" / f"{SOURCE}.apw").read_bytes()
        if sha256(src) != SOURCE_SHA256:
            msg = f"{SOURCE}.apw differs from the 02.36.1 original"
            if not args.force:
                sys.exit(msg + " (use --force to try anyway)")
            print("warning: " + msg, file=sys.stderr)

        icon = sysdef / "deviceicons" / f"{SOURCE}.png"
        for name, changes in TARGETS.items():
            data = patch(src, changes)
            (sysdef / "dd" / f"{name}.apw").write_bytes(data)
            if icon.exists():
                shutil.copyfile(icon, sysdef / "deviceicons" / f"{name}.png")
            ok = "ok" if sha256(data) == EXPECTED_SHA256[name] else "differs from reference build"
            print(f"{name}.apw  {sha256(data)}  {ok}")

        # The OZW only accepts this exact 7z layout; anything else is
        # rejected as "incompatible version".
        out = args.output.resolve()
        subprocess.run([seven, "a", "-t7z", "-m0=LZMA2:d=2m", "-ms=4m", str(out), "sysdef"],
                       cwd=work, check=True, stdout=subprocess.DEVNULL)
    print(f"written {args.output}")


if __name__ == "__main__":
    main()
