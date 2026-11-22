#!/usr/bin/env python3
"""Export registered Hiellego candidates from source RGB and editable masks.

The only resampling is NEAREST registration of the v5 *alpha* guide. Source
RGB stays at its native pixel coordinates. This is a technical decomposition,
not a new illustration or evidence that geometric/visual QA has passed.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, PngImagePlugin

from generate_hiellego_base import compare_reconstruction


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets/wallpapers/candidates/zyrardow_hiellego_architecture_v2.png"
SEMANTIC_SOURCE = ROOT / "assets/wallpapers/candidates/hiellego_base_v5/architecture_native_v5.png"
OUT = ROOT / "assets/wallpapers/candidates/hiellego_registered_v7"
SOURCE_SHA256 = "0537c450c8ec5e8950b0b22b843bfb85dcb6f1a3a86595b37c3b1a80bb53da65"
SEMANTIC_SOURCE_SHA256 = "c489c350dea958cefe8f0a80d22e0b44d0660501f76ad6b085a8f5821f485ac5"
CANVAS = (1672, 941)
FAR_NEAR_ROW = 785
SVG_NS = "http://www.w3.org/2000/svg"


def relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path.resolve())


def file_record(path: Path) -> dict:
    raw = path.read_bytes()
    return {
        "path": relative(path),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def load_envelope(path: Path) -> tuple[Image.Image, list[list[float]], list[dict], list[dict]]:
    """Read envelope, semantic overrides and preservation checks from one SVG.

    Only SVG native coordinates define correction geometry. Preservation
    polygons are read-only assertions and do not paint or change ownership.
    """
    document = ET.parse(path).getroot()
    require(document.tag == f"{{{SVG_NS}}}svg", "Envelope must be an SVG document")
    require(document.get("width") == str(CANVAS[0]), "Envelope width mismatch")
    require(document.get("height") == str(CANVAS[1]), "Envelope height mismatch")
    view_box = [float(value) for value in document.get("viewBox", "").split()]
    require(view_box == [0, 0, *CANVAS], "Envelope viewBox must match the native canvas")
    require(document.get("transform") is None,
            "SVG transforms are unsupported; edit native coordinates directly")
    envelope = None
    overrides = []
    preservation_checks = []
    for polygon in document.findall(f"{{{SVG_NS}}}polygon"):
        require(polygon.get("transform") is None,
                "Polygon transforms are unsupported; edit native coordinates directly")
        coordinates = [float(value) for value in re.split(r"[\s,]+", polygon.get("points", "").strip())]
        require(len(coordinates) >= 6 and len(coordinates) % 2 == 0, "Invalid SVG polygon points")
        points = [coordinates[index:index + 2] for index in range(0, len(coordinates), 2)]
        mask = Image.new("L", CANVAS, 0)
        ImageDraw.Draw(mask).polygon([tuple(point) for point in points], fill=255)
        role = polygon.get("data-role", "terrain_envelope")
        entry = {
            "id": polygon.get("id"), "role": role, "reference": polygon.get("data-reference"),
            "points_xy": points, "bbox_max_exclusive": list(mask.getbbox()),
            "mask": mask,
        }
        if role == "terrain_envelope":
            require(envelope is None, "SVG requires exactly one terrain envelope")
            envelope = entry
        elif role in ("architecture_override", "preserve_terrain_far"):
            expected = polygon.get("data-expected-visible-pixels")
            require(expected is not None and expected.isdigit(),
                    "Override and preservation polygons require an expected pixel count")
            entry["expected_visible_pixels"] = int(expected)
            (overrides if role == "architecture_override" else preservation_checks).append(entry)
        else:
            raise RuntimeError(f"Unsupported SVG polygon role: {role}")
    require(envelope is not None, "SVG requires a terrain envelope polygon")
    return envelope["mask"], envelope["points_xy"], overrides, preservation_checks


def save_rgba(path: Path, pixels: np.ndarray, description: str) -> dict:
    image = Image.fromarray(pixels)
    require(image.mode == "RGBA" and image.size == CANVAS, "Export must be native RGBA")
    metadata = PngImagePlugin.PngInfo()
    metadata.add(b"sRGB", bytes([0]))  # Perceptual rendering intent; no RGB conversion.
    metadata.add_text("Description", description)
    image.save(path, format="PNG", pnginfo=metadata, optimize=True)
    with Image.open(path) as saved:
        saved.load()
        require(saved.size == CANVAS and saved.mode == "RGBA", "Saved PNG format mismatch")
        require(saved.info.get("srgb") == 0, "Saved PNG must retain the sRGB tag")
        require(np.array_equal(np.asarray(saved), pixels), "Saved PNG changed pixel values")
        alpha = np.asarray(saved.getchannel("A"))
        record = file_record(path)
        record.update({
            "media_type": "image/png",
            "width": saved.width,
            "height": saved.height,
            "mode": saved.mode,
            "color_space": "sRGB (tagged, no color conversion)",
            "alpha_mode": "straight",
            "alpha_min": int(alpha.min()),
            "alpha_max": int(alpha.max()),
            "transparent_pixels": int(np.count_nonzero(alpha == 0)),
            "partial_alpha_pixels": int(np.count_nonzero((alpha > 0) & (alpha < 255))),
            "opaque_pixels": int(np.count_nonzero(alpha == 255)),
            "alpha_bbox": saved.getchannel("A").getbbox(),
            "disk_pixels_verified": True,
        })
        return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--semantic-source", type=Path, default=SEMANTIC_SOURCE)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--envelope", type=Path, default=None,
                        help="Single editable SVG polygon, default: OUTPUT/terrain_envelope.svg")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    envelope_path = (args.envelope or output / "terrain_envelope.svg").resolve()

    source_record = file_record(args.source)
    semantic_record = file_record(args.semantic_source)
    require(source_record["sha256"] == SOURCE_SHA256, "The pinned v2 source hash differs")
    require(semantic_record["sha256"] == SEMANTIC_SOURCE_SHA256, "The pinned v5 alpha guide hash differs")
    with Image.open(args.source) as raw_source:
        require(raw_source.mode == "RGBA" and raw_source.size == CANVAS, "v2 must be native 1672x941 RGBA")
        require(not raw_source.info.get("icc_profile"), "Review explicit source ICC before exporting")
        source = np.array(raw_source)
    with Image.open(args.semantic_source) as semantic:
        require(semantic.mode == "RGBA" and semantic.size == (1671, 941), "v5 alpha guide canvas differs")
        guide_alpha = semantic.getchannel("A")
        registered_guide = guide_alpha.resize(CANVAS, resample=Image.Resampling.NEAREST)
    envelope_image, envelope_points, override_definitions, preservation_definitions = load_envelope(envelope_path)
    envelope = np.asarray(envelope_image) > 0
    guide = np.asarray(registered_guide)

    original_alpha = source[:, :, 3]
    lut = np.arange(256, dtype=np.uint8)
    lut[:3] = 0
    lut[250:] = 255
    normalized = source.copy()
    normalized[:, :, 3] = lut[original_alpha]
    lut_changed_pixels = int(np.count_nonzero(normalized[:, :, 3] != original_alpha))
    source_core = original_alpha >= 128
    core_image = Image.fromarray(source_core.astype(np.uint8) * 255)
    expanded_core = np.asarray(core_image.filter(ImageFilter.MaxFilter(5))) > 0
    interior_core = np.asarray(core_image.filter(ImageFilter.MinFilter(5))) > 0
    weak_exterior = (~expanded_core) & (normalized[:, :, 3] >= 3) & (normalized[:, :, 3] <= 15)
    weak_exterior_count = int(np.count_nonzero(weak_exterior))
    weak_exterior_original_range = (
        [int(original_alpha[weak_exterior].min()), int(original_alpha[weak_exterior].max())]
        if weak_exterior_count else None
    )
    normalized[:, :, 3][weak_exterior] = 0
    interior_forced_opaque = interior_core & (normalized[:, :, 3] != 255)
    interior_forced_opaque_count = int(np.count_nonzero(interior_forced_opaque))
    normalized[:, :, 3][interior_core] = 255
    require(np.array_equal(normalized[:, :, 3] >= 128, source_core),
            "Alpha cleanup must preserve the original A>=128 core exactly")
    normalized[normalized[:, :, 3] == 0] = 0
    visible = normalized[:, :, 3] > 0
    rgb_changed_visible = int(np.count_nonzero(np.any(normalized[:, :, :3] != source[:, :, :3], axis=2) & visible))
    require(rgb_changed_visible == 0, "Visible source RGB changed")

    architecture = (guide >= 128) | ~envelope
    row_indices = np.arange(CANVAS[1])[:, None]
    baseline_ground = ~architecture
    override_metrics = []
    for override in override_definitions:
        selection = np.asarray(override["mask"]) > 0
        reassigned = selection & ~architecture & visible
        count = int(np.count_nonzero(reassigned))
        require(count == override["expected_visible_pixels"],
                f"Override {override['id']} reassigns {count} pixels, expected {override['expected_visible_pixels']}")
        architecture |= selection
        override_metrics.append({
            **{key: value for key, value in override.items() if key != "mask"},
            "actual_reassigned_visible_pixels": count,
            "reassigned_from_terrain_far": int(np.count_nonzero(reassigned & (row_indices < FAR_NEAR_ROW))),
            "reassigned_from_terrain_near": int(np.count_nonzero(reassigned & (row_indices >= FAR_NEAR_ROW))),
            "target_owner": "architecture",
            "expected_count_pass": True,
        })
    ground = ~architecture
    preservation_metrics = []
    for check in preservation_definitions:
        selection = np.asarray(check["mask"]) > 0
        before = selection & baseline_ground & visible & (row_indices < FAR_NEAR_ROW)
        after = selection & ground & visible & (row_indices < FAR_NEAR_ROW)
        before_count = int(np.count_nonzero(before))
        after_count = int(np.count_nonzero(after))
        changed_count = int(np.count_nonzero(before != after))
        require(before_count == check["expected_visible_pixels"] and after_count == check["expected_visible_pixels"] and changed_count == 0,
                f"Preservation check {check['id']} failed: before={before_count}, after={after_count}, changed={changed_count}")
        preservation_metrics.append({
            **{key: value for key, value in check.items() if key != "mask"},
            "before_visible_terrain_far_pixels": before_count,
            "after_visible_terrain_far_pixels": after_count,
            "changed_ownership_pixels": changed_count,
            "pass": True,
        })
    far = ground & (row_indices < FAR_NEAR_ROW)
    near = ground & (row_indices >= FAR_NEAR_ROW)
    owners = {"terrain_far.png": far, "terrain_near.png": near, "architecture.png": architecture}
    owner_count = sum(mask.astype(np.uint8) for mask in owners.values())
    missing_pixels = int(np.count_nonzero((owner_count == 0) & visible))
    overlapping_pixels = int(np.count_nonzero((owner_count > 1) & visible))
    require(missing_pixels == 0 and overlapping_pixels == 0, "Ownership must partition every visible source pixel")

    records = []
    normalized_path = output / "source_normalized.png"
    records.append(save_rgba(normalized_path, normalized,
                             "Reference for reconstruction: source v2 visible RGB unchanged; alpha LUT, weak exterior cleanup and opaque solid interiors."))
    for name, ownership in owners.items():
        layer = np.zeros_like(normalized)
        layer[ownership & visible] = normalized[ownership & visible]
        records.append(save_rgba(output / name, layer,
                                 "Registered technical candidate; source v2 RGB, binary ownership, no RGB resampling."))

    diagnostic = np.zeros_like(normalized)
    palette = {"architecture": [174, 104, 221], "terrain_far": [33, 196, 226], "terrain_near": [255, 166, 64]}
    for label, mask in (("architecture", architecture), ("terrain_far", far), ("terrain_near", near)):
        diagnostic[mask & visible, :3] = palette[label]
        diagnostic[mask & visible, 3] = 255
    records.append(save_rgba(output / "semantic_classification.png", diagnostic,
                             "Diagnostic categorical ownership: purple architecture, cyan far ground, orange near ground."))
    guide_diagnostic = np.zeros_like(normalized)
    guide_diagnostic[:, :, :3] = 255
    guide_diagnostic[:, :, 3] = guide
    guide_diagnostic[guide == 0] = 0
    records.append(save_rgba(output / "registered_v5_alpha.png", guide_diagnostic,
                             "Diagnostic only: v5 alpha registered 1671x941 to 1672x941 with nearest sampling; no source RGB used."))

    # Reopen the actual exported bytes and use true alpha-over, not masked paste.
    with Image.open(normalized_path) as saved_reference:
        saved_reference.load()
        composite = Image.new("RGBA", CANVAS)
        for name in owners:
            with Image.open(output / name) as saved_layer:
                saved_layer.load()
                composite = Image.alpha_composite(composite, saved_layer)
        reconstruction = compare_reconstruction(saved_reference, composite)
    records.append(save_rgba(output / "reconstructed.png", np.array(composite),
                             "QA alpha-over composition of the three PNG files read from disk."))

    input_records = {
        "source_v2": source_record,
        "semantic_alpha_v5": semantic_record,
        "terrain_envelope_svg": file_record(envelope_path),
        "export_script": file_record(Path(__file__)),
        "reconstruction_checker": file_record(Path(__file__).with_name("generate_hiellego_base.py")),
    }
    metrics = {
        "schema_version": 1,
        "scene_id": "zyrardow-hiellego",
        "stage": "BASE",
        "status": "REVIEW",
        "production_ready": False,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "operation": "registered technical decomposition of existing source RGB",
        "inputs": input_records,
        "canvas": {"width": CANVAS[0], "height": CANVAS[1], "native": True, "geometry_frozen": False},
        "source_rgb": {
            "resampled": False, "translated": False, "repainted": False,
            "color_converted": False, "source_profile": "untagged; interpreted and tagged as sRGB",
            "visible_rgb_changed_pixels": rgb_changed_visible,
            "visible_definition": "normalized alpha > 0",
        },
        "alpha_cleanup": {
            "lut": {"0..2": 0, "3..249": "unchanged", "250..255": 255},
            "lut_changed_pixels": lut_changed_pixels,
            "morphology": {
                "reference_core": "original source alpha >= 128",
                "structuring_element": "5x5 square; Chebyshev radius 2 pixels",
                "exterior_rule": "Outside dilated core, weak alpha 3..15 becomes 0; contour antialiasing within the two-pixel band is retained",
                "weak_exterior_pixels_cleared": weak_exterior_count,
                "weak_exterior_original_alpha_range": weak_exterior_original_range,
                "interior_rule": "The 5x5 erosion of the original core becomes fully opaque (alpha 255)",
                "interior_core_pixels": int(np.count_nonzero(interior_core)),
                "additional_interior_pixels_forced_opaque_after_lut": interior_forced_opaque_count,
                "original_core_pixels": int(np.count_nonzero(source_core)),
                "normalized_core_pixels": int(np.count_nonzero(normalized[:, :, 3] >= 128)),
                "core_changed_pixels": int(np.count_nonzero((normalized[:, :, 3] >= 128) != source_core)),
            },
            "zero_hidden_rgb_where_normalized_alpha_is_zero": True,
            "alpha_changed_pixels": int(np.count_nonzero(normalized[:, :, 3] != original_alpha)),
            "original_nonzero_alpha_pixels_cleared": int(np.count_nonzero((original_alpha > 0) & ~visible)),
            "original_transparent_pixels_with_nonzero_hidden_rgb": int(np.count_nonzero((original_alpha == 0) & np.any(source[:, :, :3] != 0, axis=2))),
            "reference_for_reconstruction": relative(normalized_path),
            "rgba_identity_with_original_source_claimed": False,
        },
        "mask_registration": {
            "source": "v5 alpha channel only",
            "input_size": [1671, 941], "output_size": list(CANVAS),
            "sampling": "Pillow NEAREST",
            "scale_xy": [CANVAS[0] / 1671, 1.0], "translation_xy": [0, 0],
            "threshold": "alpha >= 128",
            "source_v2_rgb_transform": "identity",
            "semantic_alignment_visual_review": "PENDING",
        },
        "terrain_envelope": {
            "source": relative(envelope_path), "points_xy": envelope_points,
            "rasterization": "native binary PIL polygon; no antialiasing or transforms",
            "role": "loose ground envelope; v5 mask excludes permanent fixtures; explicit architecture overrides correct reviewed local classification",
        },
        "ownership": {
            "architecture": "registered_v5_alpha >= 128 OR outside terrain envelope OR inside SVG architecture_override",
            "terrain": "inside envelope AND registered_v5_alpha < 128 AND outside all SVG architecture_override polygons",
            "semantic_overrides": override_metrics,
            "preservation_checks": preservation_metrics,
            "terrain_far": "terrain AND row y < 785",
            "terrain_near": "terrain AND row y >= 785",
            "depth_split_row": FAR_NEAR_ROW,
            "feathering": False,
            "visible_unassigned_pixels": missing_pixels,
            "visible_overlap_pixels": overlapping_pixels,
            "visible_pixel_counts": {name: int(np.count_nonzero(mask & visible)) for name, mask in owners.items()},
        },
        "composite_order": list(owners),
        "diagnostic_palette_rgb": palette,
        "reconstruction": reconstruction,
        "technical_export_pass": reconstruction["pass"] and rgb_changed_visible == 0 and missing_pixels == 0 and overlapping_pixels == 0,
        "geometric_classification_pass": None,
        "final_scene_qa_pass": None,
        "visual_review": "PENDING: native-size fixture boundaries, bridge opening, sky fringe and pavement/facade contacts",
        "limitations": [
            "Exact recomposition proves pixel accounting, not semantic boundary correctness.",
            "The v5 mask is a guide whose geometry still needs visual review after registration.",
            "Only visible pavement is extracted; ground behind permanent fixtures is not reconstructed.",
            "Candidate export does not mark BASE or whole-scene QA DONE.",
        ],
        "outputs": records,
        "integrity": {
            "report_hash": "Recorded externally in SHA256SUMS to avoid a self-referential digest.",
            "all_input_and_output_file_hashes": "SHA256SUMS",
        },
    }
    metrics_path = output / "metrics.json"
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    all_records = list(input_records.values()) + records + [file_record(metrics_path)]
    unique = {record["path"]: record for record in all_records}
    checksum_path = output / "SHA256SUMS"
    checksum_path.write_text("".join(f"{record['sha256']}  {record['path']}\n" for record in unique.values()), encoding="utf-8")
    summary = {
        "output": str(output), "technical_export_pass": metrics["technical_export_pass"],
        "rgba_difference_pixels": reconstruction["rgba"]["different_pixels"],
        "background_difference_pixels": {key: value["different_pixels"] for key, value in reconstruction["composites"].items()},
        "visible_rgb_changed_pixels": rgb_changed_visible,
        "unassigned_pixels": missing_pixels, "overlap_pixels": overlapping_pixels,
        "ownership_pixel_counts": metrics["ownership"]["visible_pixel_counts"],
        "metrics": file_record(metrics_path), "checksum_list": file_record(checksum_path),
        "status": "REVIEW; visual classification and final QA not completed",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    require(metrics["technical_export_pass"], "Actual alpha-over reconstruction failed; inspect metrics.json")


if __name__ == "__main__":
    main()
