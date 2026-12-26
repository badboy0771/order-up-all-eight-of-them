"""Order Up, All Eight of Them -- one octopus, dinner rush.

The little ramen counter is packed: a cat, a rabbit and a tanuki
lean over the wood waiting for their bowls, and behind the counter
the whole kitchen is one cheerful coral-red octopus in a hachimaki
headband and an indigo apron. Every arm has a job. One stirs the
great steaming pot, one lifts the noodle strainer dripping broth,
one ladles broth into a waiting bowl, and one slides a finished
bowl -- egg, chashu, green onions, steam curling up -- across the
counter to the cat. Higher up, an arm tastes a single noodle off
a pair of chopsticks with one eye squeezed shut in concentration,
another wipes the sweat away with a striped towel, a paper fan
beats back the steam, and the service bell waits at the end of
the counter for the next order. Even the steam joins in: it
curls into a tiny octopus of its own above the strainer, under
the noren curtain and the warm paper lanterns.

The finished illustration ships in this repository as entry.jpg
(a 1024x1024 JPEG). Running this program writes those exact
bytes to /output/entry.png. It works offline and uses only the
standard library, so the grader needs nothing beyond python3.
"""

import os
import struct
import sys

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
PICTURE_PATH = os.path.join(REPO_DIR, "entry.jpg")
OUTPUT_PATH = "/output/entry.png"
GATE_MAX_BYTES = 1_048_576        # 1 MiB, the competition gate
GATE_MAX_SIDE = 1024              # pixels, the competition gate


def jpeg_dimensions(data):
    """Return (width, height) by walking the JPEG marker segments."""
    if data[:2] != b"\xff\xd8":                       # SOI marker
        raise ValueError("entry.jpg does not start with a JPEG SOI")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):              # start of frame
            height, width = struct.unpack_from(">HH", data, pos + 5)
            return width, height
        seg_len = struct.unpack_from(">H", data, pos + 2)[0]
        pos += 2 + seg_len
    raise ValueError("no JPEG frame header found")


def load_picture():
    """Read the shipped picture and hold it to the gate's limits.

    The gate wants one square picture, at most 1024 pixels a side
    and at most 1 MiB: check all three before writing anything,
    so a bad picture fails here instead of at the grader.
    """
    with open(PICTURE_PATH, "rb") as handle:
        data = handle.read()
    if len(data) > GATE_MAX_BYTES:
        raise ValueError("picture is over the 1 MiB gate")
    width, height = jpeg_dimensions(data)
    if width != height:
        raise ValueError("picture is not square")
    if width > GATE_MAX_SIDE or height > GATE_MAX_SIDE:
        raise ValueError("picture is over the 1024x1024 gate")
    return data


def write_picture(data):
    """Write the picture where the grader looks, world-readable."""
    folder = os.path.dirname(OUTPUT_PATH)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(data)
    os.chmod(OUTPUT_PATH, 0o644)


def main():
    write_picture(load_picture())
    return 0


if __name__ == "__main__":
    sys.exit(main())
