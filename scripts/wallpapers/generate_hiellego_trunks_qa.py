#!/usr/bin/env python3
"""Produce QA-composites for already committed, image_gen-derived Hiellego tree sprites.

This is REVIEW-only. Never promote quantized sources to DONE automatically.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
SCENE = ROOT / "assets/wallpapers/scenes/zyrardow-hiellego"
SRC = ROOT / "assets/wallpapers/candidates/hiellego_trunks_v1"
OUT = ROOT / "assets/wallpapers/candidates/hiellego_trunks_v2"
W, H = 1672, 941
MASTER_SHA256 = "fcf2e9365cb0edb8b99da330548481c4e8c4b092e84e994fe881b54946454126"
SOURCES = {
    "back": {
        "name": "trunks_back_candidate.png",
        "sha256": "c2ddacc43e1ad4b44d79ee6e6a7187c25e2b3e12a422b3e611dc780b45469bdc",
        "anchor_id": "planter_middle",
        "anchor": (427, 834),
        "generation_id": "467dff3e-d43a-47d1-a5f6-983a91d0ac02",
    },
    "front": {
        "name": "trunks_front_candidate.png",
        "sha256": "2f1eefccb2944cb660440a4e786801a19c37477075e1e1553add8a20acb54c06",
        "anchor_id": "planter_front",
        "anchor": (300, 864),
        "generation_id": "d6ccab1d-e9c7-4c50-a2da-ca86d26ac4c0",
    },
}

def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def alpha_stats(layer: Image.Image) -> dict:
    a = layer.getchannel("A")
    histogram = a.histogram()
    return {
        "min": a.getextrema()[0], "max": a.getextrema()[1],
        "transparent": histogram[0],
        "partial": sum(histogram[1:255]),
        "opaque": histogram[255],
        "bbox": list(a.getbbox() or (0, 0, 0, 0)),
    }

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    master_path = SCENE / "base_reference.png"
    assert file_sha(master_path) == MASTER_SHA256, "Unrecognized master"
    master = Image.open(master_path).convert("RGBA")
    assert master.size == (W, H)
    camera = json.loads((SCENE / "camera.json").read_text(encoding="utf-8"))
    assert camera["canvas"]["frozen"] is True
    anchors = {p["id"]: tuple(p["center_px"]) for p in camera["pixel_anchors"]}
    records = []
    for depth, spec in SOURCES.items():
        src = SRC / spec["name"]
        assert file_sha(src) == spec["sha256"], f"Source changed: {src}"
        layer = Image.open(src).convert("RGBA")
        assert layer.size == (W, H)
        alpha = alpha_stats(layer)
        assert alpha["transparent"] > 0 and alpha["partial"] > 0, "Transparent source invalid"
        assert anchors[spec["anchor_id"]] == spec["anchor"], "Base anchor drift"
        l, t, r, b = alpha["bbox"]
        bottom_delta = abs((b - 1) - spec["anchor"][1])
        horizontal_delta = abs(((l + r) / 2) - spec["anchor"][0])
        assert bottom_delta <= 3 and horizontal_delta <= 40, "Sprite registration beyond candidate tolerance"
        nonzero = layer.getchannel("A")
        visible_colors = len(set(tuple(pixel[:3]) for pixel, mask in zip(layer.getdata(), nonzero.getdata()) if mask > 0))
        out_file = OUT / f"trunks_{depth}_rgba_review.png"
        # Convert indexed+tRNS to actual RGBA, retaining exactly the source pixels and alpha.
        layer.save(out_file, optimize=True)
        reread = Image.open(out_file)
        assert reread.mode == "RGBA" and reread.size == (W,H)
        assert list(reread.getdata()) == list(layer.getdata()), "RGBA conversion modified pixels"
        # Review against the exact approved BASE, not an imagined building layout.
        background = Image.new("RGBA", (W,H), (189, 199, 205, 255))
        comp = Image.alpha_composite(background, master)
        comp = Image.alpha_composite(comp, layer)
        preview = comp.convert("RGB")
        preview.thumbnail((1254, 706), Image.Resampling.LANCZOS)
        preview_file = OUT / f"trunks_{depth}_base_overlay.jpg"
        preview.save(preview_file, "JPEG", quality=86, optimize=True)
        records.append({
            "depth": depth,
            "source_path": str(src.relative_to(ROOT)),
            "generation_id": spec["generation_id"],
            "output_path": str(out_file.relative_to(ROOT)),
            "output_sha256": file_sha(out_file),
            "bytes": out_file.stat().st_size,
            "width": W, "height": H, "mode": reread.mode,
            "alpha": alpha,
            "anchor": list(spec["anchor"]),
            "anchor_basis": spec["anchor_id"],
            "anchor_bottom_delta_px": bottom_delta,
            "anchor_center_delta_px": horizontal_delta,
            "visible_rgb_colors": visible_colors,
            "preview_path": str(preview_file.relative_to(ROOT)),
            "preview_sha256": file_sha(preview_file),
            "preview_bytes": preview_file.stat().st_size,
            "visual_review": "PENDING",
            "semantic_geometry_review": "PENDING",
        })
    report = {
        "task_id": "zyrardow-hiellego:TRUNKS",
        "stage_status": "REVIEW",
        "scope": "Review-only export of PREVIOUSLY generated image_gen candidate pixels; no new master generation",
        "master_path": str(master_path.relative_to(ROOT)),
        "master_sha256": MASTER_SHA256,
        "canvas": [W,H],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "assets": records,
        "checks": {
            "input_checksum": "PASS",
            "native_dimensions": "PASS",
            "real_alpha": "PASS",
            "pixel_preserving_rgba_conversion": "PASS",
            "approximate_base_anchor_alignment": "PASS",
            "visual_composition": "PENDING",
            "production_color_detail": "FAIL: source sprites are limited-palette samples",
            "occlusion": "PENDING",
        },
        "decision": "NOT DONE. These are QA candidates only; limited color detail and exact geometry need evaluation.",
    }
    (OUT/"review_qa.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"out":str(OUT),"assets":records,"decision":report["decision"]},ensure_ascii=False))
if __name__ == "__main__":
    main()
