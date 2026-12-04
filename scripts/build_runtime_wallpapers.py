#!/usr/bin/env python3
"""Packs the generated wallpaper layers into the APK runtime format.

For every scene the registered BASE layers (all on one 1672x941 canvas, sky already removed) are
composited bottom-to-top into one RGBA foreground. Residual chroma-violet key colour along alpha
edges is removed. The foreground and the four shared skies are written as WebP (alpha kept) to
overlay/app/src/main/assets/drivedeck/, together with index.json (SHA-256 of every runtime file
and of every source layer, plus the source status). The app draws: sky -> celestial/clouds ->
foreground -> weather -> readability veil.

Only files listed here reach the APK. Run from the repository root:
    python3 scripts/build_runtime_wallpapers.py [--check]
--check fails if any source layer listed in the committed index.json changed or is missing
(WebP bytes are not compared: encoders differ between Pillow/libwebp versions).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
WP = ROOT / "assets" / "wallpapers"
OUT = ROOT / "overlay" / "app" / "src" / "main" / "assets" / "drivedeck"
CANVAS = (1672, 941)
FB = "candidates/field-batch-v1"

# App scene ID -> source directory and layer order (bottom to top), as in each base_manifest.json.
CITY_LAYERS = ["terrain_far.png", "terrain_near.png", "architecture.png"]
SCENES: dict[str, dict] = {
    "ZYRARDOW_KOSCIOL": {"dir": f"{FB}/zyrardow-kosciol", "layers": CITY_LAYERS},
    "WARSAW": {"dir": f"{FB}/warszawa-pkin", "layers": CITY_LAYERS},
    "KRAKOW": {"dir": f"{FB}/krakow-sukiennice", "layers": CITY_LAYERS},
    "GDANSK": {"dir": f"{FB}/gdansk-zuraw", "layers": CITY_LAYERS},
    "GDYNIA": {"dir": f"{FB}/gdynia-dar-pomorza", "layers": CITY_LAYERS},
    "WROCLAW": {"dir": f"{FB}/wroclaw-ratusz", "layers": CITY_LAYERS},
    "POZNAN": {"dir": f"{FB}/poznan-ratusz", "layers": CITY_LAYERS},
    "LODZ": {"dir": f"{FB}/lodz-manufaktura", "layers": CITY_LAYERS},
    "KATOWICE": {"dir": f"{FB}/katowice-spodek", "layers": CITY_LAYERS},
    "SZCZECIN": {"dir": f"{FB}/szczecin-waly-chrobrego", "layers": CITY_LAYERS},
    "BALTIC": {"dir": "candidates/region-baltyk-v1", "layers": ["terrain_far.png", "terrain_near.png", "water.png"]},
    "KASZUBY": {"dir": "candidates/region-kaszuby-v1", "layers": ["terrain_far.png", "terrain_near.png", "water.png"]},
    "MASURIA": {"dir": "candidates/region-mazury-v2", "layers": ["terrain_far.png", "water.png", "terrain_near.png", "reeds_front.png"]},
    "JURA": {"dir": "candidates/region-jura-v1", "layers": ["terrain_far.png", "terrain_near.png", "architecture.png"]},
    "TATRY": {"dir": "candidates/region-tatry-v1", "layers": ["terrain_far.png", "water.png", "terrain_near.png"]},
    "BIESZCZADY": {"dir": "candidates/region-bieszczady-v1", "layers": ["terrain_far.png", "terrain_near.png", "flora_front.png"]},
    "ROZTOCZE": {"dir": "candidates/region-roztocze-v1", "layers": ["terrain_far.png", "water.png", "terrain_near.png", "architecture.png"],
                 # Pine crowns above the lake (rows < 440) kept lavender key in their gaps.
                 "canopy_gap_rows": 440},
}

# Layers replaced by the wallpaper runner's local edge/aperture repairs (same canvas, few pixels).
REPAIRED = {
    f"{FB}/warszawa-pkin/architecture.png": "candidates/warszawa-pkin-field-v1-edge-20261202/architecture.png",
    f"{FB}/krakow-sukiennice/architecture.png": "candidates/krakow-sukiennice-field-v1-edge-20261203/architecture.png",
    f"{FB}/gdansk-zuraw/architecture.png": "candidates/gdansk-zuraw-field-v1-edge-20261203/architecture.png",
    f"{FB}/wroclaw-ratusz/architecture.png": "candidates/wroclaw-ratusz-field-v1-edge-20261203/architecture.png",
    f"{FB}/poznan-ratusz/architecture.png": "candidates/poznan-ratusz-field-v1-edge-20261203/architecture.png",
    f"{FB}/szczecin-waly-chrobrego/architecture.png": "candidates/szczecin-waly-chrobrego-field-v1-apertures-20261203/architecture.png",
}

# Single RGB masters delivered by the runner (phone intake, ACCEPT_FOR_REPAIR, not BASE DONE),
# painted on a flat magenta key. The key is removed here; layers/masks come later in production.
MASTERS: dict[str, str] = {
    "BIALYSTOK": "candidates/bialystok-palac-branickich-local-intake-bb5c599a3584ba3d/master.png",
    "BIELSKO_BIALA": "candidates/bielsko-biala-ratusz-local-intake-3da1c4292a7f0518/master.png",
    "BYDGOSZCZ": "candidates/bydgoszcz-spichrze-local-intake-31f1e1c76755cf3e/master.png",
    "CZESTOCHOWA": "candidates/czestochowa-jasna-gora-local-intake-bf5db20f651c264c/master.png",
    "GLIWICE": "candidates/gliwice-radiostacja-local-intake-527c9afc5262d6ea/master.png",
    "GRODZISK_MAZOWIECKI": "candidates/grodzisk-mazowiecki-kosciol-local-intake-7c87d1e895ec135b/master.png",
    "KIELCE": "candidates/kielce-palac-biskupow-local-intake-04a0dad205b33eed/master.png",
    "LUBLIN": "candidates/lublin-brama-krakowska-local-intake-7fc2289c2241bb1b/master.png",
    "MSZCZONOW": "candidates/mszczonow-kosciol-local-intake-cafc3129344524eb/master.png",
    "OLSZTYN": "candidates/olsztyn-zamek-local-intake-d5f364ad2c8ae066/master.png",
    "OPOLE": "candidates/opole-ratusz-local-intake-3e193d704a07a889/master.png",
    "RADOM": "candidates/radom-ratusz-local-intake-c38a8adce93a2df2/master.png",
    "RZESZOW": "candidates/rzeszow-ratusz-local-intake-13003ed8cebc4f22/master.png",
    "WISKITKI": "candidates/wiskitki-kosciol-local-intake-a2b81b9fe15e96a4/master.png",
    "ZABRZE": "candidates/zabrze-wieza-cisnien-local-intake-15973b75cc5ed04c/master.png",
}

# Masters whose key shows through thin bare branches: the low (natural) interior threshold.
MASTER_FOLIAGE = {"BIALYSTOK"}

# Landscapes without genuinely violet objects: foliage gaps get the stronger key removal.
NATURAL = {"BALTIC", "KASZUBY", "MASURIA", "JURA", "TATRY", "BIESZCZADY", "ROZTOCZE"}

# Żyrardów, Hiellego: base v7 + trees planted in every concrete planter of the left row.
# Planter openings measured on the v7 base (1672x941): centre of the soil opening and the outer
# width of the planter, nearest first. Width shrinks with distance, so it sets the tree scale.
HIELLEGO_BASE = [f"scenes/zyrardow-hiellego/{n}" for n in CITY_LAYERS]
HIELLEGO_PLANTERS = [  # (centre x, centre y, outer width)
    (150, 876, 300),
    (333, 750, 190),
    (380, 718, 125),
    (404, 707, 90),
    (416, 698, 70),
    (427, 691, 57),
    (436, 685, 47),
    (443, 680, 39),
    (450, 675, 33),
]
# Tree height (trunk root to crown top) as a multiple of the planter width.
TREE_HEIGHT_PER_PLANTER_WIDTH = 0.8
# Two drawn tree designs with their root anchors (vegetation_anchors.json).
HIELLEGO_TREES = [
    {"trunk": f"{FB}/zyrardow-hiellego/trunks_front.png", "crown": f"{FB}/zyrardow-hiellego/crowns_{{season}}_front.png", "root": (240, 873)},
    {"trunk": f"{FB}/zyrardow-hiellego/trunks_back.png", "crown": f"{FB}/zyrardow-hiellego/crowns_{{season}}_back.png", "root": (350, 747)},
]
SEASONS = ("spring", "summer", "autumn", "winter")

SKIES = {phase: f"shared/sky_{phase}.png" for phase in ("dawn", "day", "dusk", "night")}
# Celestial textures: neutral full lunar disc (phase is drawn by the app) and its soft halo.
BODIES = {"moon": ("shared/moon_disc.png", 256), "moon_halo": ("shared/moon_halo.png", 256)}
SKY_SIZE = (1024, 576)  # smooth gradients: half resolution is visually identical and 4x lighter
WEBP_FOREGROUND = dict(format="WEBP", quality=88, method=6, alpha_quality=100, exact=False)
WEBP_SKY = dict(format="WEBP", quality=90, method=6)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_layer(rel: str) -> tuple[Image.Image, dict]:
    path = WP / rel
    raw = path.read_bytes()
    im = Image.open(io.BytesIO(raw))
    if im.size != CANVAS:
        raise SystemExit(f"{rel}: size {im.size} != {CANVAS}")
    return im.convert("RGBA"), {"path": f"assets/wallpapers/{rel}", "sha256": sha256(raw)}


KEY = np.array([206.0, 21.0, 239.0])  # generation chroma key #CE15EF


def violet_excess(rgb: np.ndarray) -> np.ndarray:
    """How far a pixel leans to the key: min(R, B) - G (foliage, stone, brick are <= ~15)."""
    rgb = rgb.astype(np.float32)
    return np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]


def violet_mask(rgb: np.ndarray) -> np.ndarray:
    return violet_excess(rgb) > 60


def edge_band(alpha: np.ndarray, radius: int = 3) -> np.ndarray:
    """Visible pixels within `radius` px of a transparent pixel (where key spill can survive)."""
    hole = alpha < 250
    grown = hole.copy()
    for _ in range(radius):
        g = grown.copy()
        g[1:, :] |= grown[:-1, :]
        g[:-1, :] |= grown[1:, :]
        g[:, 1:] |= grown[:, :-1]
        g[:, :-1] |= grown[:, 1:]
        grown = g
    return grown & (alpha > 0)


def despill(im: Image.Image, interior_threshold: float = 35.0, key: np.ndarray = KEY) -> tuple[Image.Image, dict]:
    """Unmixes the chroma key: P = t*KEY + (1-t)*F. Key share t comes from the violet excess.

    Sky seen through gaps (crowns, rigging) was painted as key colour, partly blended with the
    object. Each such pixel gets its estimated object colour F back and alpha * (1 - t). Near
    alpha edges a lower threshold is used; inside objects only clearly violet pixels change, so
    pink facades and red brick are untouched. Natural scenes (no real violet objects) use a low
    interior threshold, because key showing through foliage was blended with dark green.
    """
    a = np.array(im).astype(np.float32)
    rgb, alpha = a[..., :3], a[..., 3]
    excess = violet_excess(rgb)
    before = int(((excess > 60) & (alpha > 0)).sum())
    band = edge_band(alpha.astype(np.uint8))
    threshold = np.where(band, min(20.0, interior_threshold), interior_threshold)
    selected = (excess > threshold) & (alpha > 0) & (rgb[..., 2] > rgb[..., 1]) & (rgb[..., 0] > rgb[..., 1])
    key_excess = float(min(key[0], key[2]) - key[1])  # 185 for the field batch key
    t = np.clip(excess / key_excess, 0.0, 1.0)
    t = np.where(selected, t, 0.0)
    gone = t > 0.85
    keep = selected & ~gone
    denom = np.maximum(1.0 - t, 0.15)[..., None]
    unmixed = np.clip((rgb - t[..., None] * key) / denom, 0, 255)
    rgb = np.where(keep[..., None], unmixed, rgb)
    alpha = np.where(keep, alpha * (1.0 - t), alpha)
    alpha = np.where(gone, 0.0, alpha)
    out_arr = np.dstack([rgb, alpha]).round().astype(np.uint8)
    out = Image.fromarray(out_arr, "RGBA")
    after = int(((violet_excess(out_arr[..., :3]) > 60) & (out_arr[..., 3] > 0)).sum())
    return out, {"violet_pixels_before": before, "violet_pixels_after": after,
                 "pixels_unmixed": int(keep.sum()), "pixels_removed": int(gone.sum())}


def canopy_gaps(im: Image.Image, rows: int) -> tuple[Image.Image, int]:
    """In a foliage-only band, bluish-violet pixels are sky seen through the crowns: clear them.

    Foliage is green-dominant, so B clearly above G marks residual key. Strong cases become
    transparent (the real sky shows through), weaker ones are neutralised to a dark green.
    """
    a = np.array(im).astype(np.float32)
    band = a[:rows]
    r, g, b, al = band[..., 0], band[..., 1], band[..., 2], band[..., 3]
    lean = b - g
    hit = (al > 0) & (b > r) & (lean > 12)
    clear = hit & (lean > 25)
    soft = hit & ~clear
    band[..., 3] = np.where(clear, 0.0, al)
    for channel, factor in ((0, 0.75), (1, 1.0), (2, 0.65)):
        band[..., channel] = np.where(soft, g * factor, band[..., channel])
    a[:rows] = band
    return Image.fromarray(a.round().astype(np.uint8), "RGBA"), int(hit.sum())


def composite(layers: list[str], interior_threshold: float = 35.0) -> tuple[Image.Image, list[dict], dict]:
    canvas = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    sources = []
    for rel in layers:
        im, info = load_layer(REPAIRED.get(rel, rel))
        canvas.alpha_composite(im)
        sources.append(info)
    canvas, report = despill(canvas, interior_threshold)
    return canvas, sources, report


def key_out_master(rel: str, interior_threshold: float = 35.0) -> tuple[Image.Image, list[dict], dict]:
    """Flat magenta background of an RGB master -> transparent, then the same unmixing as layers.

    The key colour is measured on the top row (always background in these masters). Pixels at
    least 85 % key become transparent first, so the following despill treats their neighbours
    as alpha edges (lower threshold) and unmixes the blended fringe and sky seen through gaps.
    """
    im, info = load_layer(rel)
    a = np.array(im).astype(np.float32)
    top = a[0, :, :3][a[0, :, 3] > 0]
    key = np.median(top, axis=0) if len(top) and violet_excess(np.median(top, axis=0)[None])[0] > 150 else KEY
    key_excess = float(min(key[0], key[2]) - key[1])
    t = np.clip(violet_excess(a[..., :3]) / key_excess, 0.0, 1.0)
    keyish = (a[..., 2] > a[..., 1]) & (a[..., 0] > a[..., 1])
    a[..., 3] = np.where((t > 0.85) & keyish, 0.0, a[..., 3])
    out, report = despill(Image.fromarray(a.round().astype(np.uint8), "RGBA"), interior_threshold, key)
    report["key_rgb"] = [round(float(c), 1) for c in key]
    return out, [info], report


def encode(im: Image.Image, opts: dict) -> bytes:
    buf = io.BytesIO()
    im.save(buf, **opts)
    return buf.getvalue()


def groundline_top(im: Image.Image) -> float:
    """Highest row with any visible foreground pixel, as a fraction (for the vector fallback horizon)."""
    alpha = np.array(im)[..., 3]
    rows = np.where(alpha.max(axis=1) > 0)[0]
    return round(float(rows[0]) / im.height, 4) if len(rows) else 1.0


def status_of(rel_dir: str) -> str:
    manifest = WP / rel_dir / "base_manifest.json"
    if manifest.is_file():
        return json.loads(manifest.read_text(encoding="utf-8")).get("status", "UNKNOWN")
    return "UNKNOWN"


def tree_sprite(design: dict, season: str, crop_box=None) -> tuple[Image.Image, list[dict], tuple[int, int, int, int]]:
    """Trunk + (seasonal) crown of one drawn tree, cropped to the summer silhouette."""
    trunk, trunk_info = load_layer(design["trunk"])
    layer = trunk.copy()
    sources = [trunk_info]
    if season != "winter":
        crown, crown_info = load_layer(design["crown"].format(season=season))
        layer.alpha_composite(crown)
        sources.append(crown_info)
    if crop_box is None:
        summer = trunk.copy()
        summer.alpha_composite(load_layer(design["crown"].format(season="summer"))[0])
        crop_box = summer.getbbox()
    return layer.crop(crop_box), sources, crop_box


def plant_hiellego(season: str) -> tuple[Image.Image, list[dict]]:
    """Plants one tree in the middle of every planter opening, scaled by perspective.

    Height = TREE_HEIGHT_PER_PLANTER_WIDTH x planter width, measured on the summer silhouette so
    every season has the same tree size; the two designs alternate and every other tree is
    mirrored. Drawn from the farthest planter to the nearest, so nearer crowns overlap.
    """
    layer = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    sources: dict[str, dict] = {}
    sprites = []
    for design in HIELLEGO_TREES:
        sprite, src, box = tree_sprite(design, season)
        for item in src:
            sources[item["path"]] = item
        root_in_sprite = (design["root"][0] - box[0], design["root"][1] - box[1])
        sprites.append((sprite, root_in_sprite))
    for index in reversed(range(len(HIELLEGO_PLANTERS))):
        cx, cy, width = HIELLEGO_PLANTERS[index]
        sprite, (rx, ry) = sprites[index % 2]
        mirrored = index % 4 in (2, 3)
        if mirrored:
            sprite = sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            rx = sprite.width - 1 - rx
        scale = TREE_HEIGHT_PER_PLANTER_WIDTH * width / ry  # ry = root depth below the crown top
        w = max(1, round(sprite.width * scale))
        h = max(1, round(sprite.height * scale))
        resized = sprite.resize((w, h), Image.LANCZOS)
        left = round(cx - rx * scale)
        top = round(cy - ry * scale)
        layer.alpha_composite(resized, (max(left, 0), max(top, 0)), (max(-left, 0), max(-top, 0)))
    return layer, list(sources.values())


def build() -> tuple[dict, dict[str, bytes]]:
    files: dict[str, bytes] = {}
    index = {
        "schema": 1,
        "canvas": list(CANVAS),
        "note": "Generated by scripts/build_runtime_wallpapers.py. Source layers and masters are "
                "candidates (REVIEW/REWORK), used in the app by owner decision of 2026-11-28; "
                "runner masters and local repairs added 2026-12-04.",
        "skies": {},
        "bodies": {},
        "scenes": {},
    }
    for phase, rel in SKIES.items():
        raw = (WP / rel).read_bytes()
        im = Image.open(io.BytesIO(raw)).convert("RGB").resize(SKY_SIZE, Image.LANCZOS)
        data = encode(im, WEBP_SKY)
        name = f"sky/{phase}.webp"
        files[name] = data
        index["skies"][phase] = {"file": name, "sha256": sha256(data), "source": {"path": f"assets/wallpapers/{rel}", "sha256": sha256(raw)}}

    for key, (rel, size) in BODIES.items():
        raw = (WP / rel).read_bytes()
        im = Image.open(io.BytesIO(raw)).convert("RGBA").resize((size, size), Image.LANCZOS)
        data = encode(im, WEBP_FOREGROUND)
        name = f"sky/{key}.webp"
        files[name] = data
        index["bodies"][key] = {"file": name, "sha256": sha256(data), "source": {"path": f"assets/wallpapers/{rel}", "sha256": sha256(raw)}}

    def add(scene_id: str, key: str, layers: list[str], status: str, gap_rows: int = 0) -> dict:
        im, sources, report = composite(layers, 12.0 if scene_id in NATURAL else 35.0)
        if gap_rows:
            im, report["canopy_gap_pixels"] = canopy_gaps(im, gap_rows)
        data = encode(im, WEBP_FOREGROUND)
        name = f"scenes/{key}.webp"
        files[name] = data
        return {"file": name, "sha256": sha256(data), "bytes": len(data), "top": groundline_top(im),
                "source_status": status, "sources": sources, "despill": report}

    for scene_id, rel in MASTERS.items():
        im, sources, report = key_out_master(rel, 12.0 if scene_id in MASTER_FOLIAGE else 35.0)
        data = encode(im, WEBP_FOREGROUND)
        name = f"scenes/{scene_id.lower()}.webp"
        files[name] = data
        index["scenes"][scene_id] = {"default": {
            "file": name, "sha256": sha256(data), "bytes": len(data), "top": groundline_top(im),
            "source_status": "REWORK (ACCEPT_FOR_REPAIR master)", "sources": sources, "despill": report}}

    for scene_id, spec in SCENES.items():
        key = scene_id.lower()
        entry = add(scene_id, key, [f"{spec['dir']}/{n}" for n in spec["layers"]], status_of(spec["dir"]),
                    spec.get("canopy_gap_rows", 0))
        index["scenes"][scene_id] = {"default": entry}

    hiellego = {}
    base, base_sources, base_report = composite(HIELLEGO_BASE)
    for season in SEASONS:
        trees, tree_sources = plant_hiellego(season)
        im = base.copy()
        im.alpha_composite(trees)
        data = encode(im, WEBP_FOREGROUND)
        name = f"scenes/zyrardow_{season}.webp"
        files[name] = data
        hiellego[season] = {"file": name, "sha256": sha256(data), "bytes": len(data), "top": groundline_top(im),
                            "source_status": status_of("scenes/zyrardow-hiellego"),
                            "sources": base_sources + tree_sources, "despill": base_report,
                            "planting": {"planters": len(HIELLEGO_PLANTERS), "height_per_width": TREE_HEIGHT_PER_PLANTER_WIDTH}}
    index["scenes"]["ZYRARDOW"] = {"default": hiellego["summer"], **hiellego}
    return index, files


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        index_path = OUT / "index.json"
        if not index_path.is_file():
            print("missing index.json: run scripts/build_runtime_wallpapers.py", file=sys.stderr)
            return 1
        committed = json.loads(index_path.read_text(encoding="utf-8"))
        stale = []
        entries = [v for scene in committed["scenes"].values() for v in scene.values()]
        extras = list(committed["skies"].values()) + list(committed.get("bodies", {}).values())
        sources = [src for e in entries for src in e["sources"]] + [x["source"] for x in extras]
        for src in sources:
            path = ROOT / src["path"]
            if not path.is_file() or sha256(path.read_bytes()) != src["sha256"]:
                stale.append(src["path"])
        for e in entries + extras:
            path = OUT / e["file"]
            if not path.is_file() or sha256(path.read_bytes()) != e["sha256"]:
                stale.append(e["file"])
        if stale:
            print("runtime wallpapers out of date:", *sorted(set(stale)), sep="\n  ", file=sys.stderr)
            return 1
        print(f"runtime wallpapers up to date ({len(set(s['path'] for s in sources))} sources)")
        return 0
    index, files = build()
    text = json.dumps(index, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    for name, data in files.items():
        target = OUT / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (OUT / "index.json").write_text(text, encoding="utf-8")
    total = sum(len(d) for d in files.values())
    print(f"wrote {len(files)} files, {total / 1e6:.1f} MB, to {OUT.relative_to(ROOT)}")
    for sid, entry in index["scenes"].items():
        d = entry["default"]["despill"]
        print(f"  {sid:18} {entry['default']['bytes'] / 1e3:7.0f} kB  top={entry['default']['top']:.2f}  "
              f"violet {d['violet_pixels_before']}->{d['violet_pixels_after']}  status={entry['default']['source_status']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
