#!/usr/bin/env python3
"""Verify actual PNG bytes, then compose an explicitly NON-PRODUCTION fixture.

Never changes the wallpaper backlog or any approval. Pillow required.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps, PngImagePlugin
from fixture_contract_guard import validate, validate_sky
from png_encoding_contract import inspect_scene_color

DEFAULT_MANIFEST = "assets/wallpapers/fixtures/zyrardow-hiellego/render_manifest.json"


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def inside(root: Path, relative: str) -> Path:
    p = Path(relative)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError(f"Unsafe relative path: {relative}")
    result = (root / p).resolve()
    if not result.is_relative_to(root.resolve()):
        raise ValueError(f"Escaping repository: {relative}")
    return result


def compose(root: Path, manifest: dict) -> tuple[Image.Image, dict]:
    if manifest.get("kind") != "fixture" or manifest.get("production_ready") is not False:
        raise ValueError("Only explicitly non-production fixtures are supported")
    if manifest.get("schema_version") != "drivedeck.fixture.render.v1":
        raise ValueError("Unknown render manifest schema")
    validate(manifest)
    canvas = manifest["canvas"]
    width, height = canvas["width"], canvas["height"]
    if not all(isinstance(x, int) and not isinstance(x, bool) and x > 0 for x in (width, height)):
        raise ValueError("Invalid native canvas size")
    if canvas.get("origin") != "top-left" or canvas.get("alpha") != "straight":
        raise ValueError("Expected top-left coordinates and straight alpha")
    layers = manifest["layers"]
    if not layers or sorted(x["z"] for x in layers) != list(range(len(layers))):
        raise ValueError("Layers must have a unique contiguous zero-based z order")
    dst = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    results = []
    for layer in sorted(layers, key=lambda x: x["z"]):
        relative = layer["path"]
        if not relative.startswith("assets/wallpapers/") or "/candidates/" in relative:
            raise ValueError("Only named wallpaper source paths are allowed")
        path = inside(root, relative)
        raw = path.read_bytes()
        digest = sha256(raw)
        if digest != layer["sha256"] or len(raw) != layer["bytes"]:
            raise ValueError(f"Source SHA-256 or length mismatch: {relative}")
        encoding = inspect_scene_color(raw) if layer["transform"] == "identity" else None
        with Image.open(path) as probe:
            if probe.format != "PNG":
                raise ValueError(f"Not a PNG: {relative}")
            probe.verify()
        with Image.open(path) as picture:
            picture.load()
            if [picture.width, picture.height] != layer["source_size"]:
                raise ValueError(f"Source canvas mismatch: {relative}")
            if layer["transform"] == "identity":
                if picture.size != (width, height):
                    raise ValueError(f"Non-native identity layer: {relative}")
                if picture.mode != "RGBA":
                    raise ValueError(f"Fixture layer must be RGBA: {relative}")
                sprite = picture.copy()
            elif layer["transform"] == "cover-center":
                if layer.get("role") != "sky":
                    raise ValueError("Only sky can use cover-center in v1")
                sprite = ImageOps.fit(picture.convert("RGBA"), (width, height), Image.Resampling.LANCZOS,
                                      centering=(0.5, 0.5))
            else:
                raise ValueError(f"Unsupported transform: {layer['transform']}")
        if layer["role"] == "sky":
            validate_sky(sprite)
        dst.alpha_composite(sprite)
        results.append({"z": layer["z"], "role": layer["role"], "path": relative,
                        "sha256": digest, "bytes": len(raw), "size": layer["source_size"],
                        "transform": layer["transform"], "native_png_encoding": encoding})
    return dst, {"status": "FIXTURE_ONLY", "production_ready": False,
                 "scene_id": manifest["scene_id"], "canvas": [width, height],
                 "verified_sources": results, "source_count": len(results),
                 "pixel_composition": "Pillow alpha_composite, ordered by z",
                 "visual_semantic_qa": "NOT_AUTOMATICALLY_VERIFIED",
                 "runtime_package": False, "animation_tested": False}


def save_preview(preview, report, path):
    # Do not assert sRGB for an untagged scene or an unchecked sky.
    encodings = [row.get("native_png_encoding") for row in report["verified_sources"]]
    explicit = bool(encodings) and all(e and e["profile_state"] == "EXPLICIT_SRGB" for e in encodings)
    info = PngImagePlugin.PngInfo()
    if explicit:
        info.add(b"sRGB", b"\x00")
    preview.save(path, "PNG", compress_level=9, pnginfo=info)
    return "EXPLICIT_SRGB" if explicit else "UNVERIFIED_UNTAGGED"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument("--manifest", default=DEFAULT_MANIFEST)
    p.add_argument("--preview", type=Path, help="Diagnostic output outside runtime package")
    p.add_argument("--report", type=Path, help="Optional machine-readable report")
    args = p.parse_args()
    root = args.root.resolve(strict=True)
    manifest = json.loads(inside(root, args.manifest).read_text(encoding="utf-8"))
    preview, report = compose(root, manifest)
    if args.preview:
        args.preview.parent.mkdir(parents=True, exist_ok=True)
        profile_state = save_preview(preview, report, args.preview)
        by = args.preview.read_bytes()
        with Image.open(args.preview) as verify:
            verify.verify()
        report["preview"] = {"path": str(args.preview), "sha256": sha256(by),
                             "bytes": len(by), "size": list(preview.size), "profile_state": profile_state}
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
