#!/usr/bin/env python3
"""Replay the source-specific enclosed cupola RGBA crop on the V3 matte.
Not a production BASE export. The source and V3 inputs must be exact.
"""
import argparse
import hashlib
import struct
from pathlib import Path
from PIL import Image
from io import BytesIO

def checked(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")
    return data

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root
    master = checked(root / "assets/wallpapers/candidates/skierniewice-palac-prymasowski-local-intake-dbe0e05e33b77a33/master.png", "dbe0e05e33b77a33f680df7d6e700b0d73d1437f3b660a68605dccbc17845bfd")
    v3 = root / "assets/wallpapers/fixtures/skierniewice-replacement-matte-v3"
    alpha = checked(v3 / "alpha-v3.png", "7c9b45f22b0c0a53d18d5737a448a227e59fe62b2b9f47a43609c41f40099e68")
    delta = checked(v3 / "edge-rgb-v3.bin", "9f8c42e4be7ad03b9cd6a165e13018a8fc4aa037b82c9c036b80c121c8750967")
    patch = checked(root / "assets/wallpapers/fixtures/skierniewice-cupola-aperture-20261215/cupola-rgba-crop.png", "93b2566119fc729c7e656ce9384456d4892a7837a109c256491c960867cbb5f4")
    rgb = Image.open(BytesIO(master)).convert("RGB")
    if rgb.size != (1672, 941):
        raise ValueError("Wrong master dimensions")
    for idx, r, g, b in struct.iter_unpack(">IBBB", delta):
        rgb.putpixel((idx % 1672, idx // 1672), (r, g, b))
    rgb.putalpha(Image.open(BytesIO(alpha)).convert("L"))
    crop = Image.open(BytesIO(patch)).convert("RGBA")
    if crop.size != (42, 37):
        raise ValueError("Wrong patch dimensions")
    old = rgb.crop((637, 269, 679, 306))
    changes = 0
    for y in range(37):
        for x in range(42):
            if old.getpixel((x, y)) != crop.getpixel((x, y)):
                if not (651 <= x + 637 <= 671 and 289 <= y + 269 <= 298):
                    raise ValueError("Patch outside protected domain")
                changes += 1
    if changes != 69:
        raise ValueError(f"Expected 69 changed pixels, got {changes}")
    rgb.paste(crop, (637, 269))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    rgb.save(args.output, optimize=True)
    print(f"Candidate-only RGBA: {args.output}, {changes} changed pixels, SHA-256 {hashlib.sha256(args.output.read_bytes()).hexdigest()}")

if __name__ == "__main__":
    main()
