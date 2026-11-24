#!/usr/bin/env python3
"""Build actual shared wallpaper QA rasters on a complete repository checkout.

Outputs are diagnostic PREVIEW candidates, NOT automatic acceptance.
Read pixels from all twenty checked-in shared PNGs; verify their SHA-256
against the canonical backlog before rendering. Requires Pillow.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageChops
from verify_base_layers import compose_verified_base

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT / "assets/wallpapers/shared"
OUT = SHARED / "previews"
BACKLOG = ROOT / "docs/wallpapers/BACKLOG.json"
MASTER = ROOT / "assets/wallpapers/scenes/zyrardow-hiellego/base_reference.png"
EXPECTED_MASTER_SHA = "fcf2e9365cb0edb8b99da330548481c4e8c4b092e84e994fe881b54946454126"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def font(size):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()

def fit(img, w, h):
    out = img.copy()
    out.thumbnail((w, h), Image.Resampling.LANCZOS)
    return out

def centered(dst, sprite, x, y):
    dst.alpha_composite(sprite, (x+(dst.width-sprite.width)//2, y))

def main():
    state = json.loads(BACKLOG.read_text(encoding="utf8"))
    tasks = sorted((t for t in state["tasks"] if t["id"].startswith("shared:")
                    and t["id"] not in ("shared:PREVIEW", "shared:QA")
                    and t["status"] == "DONE"), key=lambda t: t["queue_order"])
    if len(tasks) != 20:
        raise AssertionError(f"Expected 20 approved shared input records, got {len(tasks)}")
    sources, evidence = [], []
    for task in tasks:
        matches = [a for a in task.get("artifacts", [])
                   if a.get("path", "").startswith("assets/wallpapers/shared/")
                   and a["path"].endswith(".png")
                   and "/previews/" not in a["path"]
                   and not a.get("candidate")]
        if len(matches) != 1:
            raise AssertionError(f"Ambiguous committed PNG for {task['id']}: {len(matches)}")
        rec = matches[0]
        path = ROOT / rec["path"]
        raw = path.read_bytes()
        if sha(raw) != rec["sha256"] or len(raw) != rec["bytes"]:
            raise AssertionError(f"Input integrity mismatch: {path}")
        with Image.open(path) as probe:
            if probe.format != "PNG":
                raise AssertionError(f"Not PNG: {path}")
            probe.verify()
        with Image.open(path) as probe:
            pic = probe.convert("RGBA")
        if ("width" in rec and pic.width != rec["width"]) or ("height" in rec and pic.height != rec["height"]):
            raise AssertionError(f"Dimensions mismatch: {path}")
        hist = pic.getchannel("A").histogram()
        meta_path = path.with_suffix(".json")
        meta = json.loads(meta_path.read_text(encoding="utf8"))
        tiling = meta.get("tileable", meta.get("compositing", {}).get("tileable",
                         meta.get("compositing", {}).get("repeatable", False)))
        evidence.append({"id":task["id"],"path":rec["path"],"bytes":len(raw),
            "sha256":sha(raw),"size":[pic.width,pic.height],
            "alpha":{"transparent":hist[0],"partial":sum(hist[1:255]),"opaque":hist[255],
                     "min":next(i for i,v in enumerate(hist) if v),
                     "max":next(i for i in range(255,-1,-1) if hist[i])},
            "declared_tileable":tiling})
        sources.append((task, pic))

    OUT.mkdir(parents=True, exist_ok=True)
    # 20 actual sources, same pixels shown on both a dark and a light ground.
    fw, fh, cols = 360, 218, 5
    contact = Image.new("RGBA", (fw*cols, fh*4), (22,27,35,255))
    dc = ImageDraw.Draw(contact)
    ff = font(15)
    for i,(task,pic) in enumerate(sources):
        x,y=(i%cols)*fw,(i//cols)*fh
        dc.rounded_rectangle((x+4,y+4,x+fw-4,y+fh-4),radius=8,outline=(87,98,111),width=1)
        dc.text((x+12,y+8),task["id"],fill="white",font=ff)
        half_w = 166
        preview = fit(pic,154,154)
        for j,color in enumerate(((24,35,50,255),(227,230,234,255))):
            ox=x+10+j*170
            bg=Image.new("RGBA",(half_w,166),color)
            bg.alpha_composite(preview,((half_w-preview.width)//2,(166-preview.height)//2))
            contact.alpha_composite(bg,(ox,y+32))
        dc.text((x+12,y+201),f"{pic.width}x{pic.height}",fill=(194,202,214),font=font(10))
    contact_path=OUT/"contact_sheet.png"
    contact.convert("RGB").save(contact_path,format="PNG",optimize=True,compress_level=9)

    # Deliberately hard-repeated 2x2 test for chosen effects.
    chosen=["shared:FOG_FAR","shared:FOG_NEAR","shared:RAIN_FINE","shared:RAIN_HEAVY"]
    tiles=Image.new("RGBA",(640*2,260*2),(17,25,34,255))
    dt=ImageDraw.Draw(tiles)
    issues=[]
    for i,ident in enumerate(chosen):
        pic=next(p for t,p in sources if t["id"]==ident)
        source=fit(pic,300,105)
        x,y=(i%2)*640,(i//2)*260
        dt.text((x+10,y+7),ident+" — HARD REPEAT 2x2 (diagnostic, not seamless)",fill="white",font=font(13))
        ground=Image.new("RGBA",(600,210),(49,64,76,255))
        for dy in (0,105):
            for dx in (0,300):
                ground.alpha_composite(source,(dx,dy))
        tiles.alpha_composite(ground,(x+12,y+30))
        dt.line([(x+12+300,y+30),(x+12+300,y+240)],fill=(232,91,82,255),width=1)
        dt.line([(x+12,y+135),(x+612,y+135)],fill=(232,91,82,255),width=1)
        issues.append({"id":ident,"repeat":"hard repetition demonstrated only",
                       "left_right_alpha_diff_mean":sum(abs(source.getchannel("A").getpixel((0,j))-source.getchannel("A").getpixel((source.width-1,j))) for j in range(source.height))/source.height,
                       "top_bottom_alpha_diff_mean":sum(abs(source.getchannel("A").getpixel((j,0))-source.getchannel("A").getpixel((j,source.height-1))) for j in range(source.width))/source.width})
    tiles_path=OUT/"tile_edges.png"
    tiles.convert("RGB").save(tiles_path,format="PNG",optimize=True,compress_level=9)

    # A real 1:1 BASE composite. BASE remains an explicitly unapproved fixture.
    raw_master=MASTER.read_bytes()
    if sha(raw_master)!=EXPECTED_MASTER_SHA:
        raise AssertionError("Frozen Hiellego BASE master changed")
    base, base_validation = compose_verified_base(ROOT, "zyrardow-hiellego")
    by_id={t["id"]:p for t,p in sources}
    sky=ImageOps.fit(by_id["shared:SKY_DAY"],base.size,Image.Resampling.LANCZOS)
    cloud=ImageOps.fit(by_id["shared:CLOUD_OVERCAST"],base.size,Image.Resampling.LANCZOS)
    rain=ImageOps.fit(by_id["shared:RAIN_FINE"],base.size,Image.Resampling.LANCZOS)
    comp=Image.alpha_composite(Image.alpha_composite(sky,cloud),base)
    comp=Image.alpha_composite(comp,rain)
    scene_path=OUT/"hiellego_weather_fixture_native.png"
    comp.convert("RGB").save(scene_path,format="PNG",optimize=True,compress_level=9)

    outputs=[]
    for path in (contact_path,tiles_path,scene_path):
        raw=path.read_bytes()
        with Image.open(path) as im:
            im.load()
            outputs.append({"path":str(path.relative_to(ROOT)),"sha256":sha(raw),
                "bytes":len(raw),"size":[im.width,im.height],"mode":im.mode,
                "verified_decodable":True})
    report={"task_id":"shared:PREVIEW","status":"REVIEW","created_at":datetime.now(timezone.utc).isoformat(),
        "method":"Pillow source-over compositing of exact checked-in image pixels",
        "generation_calls":0,"verified_shared_source_count":len(sources),"source_files":evidence,
        "outputs":outputs,"seam_tests":issues,
        "base_layer_registration": base_validation,
        "master":{"path":str(MASTER.relative_to(ROOT)),"sha256":sha(raw_master),"size":list(base.size),
                  "acceptance":"FIXTURE ONLY; BASE remains REVIEW"},
        "limits":["Individual large source PNGs were decoded at native resolution; contact sheet uses scaled thumbnails",
                  "Hard 2x2 repetition is diagnostic, not a claim of tileability",
                  "No automatic visual/semantic approval, animation proof or app renderer",
                  "Native Hiellego composite now composes three independently hash-verified registered BASE PNG layers; no local occlusion/semantic QA, fixture only"],
        "visual_review":"PENDING_HUMAN_REVIEW","production_approved":False}
    report_path=OUT/"preview_report.json"
    report_path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print(json.dumps({"status":"CREATED_REVIEW","20_sources":len(sources),
        "outputs":outputs,"report_path":str(report_path.relative_to(ROOT))},ensure_ascii=False))

if __name__=="__main__":
    main()
