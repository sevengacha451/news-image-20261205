#!/usr/bin/env python3
"""Entry for make.fun's "Sum up 5 December's world news in one image"
bounty (competition news-image-20261205).

The entry is a single picture, entry.png next to this file: a newspaper
front page for Saturday, 5 December 2026. Five stories share the page --
a leaflet-dropping plane over Havana that Cuba calls a flagrant violation
of its airspace; the firing squad execution at Fort Hood that the US
Supreme Court has cleared to go ahead; the fire that killed five people
at Russia's Sarov nuclear research centre; Norway's ousting of the Nobel
Peace Prize committee's chair, a first in 125 years; and Kim Jong Un's
first state visit to China -- above a ticker of the day's other news.

This program does one thing: it copies that picture into the grader's
output directory. Copying the same file twice writes the same bytes
twice, so the two grading runs agree byte for byte.

Run it outside the grader with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

Python 3.13, standard library only; no network, no clock, no randomness.
"""

import os
import shutil
import struct
import sys

# The gate's limits for the picture (see the competition's RULES.txt).
MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

ENTRY_NAME = "entry.png"


def picture_size(head: bytes):
    """Width and height of a PNG or JPEG from its first bytes, else None."""
    png_magic = b"\x89PNG\r\n\x1a\n"
    if head[:8] == png_magic and len(head) >= 24 and head[12:16] == b"IHDR":
        width, height = struct.unpack(">II", head[16:24])
        return width, height
    if len(head) < 3 or head[0:2] != b"\xff\xd8":
        return None
    # Walk the JPEG segments to the first frame header (SOF0..SOF15,
    # skipping DHT, JPG and DAC markers, which carry no frame size).
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        marker = head[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", head[at + 5:at + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", head[at + 2:at + 4])[0]
    return None


def picture_refusals(path: str) -> list:
    """Each gate limit the picture at `path` is past, one line each."""
    size = os.path.getsize(path)
    with open(path, "rb") as handle:
        head = handle.read(4 * 1024 * 1024)
    found = []
    if size > MAX_BYTES:
        found.append(
            f"picture cap: {ENTRY_NAME} is {size:,} bytes "
            f"(max {MAX_BYTES:,})"
        )
    dims = picture_size(head)
    if dims is None:
        found.append(
            f"picture: {ENTRY_NAME} is neither a PNG nor a JPEG whose "
            f"size can be read (by its first bytes, whatever its name says)"
        )
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(
            f"picture cap: {ENTRY_NAME} is {dims[0]}x{dims[1]} pixels "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    elif dims[0] < 1 or dims[1] < 1:
        found.append(
            f"picture cap: {ENTRY_NAME} is {dims[0]}x{dims[1]} pixels "
            "(min 1x1)"
        )
    return found


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, ENTRY_NAME)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, ENTRY_NAME)
    shutil.copyfile(source, target)
    size = os.path.getsize(target)
    with open(target, "rb") as handle:
        dims = picture_size(handle.read(4 * 1024 * 1024))
    print(f"copied {ENTRY_NAME} ({size:,} bytes, "
          f"{dims[0]}x{dims[1]} pixels) to {target}")
    refusals = picture_refusals(target)
    if refusals:
        print(f"main.py: the gate refuses {ENTRY_NAME} "
              f"({len(refusals)} reason{'s' if len(refusals) != 1 else ''}):",
              file=sys.stderr)
        for line in refusals:
            print(f"  {line}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
