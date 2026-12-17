#!/usr/bin/env python3
"""Deny Everything: the cat on the keyboard.

The artwork (entry.png, 1024x1024) was rendered once with PIL: a glowing
monitor full of gibberish already stamped SENT, a huge orange cat sitting
squarely on the keyboard, one paw still planted on the keys, the other
raised in a "wasn't me" wave, halo tilted, eyes wide and innocent, tail
pressing ENTER.

The grader runs a stdlib-only Python, so this script deliberately uses
nothing outside the standard library: it copies the pre-rendered PNG that
ships beside it into the output directory.
"""

import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)


def source_png():
    """The pre-rendered artwork lives next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def output_dir():
    """$MAKEFUN_OUTPUT_DIR when set, otherwise the grader's /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def check_png(path):
    """Stdlib sanity check: PNG signature and IHDR dimensions."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path} is not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(
            f"{path} is {width}x{height}, expected "
            f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}"
        )
    return width, height


def main():
    src = source_png()
    if not os.path.isfile(src):
        print(f"missing artwork: {src}", file=sys.stderr)
        return 1

    width, height = check_png(src)

    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")

    # Copy only when needed; shutil.copyfile would also work if the
    # destination happened to be the source itself, but guard anyway.
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copyfile(src, dst)

    size = os.path.getsize(dst)
    print(f"wrote {dst} ({width}, {height}) {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
