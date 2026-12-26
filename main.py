#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

Writes the entry picture to /output/entry.png. The picture is a real
binary PNG shipped in this repository (entry.png, 1024x1024, under the
1 MiB gate); this program validates it and copies it to the grader's
output folder. Standard library only, so it runs in the pinned grader
image with no Pillow and no network.
"""

import hashlib
import json
import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_dimensions(path):
    """Return (width, height) read from the PNG IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError("entry.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        print("missing entry.png beside main.py", file=sys.stderr)
        return 1

    size = os.path.getsize(source)
    width, height = png_dimensions(source)
    if size > MAX_BYTES:
        print(f"entry.png is {size} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"entry.png is {width}x{height}, over 1024x1024", file=sys.stderr)
        return 1

    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    shutil.copyfile(source, destination)
    if os.path.getsize(destination) != size:
        print("copied entry.png changed size in transit", file=sys.stderr)
        return 1
    with open(source, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()

    dossier = {
        "title": "Wordless Standoff: Robot Vacuum vs. One Stubborn Sock",
        "scene": (
            "A round robot vacuum in a tiny cowboy hat faces one upright "
            "striped sock across a dust-bunny tumbleweed on a living-room "
            "rug; the sock's wall shadow is a tall gunslinger drawing on "
            "the vacuum, whose own shadow cowers. No words in the image."
        ),
        "image": {
            "file": "entry.png",
            "width": width,
            "height": height,
            "bytes": size,
            "sha256": digest,
        },
    }
    with open(os.path.join(output_dir, "dossier.json"), "w", encoding="utf-8") as handle:
        json.dump(dossier, handle, indent=2)
        handle.write("\n")

    print(f"wrote {destination} ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
