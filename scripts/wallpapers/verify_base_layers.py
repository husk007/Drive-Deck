#!/usr/bin/env python3
"""Verify the actual native BASE PNGs and reproduce their frozen master.

P0 gate only. Exact pixel registration is NOT semantic/visual approval and
all results remain explicitly fixtures unless separately reviewed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from PIL import Image

LAYERS = ("terrain_far.png", "architecture.png", "terrain_near.png")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compose_verified_base(root: Path, scene_id: str = "zyrardow-hiellego") -> tuple[Image.Image, dict]:
    """Load bytes independently, verify BACKLOG hashes and exact RGBA reconstruction."""
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", scene_id):
        raise ValueError("Unsafe scene id")
    root = Path(root).resolve()
    prefix = f"assets/wallpapers/scenes/{scene_id}/"
    tasks = json.loads((root / "docs/wallpapers/BACKLOG.json").read_text(encoding="utf-8"))["tasks"]
    found = [task for task in tasks if task.get("id") == f"{scene_id}:BASE"]
    if len(found) != 1:
        raise ValueError("Exactly one BASE record is required")
    task = found[0]
    artifact_index = {a["path"]: a for a in task.get("artifacts", []) if "path" in a}

    def read_image(filename: str) -> tuple[Image.Image, dict]:
        rel = prefix + filename
        rec = artifact_index.get(rel)
        if not rec or not rec.get("sha256") or not isinstance(rec.get("bytes"), int):
            raise ValueError(f"Missing source provenance: {rel}")
        path = root / rel
        raw = path.read_bytes()
        digest = sha256(raw)
        if digest != rec["sha256"] or len(raw) != rec["bytes"]:
            raise ValueError(f"Source SHA256/size mismatch: {rel}")
        with Image.open(path) as check:
            if check.format != "PNG":
                raise ValueError(f"Expected PNG: {rel}")
            check.verify()
        with Image.open(path) as source:
            source.load()
            if source.mode != "RGBA":
                raise ValueError(f"Native BASE must be straight-alpha RGBA: {rel}")
            image = source.copy()
        if ("width" in rec and image.width != rec["width"]) or ("height" in rec and image.height != rec["height"]):
            raise ValueError(f"Metadata canvas mismatch: {rel}")
        return image, {"path": rel, "sha256": digest, "bytes": len(raw),
                       "size": [image.width, image.height], "mode": image.mode}

    master, master_info = read_image("base_reference.png")
    canvas = master.size
    result = Image.new("RGBA", canvas, (0, 0, 0, 0))
    checked = []
    for filename in LAYERS:
        layer, info = read_image(filename)
        if layer.size != canvas:
            raise ValueError(f"Unregistered native canvas: {filename}")
        result.alpha_composite(layer)
        checked.append(info)
    if result.tobytes() != master.tobytes():
        raise ValueError("RGBA pixel mismatch: BASE cannot reproduce its source master")
    return result, {
        "scene_id": scene_id,
        "stage": "BASE",
        "source_stage_status": task["status"],
        "production_approved": False,
        "classification": "TECHNICAL_FIXTURE_ONLY",
        "master": master_info,
        "layers": checked,
        "canvas": list(canvas),
        "method": "hashlib SHA256 of source bytes; PNG verified; native Pillow alpha_composite",
        "rgba_master_reconstruction": "PASS_EXACT_BYTES",
        "semantic_reference_qa": "NOT_PERFORMED",
        "local_occlusion_qa": "NOT_PERFORMED",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--scene-id", default="zyrardow-hiellego")
    parser.add_argument("--report", type=Path, help="Write JSON evidence outside runtime assets")
    args = parser.parse_args()
    _, report = compose_verified_base(args.root, args.scene_id)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
