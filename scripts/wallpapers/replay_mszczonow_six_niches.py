#!/usr/bin/env python3
"""Replay the source-registered Mszczonow six-niche candidate, not final BASE."""
import argparse
import hashlib
from pathlib import Path
from PIL import Image, ImageChops

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("patch", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    if a.output.exists() or a.output.resolve() in (a.source.resolve(), a.patch.resolve()):
        raise SystemExit("output must be a new file")
    if sha(a.source) != "cafc3129344524ebbf7400c26e89fc557a991d9e6c8105eefcab17ed5fd49d2f":
        raise SystemExit("source hash mismatch")
    if sha(a.patch) != "b3b3ba45abdc66cf1e1c066321e15d9141f1031eed01c2e228431163d43641fb":
        raise SystemExit("patch hash mismatch")
    source = Image.open(a.source)
    patch = Image.open(a.patch)
    if source.mode != "RGB" or source.size != (1672,941) or patch.mode != "RGB" or patch.size != (590,110):
        raise SystemExit("source/patch geometry or mode mismatch")
    bounds = (540,550,1130,660)
    original = source.crop(bounds)
    if hashlib.sha256(original.tobytes()).hexdigest() != "9a0ab934918102964cdf0225a9a8c028c29a44516b23391965cb4e8ad9d1569f":
        raise SystemExit("crop pixel identity mismatch")
    dif = ImageChops.difference(original, patch)
    changes = [(i % 590, i // 590) for i, v in enumerate(dif.getdata()) if any(v)]
    if len(changes) != 21015 or any(not(32 <= x <= 558 and 23 <= y <= 62) for x,y in changes):
        raise SystemExit("patch domain or change count mismatch")
    result = source.copy()
    result.paste(patch, (540,550))
    result.save(a.output, compress_level=9)
    print("Candidate only; changed pixels:",len(changes),"SHA-256:",sha(a.output))

if __name__ == "__main__":
    main()
