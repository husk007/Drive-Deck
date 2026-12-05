#!/usr/bin/env python3
"""Replay the source-pinned root-contact candidate as a separate RGBA layer.
This is not a production BASE or a renderer contract."""
import argparse
import hashlib
from pathlib import Path
from PIL import Image

W, H = 1672, 941
BOX = (0, 815, W, H)
SPECS = [
    ("assets/wallpapers/candidates/region-mazury-v2/terrain_near.png", "c1e178b8e4476b217c745ba6e0f82042b618fa46f47c55bc9b760c65bdfd6fa1", (W, H)),
    ("assets/wallpapers/candidates/region-mazury-v2/reeds_front.png", "ddb937bf8e76df9527a68f86cd209e17d55cb32b9a0d8f1410190ec241c1fe7a", (W, H)),
    ("assets/wallpapers/fixtures/mazury-near-sand-donor-20261205/near-terrain-patch.png", "7f74ba30d8667e72be96b5fca2dc7bd20ad46134c7ea9cc3d33fc09a037d2a5e", (W, 126)),
    ("assets/wallpapers/fixtures/mazury-root-contact-20261205/root-contact-patch.png", "9faca32f8553ff49054d158cf529310d14d77f5dc8de7d56ef9bc88aa96d4462", (W, 126)),
]
EXPECTED_RGBA = "6ce046b51c6dffe73c110fdbe28de4cf1d5f2fdb5bb5a528d83b51f9c4f8d9e6"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def load(root, spec):
    rel, digest, size = spec
    path = root / rel
    if sha(path.read_bytes()) != digest:
        raise ValueError(f"Hash mismatch: {path}")
    with Image.open(path) as im:
        im.load()
        if im.mode != "RGBA" or im.size != size:
            raise ValueError(f"Unexpected image mode or canvas: {path}")
        return im.copy()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        raise ValueError("Output must be new; never overwrite inputs")
    terrain, reeds, sand, patch = (load(args.root, s) for s in SPECS)
    if sha(patch.tobytes()) != EXPECTED_RGBA:
        raise ValueError("Decoded patch mismatch")
    if patch.getchannel("A").histogram()[0] != W * 126 - 43604:
        raise ValueError("Unexpected root support")
    if sand.getchannel("A").tobytes() != terrain.crop(BOX).getchannel("A").tobytes():
        raise ValueError("Sand registration mismatch")
    layer = Image.new("RGBA", (W, H))
    layer.paste(patch, BOX[:2])
    output.parent.mkdir(parents=True, exist_ok=True)
    layer.save(output, format="PNG", optimize=True)
    with Image.open(output) as im:
        im.load()
        if im.mode != "RGBA" or im.size != (W, H) or im.tobytes() != layer.tobytes():
            raise ValueError("RGBA roundtrip mismatch")
    print(f"Candidate root layer only: {output} SHA-256 {sha(output.read_bytes())}")
    print("Draw above repaired sand and before original reeds; disable with reeds.")

if __name__ == "__main__":
    main()
