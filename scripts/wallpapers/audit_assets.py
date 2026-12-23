#!/usr/bin/env python3
"""Read-only technical audit of wallpaper outputs recorded in BACKLOG.json.

Defaults to all DONE tasks; repeat --task ID to audit selected tasks instead.
This does NOT verify visual/semantic quality and never updates task statuses.
Documented output waivers use qa.output_waivers=[{path, reason, evidence}].
Their justification is recorded, not automatically judged. Requires Pillow.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys

from PIL import Image

VISUAL = "NOT_AUTOMATICALLY_VERIFIED"
NON_FINAL = {"TODO", "IN_PROGRESS", "REVIEW", "REWORK", "BLOCKED", "SUPERSEDED"}


def issue(code: str, **details) -> dict:
    return {"code": code, **details}


def repo_path(root: Path, relative: str) -> Path:
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Artifact paths must be relative and stay inside --root")
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root):
        raise ValueError("Artifact path resolves outside --root")
    return resolved


def active_record(record: dict) -> bool:
    return not (record.get("candidate") or record.get("historical_commit")
                or record.get("superseded_by") or "/candidates/" in record.get("path", "")
                or record.get("status") in NON_FINAL)


def check_file(root: Path, relative: str, record: dict | None,
               camera_size: tuple | None, done: bool) -> dict:
    result = {"path": relative, "errors": []}
    errors = result["errors"]
    try:
        path = repo_path(root, relative)
        raw = path.read_bytes()
    except (OSError, ValueError) as error:
        errors.append(issue("FILE_UNAVAILABLE", detail=str(error)))
        return result
    result["observed"] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    observed = result["observed"]
    if record is not None:
        for field in ("bytes", "sha256"):
            expected = record.get(field)
            if expected is None:
                errors.append(issue("MISSING_ARTIFACT_FIELD", field=field))
            elif expected != observed[field]:
                errors.append(issue(field.upper() + "_MISMATCH", expected=expected, actual=observed[field]))
    try:
        if path.suffix.lower() == ".json":
            metadata = json.loads(raw)
            observed["json_parse"] = "PASS"
            if done and isinstance(metadata, dict):
                status = str(metadata.get("status", ""))
                if metadata.get("candidate") or metadata.get("production_ready") is False or status in NON_FINAL or status.startswith("PROVISIONAL"):
                    errors.append(issue("CANDIDATE_METADATA_IN_DONE_OUTPUT", metadata_status=status))
        elif path.suffix.lower() == ".png":
            with Image.open(io.BytesIO(raw)) as probe:
                if probe.format != "PNG":
                    raise ValueError("Expected PNG encoding")
                probe.verify()
            with Image.open(io.BytesIO(raw)) as picture:
                picture.load()
                has_alpha = "A" in picture.getbands() or "transparency" in picture.info
                histogram = picture.convert("RGBA").getchannel("A").histogram()
                used = [i for i, count in enumerate(histogram) if count]
                observed.update({"width": picture.width, "height": picture.height,
                    "decoded_mode": picture.mode, "alpha_encoding_present": has_alpha,
                    "palette_trns": picture.mode == "P" and "transparency" in picture.info,
                    "alpha_min": min(used), "alpha_max": max(used),
                    "transparent_pixels": histogram[0], "opaque_pixels": histogram[255],
                    "partial_alpha_pixels": sum(histogram[1:255])})
            opaque_allowed = (relative.startswith("assets/wallpapers/shared/sky_")
                              or "/previews/" in relative)
            # An invisible PNG is not a layer; document absent roles as waivers.
            if observed["alpha_max"] == 0:
                errors.append(issue("EMPTY_VISIBLE_PNG"))
            if not opaque_allowed and not has_alpha:
                errors.append(issue("MISSING_REAL_ALPHA"))
            if record is not None:
                for field in ("width", "height", "alpha_min", "alpha_max"):
                    if field in record and record[field] != observed[field]:
                        errors.append(issue("PNG_METADATA_MISMATCH", field=field,
                                            expected=record[field], actual=observed[field]))
            if camera_size is not None and (observed["width"], observed["height"]) != camera_size:
                errors.append(issue("SCENE_CANVAS_MISMATCH", expected=list(camera_size),
                                    actual=[observed["width"], observed["height"]]))
    except (OSError, ValueError, json.JSONDecodeError) as error:
        errors.append(issue("DECODE_FAILED", detail=str(error)))
    return result


def audit(root: Path, task_ids: list[str] | None = None) -> dict:
    backlog_path = root / "docs/wallpapers/BACKLOG.json"
    backlog_raw = backlog_path.read_bytes()
    backlog = json.loads(backlog_raw)
    tasks = {task["id"]: task for task in backlog["tasks"]}
    # Owner-approved extension queue (local scenes); same record schema, IDs may not collide.
    local_path = root / "docs/wallpapers/BACKLOG-LOCAL.json"
    if local_path.is_file():
        for task in json.loads(local_path.read_bytes())["tasks"]:
            if task["id"] in tasks:
                raise ValueError("Extension task ID collides with BACKLOG.json: " + task["id"])
            tasks[task["id"]] = task
    selected = list(dict.fromkeys(task_ids)) if task_ids else [t["id"] for t in tasks.values() if t["status"] == "DONE"]
    report = {"schema_version": 1, "generated_at": datetime.now(timezone.utc).isoformat(),
        "root": str(root), "backlog_sha256": hashlib.sha256(backlog_raw).hexdigest(),
        "scope": "Explicit task IDs" if task_ids else "All tasks recorded as DONE",
        "semantic_visual_review": VISUAL, "production_readiness": "NOT_DETERMINED_BY_THIS_TOOL",
        "status_changes_performed": False, "errors": [], "tasks": []}
    for task_id in selected:
        if task_id not in tasks:
            report["errors"].append(issue("UNKNOWN_TASK", task_id=task_id))
            continue
        task = tasks[task_id]
        current = {"id": task_id, "backlog_status": task["status"], "errors": [],
                   "semantic_visual_review": VISUAL, "required_outputs": []}
        report["tasks"].append(current)
        errors = current["errors"]
        for dependency in task.get("dependencies", []):
            related = tasks.get(dependency)
            if related is None or related.get("status") not in {"DONE", "N_A"}:
                errors.append(issue("DEPENDENCY_NOT_READY", dependency=dependency,
                                    status=related.get("status") if related else "MISSING"))
            elif related["status"] == "N_A":
                qa = related.get("qa", {})
                if not ((qa.get("na_reason") or qa.get("reason")) and (qa.get("na_evidence") or qa.get("evidence"))):
                    errors.append(issue("UNDOCUMENTED_N_A_DEPENDENCY", dependency=dependency))
        expected = task.get("expected_outputs", [])
        if not expected:
            errors.append(issue("NO_EXPECTED_OUTPUTS"))
        waivers = {}
        for waiver in task.get("qa", {}).get("output_waivers", []) or []:
            if not isinstance(waiver, dict) or waiver.get("path") not in expected or not waiver.get("reason") or not waiver.get("evidence"):
                errors.append(issue("INVALID_OUTPUT_WAIVER", waiver=waiver))
            else:
                waivers[waiver["path"]] = waiver
        camera_size = None
        scene_pngs = [p for p in expected if p.endswith(".png") and "/scenes/" in p and "/previews/" not in p and p not in waivers]
        if scene_pngs:
            try:
                camera = json.loads(repo_path(root, "assets/wallpapers/scenes/" + task["scene_id"] + "/camera.json").read_bytes())
                canvas = camera["canvas"]
                camera_size = (canvas["width"], canvas["height"])
                if not all(isinstance(n, int) and n > 0 for n in camera_size):
                    raise ValueError("Camera canvas dimensions are not fixed positive integers")
            except (OSError, ValueError, KeyError, TypeError) as error:
                errors.append(issue("CAMERA_CANVAS_UNAVAILABLE", detail=str(error)))
                camera_size = None
        for relative in expected:
            if relative in waivers:
                current["required_outputs"].append({"path": relative, "technical_check": "WAIVED_WITH_DOCUMENTED_JUSTIFICATION",
                    "waiver": waivers[relative], "semantic_visual_review": VISUAL, "errors": []})
                continue
            matching = [a for a in task.get("artifacts", []) if a.get("path") == relative]
            active = [a for a in matching if active_record(a)]
            file_result = check_file(root, relative, active[0] if len(active) == 1 else None,
                                     camera_size if relative in scene_pngs else None, task["status"] == "DONE")
            if len(active) != 1:
                file_result["errors"].append(issue("ACTIVE_ARTIFACT_RECORD_REQUIRED", matching_records=len(matching), active_records=len(active)))
            if "/candidates/" in relative or (matching and not active):
                file_result["errors"].append(issue("CANDIDATE_OR_HISTORICAL_OUTPUT"))
            file_result["technical_check"] = "FAIL" if file_result["errors"] else "PASS"
            current["required_outputs"].append(file_result)
        current["non_required_artifacts_not_used_for_gate"] = [a.get("path") for a in task.get("artifacts", []) if a.get("path") not in expected]
        count = len(errors) + sum(len(f["errors"]) for f in current["required_outputs"])
        current["error_count"] = count
        current["technical_integrity_status"] = "FAIL" if count else "PASS"
    report["selected_task_count"] = len(report["tasks"])
    report["checked_required_file_count"] = sum(len(t["required_outputs"]) for t in report["tasks"])
    report["error_count"] = len(report["errors"]) + sum(t["error_count"] for t in report["tasks"])
    report["technical_integrity_status"] = "FAIL" if report["error_count"] else "PASS"
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Repository or complete downloaded snapshot")
    parser.add_argument("--output", type=Path, help="Optional full JSON report path; stdout contains a concise JSON summary when used")
    parser.add_argument("--task", action="append", help="Task ID; may be repeated")
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        report = audit(root, args.task)
        text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            output = args.output.resolve()
            # A report may never replace the backlog, camera or any recorded artifact.
            backlog = json.loads((root / "docs/wallpapers/BACKLOG.json").read_bytes())
            protected = {root / "docs/wallpapers/BACKLOG.json"}
            for task in backlog["tasks"]:
                for relative in task.get("expected_outputs", []) + [a["path"] for a in task.get("artifacts", []) if a.get("path")]:
                    protected.add(repo_path(root, relative))
            if output in protected:
                raise ValueError("Report output cannot overwrite a source artifact or BACKLOG.json")
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(text, encoding="utf-8")
        if args.output:
            summary = {key: report[key] for key in (
                "selected_task_count", "checked_required_file_count", "error_count",
                "technical_integrity_status", "semantic_visual_review", "production_readiness")}
            summary["report_path"] = str(args.output)
            print(json.dumps(summary, ensure_ascii=False))
        else:
            print(text, end="")
        return 1 if report["error_count"] else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"technical_integrity_status": "ERROR", "error": str(error),
                          "semantic_visual_review": VISUAL, "status_changes_performed": False}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
