"""Front page for Saturday, 5 December 2026, entered in make.fun's
news-image-20261205 bounty: "Sum up 5 December's world news in one image".

The picture itself, entry.png beside this file, is the entry: a newspaper
front page for 5 December 2026. Its five stories are a leaflet-dropping
plane over Havana that Cuba calls a flagrant violation of its airspace;
the firing-squad execution at Fort Hood the US Supreme Court has cleared
to go ahead; the fire that killed five people at Russia's Sarov nuclear
research centre; Norway's removal of the Nobel Peace Prize committee's
chair, a first in 125 years; and Kim Jong Un's first state visit to
China. A ticker along the foot carries the day's other news.

This program only carries that picture into the grader's output folder.
It writes the same bytes every time it runs, so the two grading runs
agree with each other.

Try it outside the grader with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

Python 3.13, standard library only; no network, no clock, no randomness.
"""

import struct
import sys
from os import environ
from pathlib import Path
from shutil import copyfile

LIMIT_BYTES = 1_048_576
LIMIT_SIDE = 1024
NAME = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(blob):
    """Dimensions of a PNG from its opening bytes, or None."""
    if len(blob) < 24:
        return None
    if blob[:8] != PNG_SIGNATURE or blob[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", blob[16:24])
    return width, height


def jpeg_dimensions(blob):
    """Dimensions of a JPEG from its opening bytes, or None."""
    if len(blob) < 2 or blob[:2] != b"\xff\xd8":
        return None
    cursor = 2
    while cursor + 9 < len(blob) and blob[cursor] == 0xFF:
        marker = blob[cursor + 1]
        if marker == 0xFF:
            cursor += 1
            continue
        if marker == 0x01 or 0xD0 <= marker <= 0xD8:
            cursor += 2
            continue
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            rows, cols = struct.unpack(">HH", blob[cursor + 5:cursor + 9])
            return cols, rows
        if marker in (0xD9, 0xDA):
            return None
        cursor += 2 + struct.unpack(">H", blob[cursor + 2:cursor + 4])[0]
    return None


def dimensions(blob):
    """Dimensions of a PNG or JPEG from its opening bytes, or None."""
    found = png_dimensions(blob)
    if found is not None:
        return found
    return jpeg_dimensions(blob)


def problems(blob):
    """Gate limits the picture in `blob` breaks, one message each."""
    issues = []
    if len(blob) > LIMIT_BYTES:
        issues.append(
            f"{NAME} is {len(blob):,} bytes, over the {LIMIT_BYTES:,} byte cap"
        )
    size = dimensions(blob[:4 * 1024 * 1024])
    if size is None:
        issues.append(
            f"{NAME} is neither a PNG nor a JPEG whose size can be read"
        )
    elif size[0] > LIMIT_SIDE or size[1] > LIMIT_SIDE:
        issues.append(
            f"{NAME} is {size[0]}x{size[1]} pixels, over the "
            f"{LIMIT_SIDE}x{LIMIT_SIDE} cap"
        )
    elif size[0] < 1 or size[1] < 1:
        issues.append(f"{NAME} is {size[0]}x{size[1]} pixels (min 1x1)")
    return issues


def main():
    folder = Path(__file__).resolve().parent
    source = folder / NAME
    out_folder = Path(environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_folder.mkdir(parents=True, exist_ok=True)
    target = out_folder / NAME
    copyfile(source, target)
    blob = target.read_bytes()
    found = problems(blob)
    size = dimensions(blob[:4 * 1024 * 1024])
    summary = f"wrote {NAME} ({len(blob):,} bytes"
    if size:
        summary += f", {size[0]}x{size[1]} pixels"
    summary += f") to {target}"
    print(summary)
    if found:
        print(f"{NAME} breaks {len(found)} gate limit(s):", file=sys.stderr)
        for issue in found:
            print(f"  {issue}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
