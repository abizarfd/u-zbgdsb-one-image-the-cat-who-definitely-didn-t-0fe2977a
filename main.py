"""One Image: The Cat Who Definitely Didn't Touch the Sofa.

The entry is a single picture (cat.png, generated from an original prompt
written for this competition): a chubby orange tabby sits beside a teal
sofa wearing a face of complete innocence -- huge round eyes glancing
away, paws pressed together, one paw raised as if to swear an oath --
while the sofa gives it away: parallel claw tears with stuffing bursting
out, a cat-shaped dent in the seat cushion, orange fur tufts everywhere,
and a toppled cushion on the rug. No text, no caption, no panels.

This program copies that image to the output path the gate reads and
validates the copy against the published gate: a whole PNG, at most
1 MiB, at most 1024x1024 pixels.
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576  # 1 MiB
MAX_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
DEFAULT_OUTPUT = "/output/entry.png"


def source_path():
    """The shipped image sits beside this file in the repository."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "cat.png")


def output_path():
    """OUTPUT_PATH overrides the gate's default /output/entry.png."""
    return os.environ.get("OUTPUT_PATH") or DEFAULT_OUTPUT


def png_dimensions(data):
    """Read (width, height) from the IHDR chunk of a PNG byte string."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG: bad signature")
    # IHDR is the first chunk: 8 signature + 4 length + 4 type, then
    # width and height as big-endian uint32.
    if data[12:16] != b"IHDR":
        raise ValueError("not a PNG: first chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(path):
    """Check the file at path against the gate; return (w, h, nbytes)."""
    with open(path, "rb") as fh:
        data = fh.read()
    nbytes = len(data)
    if nbytes == 0:
        raise ValueError("empty file")
    if nbytes > MAX_BYTES:
        raise ValueError(f"too large: {nbytes} bytes > {MAX_BYTES}")
    width, height = png_dimensions(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"too big: {width}x{height} > {MAX_SIDE}x{MAX_SIDE}")
    if width == 0 or height == 0:
        raise ValueError("zero dimension")
    return width, height, nbytes


def audit(path):
    """One-line evidence summary: gate margins plus a content hash.

    The innocent cat swears it never touched the sofa; this audit is
    the cushion's side of the story, in numbers: how far inside the
    byte and pixel caps the file sits, and a sha256 so two runs can be
    proven byte-identical without eyeballing the picture again.
    """
    width, height, nbytes = validate(path)
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    byte_margin = MAX_BYTES - nbytes
    side_margin = MAX_SIDE - max(width, height)
    return (
        f"audit {os.path.basename(path)}: {width}x{height} "
        f"(side margin {side_margin}px), {nbytes} bytes "
        f"(byte margin {byte_margin}), sha256 {digest}"
    )


def main():
    src = source_path()
    dst = output_path()
    # Validate the shipped image before copying, so a broken asset
    # fails loudly here instead of silently at the gate.
    validate(src)
    parent = os.path.dirname(os.path.abspath(dst))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(src, dst)
    width, height, nbytes = validate(dst)
    print(f"wrote {dst}: PNG {width}x{height}, {nbytes} bytes")
    print(audit(dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
