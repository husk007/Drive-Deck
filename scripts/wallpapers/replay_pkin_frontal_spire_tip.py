#!/usr/bin/env python3
"""Replay candidate-only PKiN tip repair from verified frontal V2 and pinned patch."""
import argparse, base64, hashlib, json, struct
from pathlib import Path
from PIL import Image

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_v2", type=Path)
    parser.add_argument("patch", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    p = json.loads(args.patch.read_text())
    if sha(args.source_v2.read_bytes()) != p["source_sha256"]:
        raise ValueError("Wrong pinned V2 input")
    source = Image.open(args.source_v2).convert("RGBA")
    if list(source.size) != p["source_canvas"]:
        raise ValueError("Wrong input canvas")
    output = Image.new("RGBA", tuple(p["target_canvas"]))
    output.paste(source, (0, p["padding_top"]))
    payload = base64.b64decode(p["patch_base64"], validate=True)
    records = list(struct.iter_unpack(">HHBBBB", payload))
    if len(records) != p["records"] or len({(x,y) for x,y,*_ in records}) != len(records):
        raise ValueError("Invalid patch records")
    for x, y, *rgba in records:
        if not (1000 <= x < 1040 and 0 <= y < p["padding_top"] + 4):
            raise ValueError("Patch outside guarded domain")
        output.putpixel((x, y), tuple(rgba))
    if sha(output.tobytes()) != p["decoded_result_sha256"]:
        raise ValueError("Decoded output mismatch")
    output.save(args.output, optimize=True)
    digest = sha(args.output.read_bytes())
    print(json.dumps({"decoded_rgba": "PASS", "png_sha256": digest,
                      "exact_png_bytes": digest == p["selected_png_sha256"],
                      "production_ready": False}))
if __name__ == "__main__":
    main()
