#!/usr/bin/env python3
"""Replay the source-pinned local RGB correction; output encoding may differ."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("patch", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    patch = json.loads(args.patch.read_text(encoding="utf-8"))
    data = args.source.read_bytes()
    if hashlib.sha256(data).hexdigest() != patch["source"]["sha256"]:
        raise ValueError("source SHA-256 mismatch")
    with Image.open(args.source) as im:
        img = im.convert("RGBA")
    if img.size != (1672, 941):
        raise ValueError("wrong source geometry")
    pix = img.load()
    seen = set()
    for x, y, r, g, b, a, nr, ng, nb in patch["changes"]:
        if (x, y) in seen or pix[x, y] != (r, g, b, a):
            raise ValueError("duplicate or mismatched patch pixel")
        seen.add((x, y))
        pix[x, y] = (nr, ng, nb, a)
    expected = "01b62b1370b928de419711aebc36b3511d63014f1d4e6bd72c66bd8a3c1a81c9"
    if hashlib.sha256(img.tobytes()).hexdigest() != expected:
        raise ValueError("decoded RGBA mismatch")
    if args.output.exists():
        raise FileExistsError(args.output)
    img.save(args.output, optimize=True)
    with Image.open(args.output) as result:
        if result.convert("RGBA").tobytes() != img.tobytes():
            raise ValueError("PNG roundtrip mismatch")
    print(hashlib.sha256(args.output.read_bytes()).hexdigest())

if __name__ == "__main__":
    main()
