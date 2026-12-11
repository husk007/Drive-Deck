#!/usr/bin/env python3
"""Replay source-specific Skierniewice V3 candidate, not production BASE."""
import argparse
import hashlib
import struct
from pathlib import Path
import numpy as np
from PIL import Image

SOURCE_SHA = "dbe0e05e33b77a33f680df7d6e700b0d73d1437f3b660a68605dccbc17845bfd"
MASK_SHA = "7c9b45f22b0c0a53d18d5737a448a227e59fe62b2b9f47a43609c41f40099e68"
DELTA_SHA = "9f8c42e4be7ad03b9cd6a165e13018a8fc4aa037b82c9c036b80c121c8750967"
RGBA_SHA = "66156b63bf524979ec304f4cd09536c8eb3d560f13c1c9c29bf48ddce310cd99"
W, H = 1672, 941

def verify(path, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")
    return raw

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("alpha", type=Path)
    p.add_argument("delta", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    verify(a.source, SOURCE_SHA)
    verify(a.alpha, MASK_SHA)
    delta = verify(a.delta, DELTA_SHA)
    with Image.open(a.source) as im:
        if im.mode != "RGB" or im.size != (W,H):
            raise ValueError("Wrong pinned master geometry/mode")
        rgb = np.array(im).reshape(-1,3)
    with Image.open(a.alpha) as im:
        if im.mode != "L" or im.size != (W,H):
            raise ValueError("Wrong alpha geometry/mode")
        alpha = np.array(im).reshape(-1)
    if len(delta) != 4694 * 7:
        raise ValueError("Wrong delta record count")
    prior = -1
    for i,r,g,b in struct.iter_unpack(">IBBB", delta):
        if not prior < i < W*H or alpha[i] == 0:
            raise ValueError("Invalid delta index")
        rgb[i] = (r,g,b)
        prior = i
    rgba = np.column_stack((rgb,alpha)).reshape(H,W,4)
    if hashlib.sha256(rgba.tobytes()).hexdigest() != RGBA_SHA:
        raise ValueError("Replay pixel hash mismatch")
    if a.output.exists():
        raise FileExistsError(a.output)
    Image.fromarray(rgba, "RGBA").save(a.output, compress_level=9)
    with Image.open(a.output) as im:
        if hashlib.sha256(np.asarray(im).tobytes()).hexdigest() != RGBA_SHA:
            raise ValueError("PNG readback mismatch")
    print("Candidate only:", a.output, hashlib.sha256(a.output.read_bytes()).hexdigest())

if __name__ == "__main__":
    main()
