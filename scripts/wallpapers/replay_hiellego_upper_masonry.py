#!/usr/bin/env python3
"""Replay a source-pinned, candidate-only Hiellego crop; not production export."""
import argparse
import hashlib
import io
from pathlib import Path
from PIL import Image

SOURCE_SHA = "7550dc5a5dfdf4c60c8a8245c1cc2f80083b92c8e56594220603baae9b467fa6"
PATCH_SHA = "35d24298d4ccbe6f13252c52456ad4fd60844d9c0778cfdea65bd01884cadd85"
SOURCE_RGBA_SHA = "a8559ccc094f0eca6e733ca0a12e274483309d89dbf2af94a19a80a84f06fc4c"
RESULT_RGBA_SHA = "398452279b0f6461a313d8aea8d652452ee8a9fa9de6a2298459b27e11cdf59c"
BOX = (0, 605, 500, 765)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verified(path, expected):
    data = Path(path).read_bytes()
    if digest(data) != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")
    return data

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("patch")
    parser.add_argument("output")
    args = parser.parse_args()
    src_data = verified(args.source, SOURCE_SHA)
    patch_data = verified(args.patch, PATCH_SHA)
    with Image.open(io.BytesIO(src_data)) as image:
        if image.mode != "RGBA" or image.size != (1672, 941):
            raise ValueError("Unexpected source geometry")
        src = image.copy()
        info = image.info.copy()
    with Image.open(io.BytesIO(patch_data)) as image:
        if image.mode != "RGBA" or image.size != (500, 160):
            raise ValueError("Unexpected patch geometry")
        patch = image.copy()
    if digest(src.tobytes()) != SOURCE_RGBA_SHA:
        raise ValueError("Decoded source mismatch")
    output = src.copy()
    output.paste(patch, BOX[:2])
    if output.getchannel("A").tobytes() != src.getchannel("A").tobytes():
        raise ValueError("Alpha changed")
    if digest(output.tobytes()) != RESULT_RGBA_SHA:
        raise ValueError("Decoded result mismatch")
    opts = {"compress_level": 9}
    if info.get("icc_profile"):
        opts["icc_profile"] = info["icc_profile"]
    if info.get("dpi"):
        opts["dpi"] = info["dpi"]
    buf = io.BytesIO()
    output.save(buf, format="PNG", **opts)
    result = buf.getvalue()
    with Image.open(io.BytesIO(result)) as check:
        if digest(check.tobytes()) != RESULT_RGBA_SHA:
            raise ValueError("Encoded result mismatch")
    path = Path(args.output)
    with path.open("xb") as file:
        file.write(result)
    if path.read_bytes() != result:
        raise ValueError("Disk readback mismatch")
    print(f"Candidate-only PNG: {len(result)} bytes, SHA-256 {digest(result)}")

if __name__ == "__main__":
    main()
