#!/usr/bin/env python3
"""Create Hiellego BASE candidates (REVIEW only) from one pinned transparent source. Requires Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
import hashlib, json
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/"assets/wallpapers/candidates/zyrardow_hiellego_architecture_v2.png"
OUT=ROOT/"assets/wallpapers/candidates/hiellego_base_split_v4"
SOURCE_HASH="0537c450c8ec5e8950b0b22b843bfb85dcb6f1a3a86595b37c3b1a80bb53da65"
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
    black=Image.new("RGBA",(w,h),(0,0,0,255))
    diff=ImageChops.difference(Image.alpha_composite(black,original),Image.alpha_composite(black,composite))
    assert diff.getbbox() is None, "Source must reconstruct exactly"
    meta={"scene":"zyrardow-hiellego","status":"REVIEW","source_sha256":SOURCE_HASH,"canvas":[w,h],
          "pixel_reconstruction_pass":True,"geometric_classification_pass":False,
          "notes":"Boundary is provisional, separate paved roadway from architectural fixtures before promotion to BASE.",
          "files":files}
    (OUT/"qa_split.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
