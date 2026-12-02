#!/usr/bin/env python3
"""Replay the source-bound church v1 candidate correction; not a production export."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image

SOURCE_SHA = "8df1e89b9d7127b1420e25b6849eb6be8be96424c67293262a2e43e20eb5570d"
SOURCE_RGBA_SHA = "6486f2db564e322d83cce93f26445c23939a22a130814e0daa915b966a2d0095"
RESULT_RGBA_SHA = "4cb64673676e80797ff1561a69d8c9d87657a0baee8608bf05e1b73f73f36ef8"
PUBLISHED_PNG_SHA = "241ad02677888d6cd325dea3836faae572519817b08e20652baf924147a0f325"

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--verify-published", type=Path)
    args = p.parse_args()
    if args.output.exists():
        p.error("Refusing to overwrite output")
    if digest(args.source.read_bytes()) != SOURCE_SHA:
        p.error("Wrong source bytes")
    with Image.open(args.source) as im:
        if im.mode != "RGBA" or im.size != (1672, 941):
            p.error("Wrong source mode or dimensions")
        src = np.array(im)
    if digest(src.tobytes()) != SOURCE_RGBA_SHA:
        p.error("Wrong decoded source")
    alpha = src[..., 3]
    core = alpha >= 240
    for _ in range(5):
        old = core
        core = np.zeros_like(old)
        core[1:-1, 1:-1] = (old[1:-1, 1:-1] & old[:-2, 1:-1] &
                             old[2:, 1:-1] & old[1:-1, :-2] & old[1:-1, 2:])
    red = ((src[..., 0] == 255) & (src[..., 1] == 0) &
           (src[..., 2] == 0) & (alpha > 0) & (alpha <= 8))
    if int(core.sum()) != 456431 or int(red.sum()) != 2584:
        p.error("Unexpected mask sizes")
    out = src.copy()
    out[..., 3][core] = 255
    out[..., 3][red] = 0
    if digest(out.tobytes()) != RESULT_RGBA_SHA:
        p.error("Unexpected decoded result")
    if args.verify_published:
        if digest(args.verify_published.read_bytes()) != PUBLISHED_PNG_SHA:
            p.error("Published PNG digest mismatch")
        with Image.open(args.verify_published) as im:
            if im.mode != "RGBA" or im.size != (1672, 941) or digest(np.array(im).tobytes()) != RESULT_RGBA_SHA:
                p.error("Published decoded result mismatch")
    with args.output.open("xb") as f:
        Image.fromarray(out, "RGBA").save(f, format="PNG", optimize=True)
    with Image.open(args.output) as im:
        if digest(np.array(im).tobytes()) != RESULT_RGBA_SHA:
            p.error("Reopened output pixel digest mismatch")
    print("Candidate RGBA verified:", RESULT_RGBA_SHA)
    print("Replay PNG SHA-256:", digest(args.output.read_bytes()))
    print("Replay encoder may differ from published bytes; no BASE DONE or production approval.")

if __name__ == "__main__":
    main()
