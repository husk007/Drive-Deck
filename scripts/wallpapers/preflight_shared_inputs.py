#!/usr/bin/env python3
"""Read-only shared PREVIEW preflight; never grants DONE or makes runtime packs."""
import argparse
import json
from pathlib import Path
from audit_assets import active_record, check_file, repo_path
from shared_preview_checks import repeatability

REPEAT = {"FOG_FAR", "FOG_NEAR", "RAIN_FINE", "RAIN_HEAVY"}
ATLAS = {"SNOW_FALL", "HAIL", "SPLASH", "LEAF_PARTICLES"}


def declared(meta, png):
    nested = meta.get("png", {})
    if not isinstance(nested, dict):
        nested = {}
    canvas = meta.get("native_canvas", {})
    if not isinstance(canvas, dict):
        canvas = {}
    alpha = meta.get("alpha", {})
    if not isinstance(alpha, dict):
        alpha = {}
    return {
        "sha256": meta.get("sha256", meta.get("png_sha256", nested.get("sha256"))),
        "bytes": meta.get("bytes", meta.get("byte_size", meta.get("png_bytes", nested.get("bytes")))),
        "width": meta.get("width", meta.get("native_width", canvas.get("width", nested.get("width")))),
        "height": meta.get("height", meta.get("native_height", canvas.get("height", nested.get("height")))),
        "alpha_min": meta.get("alpha_min", alpha.get("min", nested.get("alpha_min"))),
        "alpha_max": meta.get("alpha_max", alpha.get("max", nested.get("alpha_max"))),
    }


def atlas_errors(meta, width, height):
    atlas = meta.get("atlas", {})
    cells = meta.get("cells", atlas.get("cells") if isinstance(atlas, dict) else None)
    if not isinstance(cells, list) or not cells:
        return ["ATLAS_CELLS_MISSING"], 0
    rects, errors = [], []
    for i, c in enumerate(cells):
        if not isinstance(c, dict):
            errors.append(f"CELL_INVALID:{i}")
            continue
        x, y, w, h = (c.get(k) for k in ("x", "y", "width", "height"))
        if not all(type(v) is int for v in (x, y, w, h, width, height)) or x < 0 or y < 0 or w <= 0 or h <= 0 or x+w > width or y+h > height:
            errors.append(f"CELL_OUTSIDE:{i}")
            continue
        if any(x < X+W and X < x+w and y < Y+H and Y < y+h for X,Y,W,H in rects):
            errors.append(f"CELL_OVERLAP:{i}")
        rects.append((x,y,w,h))
    return errors, len(cells)


def inspect(root, state):
    tasks = [t for t in state["tasks"] if t["id"].startswith("shared:") and t["id"] not in {"shared:PREVIEW", "shared:QA"}]
    if len(tasks) != 20 or len({t["id"] for t in tasks}) != 20:
        raise ValueError("Expected 20 distinct shared source tasks")
    rows = []
    for t in sorted(tasks, key=lambda x: x["queue_order"]):
        kind = t["id"].split(":",1)[1]
        row = {"id": t["id"], "status": t["status"], "issues": [], "files": {}}
        rows.append(row)
        records = {}
        for ext in (".png", ".json"):
            paths = [p for p in t["expected_outputs"] if p.startswith("assets/wallpapers/shared/") and p.endswith(ext) and "/previews/" not in p]
            if len(paths) != 1:
                row["issues"].append("CANONICAL_PATH_REQUIRED:"+ext)
                continue
            p = paths[0]
            found = [a for a in t["artifacts"] if a.get("path") == p and active_record(a)]
            if len(found) != 1:
                row["issues"].append("ACTIVE_RECORD_REQUIRED:"+ext)
                continue
            records[ext] = found[0]
            result = check_file(root, p, found[0], None, t["status"] == "DONE")
            row["files"][ext] = result
        if t["status"] != "DONE":
            row["issues"].append("STAGE_NOT_DONE")
        if ".json" in row["files"] and not row["files"][".json"]["errors"] and ".png" in records:
            meta = json.loads(repo_path(root, records[".json"]["path"]).read_bytes())
            png = records[".png"]
            d = declared(meta, png)
            row["declarations"] = d
            for k,v in d.items():
                if v is None:
                    if k != "bytes":
                        row["issues"].append("DECLARATION_MISSING:"+k)
                elif k in png and png[k] != v:
                    row["issues"].append("DECLARATION_CONFLICT:"+k)
            if kind in REPEAT:
                try:
                    value, claims = repeatability(meta)
                    row["repeatability_claims"] = claims
                    if value is not True:
                        row["issues"].append("REPEAT_NOT_DECLARED_TRUE")
                except ValueError:
                    row["issues"].append("REPEAT_CONFLICT")
            if kind in ATLAS:
                issues, count = atlas_errors(meta, d["width"], d["height"])
                row["atlas_cells"] = count
                row["issues"].extend(issues)
        row["native_bytes_pass"] = ".png" in row["files"] and not row["files"][".png"]["errors"]
        row["metadata_bytes_pass"] = ".json" in row["files"] and not row["files"][".json"]["errors"]
        row["technical_preflight_pass"] = row["native_bytes_pass"] and row["metadata_bytes_pass"] and not row["issues"]
    return {"schema_version": 1, "kind": "shared_preflight_diagnostic", "production_ready": False,
            "semantic_visual_qa": "NOT_VERIFIED", "runtime_package": False,
            "source_count": len(rows), "done_count": sum(r["status"] == "DONE" for r in rows),
            "native_bytes_pass_count": sum(r["native_bytes_pass"] for r in rows),
            "metadata_bytes_pass_count": sum(r["metadata_bytes_pass"] for r in rows),
            "technical_preflight_pass_count": sum(r["technical_preflight_pass"] for r in rows),
            "strict_export_input_gate": all(r["technical_preflight_pass"] for r in rows), "sources": rows}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    args = p.parse_args()
    root = args.root.resolve(strict=True)
    state = json.loads((root / "docs/wallpapers/BACKLOG.json").read_bytes())
    report = inspect(root, state)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["strict_export_input_gate"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
