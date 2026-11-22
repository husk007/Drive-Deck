#!/usr/bin/env python3
"""Create Hiellego BASE candidates (REVIEW only) from one pinned transparent source. Requires Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
import hashlib, json

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/"assets/wallpapers/candidates/zyrardow_hiellego_architecture_v2.png"
OUT=ROOT/"assets/wallpapers/candidates/hiellego_base_split_v4"
SOURCE_HASH="0537c450c8ec5e8950b0b22b843bfb85dcb6f1a3a86595b37c3b1a80bb53da65"


def _difference_metrics(reference, candidate):
    """Measure each channel separately; RGBA getbbox can hide RGB errors."""
    if reference.mode != candidate.mode or reference.size != candidate.size:
        raise ValueError("Comparison requires identical image modes and dimensions")
    difference = ImageChops.difference(reference, candidate)
    changed = Image.new("L", reference.size, 0)
    channels = {}
    pixel_count = reference.width * reference.height
    for name, band in zip(difference.getbands(), difference.split()):
        channels[name] = {
            "max_absolute_error": band.getextrema()[1],
            "different_pixels": pixel_count - band.histogram()[0],
        }
        changed = ImageChops.lighter(changed, band)
    different_pixels = pixel_count - changed.histogram()[0]
    bbox = changed.getbbox()  # A single L band, so alpha cannot hide RGB errors.
    return {
        "equal": different_pixels == 0,
        "different_pixels": different_pixels,
        "difference_bbox": list(bbox) if bbox is not None else None,
        "channels": channels,
    }


def compare_reconstruction(original, reconstructed):
    """Return strict RGBA and rendered RGB checks without changing input pixels.

    Hidden RGB differences at alpha zero are reported and fail strict equality,
    even when they do not alter the three rendered comparisons.
    """
    if original.mode != "RGBA" or reconstructed.mode != "RGBA":
        raise ValueError("Reconstruction checks require RGBA images")
    rgba = _difference_metrics(original, reconstructed)
    backgrounds = {
        "black": (0, 0, 0, 255),
        "white": (255, 255, 255, 255),
        "color": (37, 117, 193, 255),
    }
    composites = {}
    for name, color in backgrounds.items():
        background = Image.new("RGBA", original.size, color)
        rendered_original = Image.alpha_composite(background, original).convert("RGB")
        rendered_reconstructed = Image.alpha_composite(background, reconstructed).convert("RGB")
        composites[name] = {
            "background_rgba": list(color),
            **_difference_metrics(rendered_original, rendered_reconstructed),
        }
    return {
        "method": "exact per-channel RGBA plus RGB composites on three backgrounds",
        "rgba": rgba,
        "composites": composites,
        "pass": rgba["equal"] and all(item["equal"] for item in composites.values()),
    }


def main():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SOURCE_HASH
    original=Image.open(SOURCE).convert("RGBA")
    assert original.size==(1672,941)
    w,h=original.size
    road=Image.new("L",(w,h),0)
    ImageDraw.Draw(road).polygon([(0,941),(1672,941),(1470,805),(1160,693),(1050,630),(690,630),(605,690),(370,805)],fill=255)
    far=road.copy();near=road.copy()
    ImageDraw.Draw(far).rectangle((0,785,w,h),fill=0)
    ImageDraw.Draw(near).rectangle((0,0,w,784),fill=0)
    masks=[("terrain_far.png",far),("terrain_near.png",near),("architecture.png",ImageChops.invert(road))]
    OUT.mkdir(parents=True,exist_ok=True)
    composite=Image.new("RGBA",(w,h));files=[]
    for name,mask in masks:
        layer=original.copy()
        layer.putalpha(ImageChops.multiply(original.getchannel("A"),mask))
        p=OUT/name;layer.save(p,optimize=True)
        b=p.read_bytes()
        files.append({"path":name,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"width":w,"height":h,"alpha":list(layer.getchannel("A").getextrema())})
        composite=Image.alpha_composite(composite,layer)
    reconstruction = compare_reconstruction(original, composite)
    meta={"scene":"zyrardow-hiellego","status":"REVIEW","source_sha256":SOURCE_HASH,"canvas":[w,h],
          "pixel_reconstruction_pass":reconstruction["pass"],"geometric_classification_pass":False,
          "reconstruction_metrics":reconstruction,
          "notes":"Boundary is provisional, separate paved roadway from architectural fixtures before promotion to BASE.",
          "files":files}
    (OUT/"qa_split.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(meta,ensure_ascii=False,indent=2))
    if not reconstruction["pass"]:
        raise RuntimeError("Source reconstruction differs; inspect qa_split.json channel and background metrics")


if __name__=="__main__":main()
