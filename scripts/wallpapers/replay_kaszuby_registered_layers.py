#!/usr/bin/env python3
"""Replay both source-pinned Kaszuby water ownership patches from existing repo inputs.
Candidate-only: writes a separate output directory, never runtime/production files.
"""
import argparse, hashlib, io, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
from optimize_png_idat import optimize
from audit_assets import check_file
def sha(b): return hashlib.sha256(b).hexdigest()
def load(path, expected):
    raw=path.read_bytes()
    assert sha(raw)==expected, path
    return raw
def arr(raw): return np.array(Image.open(io.BytesIO(raw)).convert("RGBA"))
def move(src,dst,spans,other):
    for y,l,r in spans:
        a=src[y,l:r+1]; b=dst[y,l:r+1]
        assert np.all(a[:,3]==255) and np.all(b[:,3]==0) and np.all(other[y,l:r+1,3]==0)
        b[:]=a; a[:]=0
def compose(layers, sky=None):
    v=Image.new("RGBA",(1672,941)) if sky is None else sky.copy()
    for a in layers: v=Image.alpha_composite(v, Image.fromarray(a,"RGBA"))
    return v
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    root=args.root.resolve(); out=args.output.resolve()
    assert not out.is_relative_to(root/"assets/wallpapers/scenes")
    assert not out.is_relative_to(root/"overlay")
    out.mkdir(parents=True,exist_ok=False)
    base=root/"assets/wallpapers/candidates"
    far=arr(load(base/"region-kaszuby-v1-bank-core-20261203/terrain_far.png","ae9d571e706220107f27e6241b3f7534d5177a959da148b0e954e9f92195aadb"))
    water=arr(load(base/"region-kaszuby-v1-bank-core-20261203/water.png","61766f09a72930c632faa61439e9ad03b556f4c5347f75e3b074a1919579e600"))
    near=arr(load(base/"region-kaszuby-v1/terrain_near.png","d459ebee3a3929a0c61f3513d22f6d4b5c6f2620889bfd693388379fbd3f041b"))
    patch=json.loads((root/"assets/wallpapers/fixtures/kaszuby-registered-layers-20261208/patch.json").read_text())
    first=json.loads(load(root/patch["prior_patch"],patch["prior_patch_sha256"]))
    move(far,water,first["add_far_to_water_spans"],near)
    move(water,far,first["remove_water_to_far_spans"],near)
    layers=[far,near,water]
    assert all(sha(a.tobytes())==patch["prior_decoded_rgba_sha256"][k] for a,k in zip(layers,["far","near","water"]))
    before=compose(layers)
    move(far,water,patch["add_far_to_water_spans"],near)
    assert before.tobytes()==compose(layers).tobytes()
    assert np.max(sum((a[:,:,3]>0).astype("int16") for a in layers))==1
    expected=json.loads((root/"docs/wallpapers/audit/2026-12-08/kaszuby-registered-layers.json").read_text())["new_layer_files"]
    for a,name in zip(layers,["terrain_far","terrain_near","water"]):
        assert sha(a.tobytes())==expected[name]["decoded_rgba_sha256"]
        buf=io.BytesIO(); Image.fromarray(a,"RGBA").save(buf,format="PNG",optimize=True)
        data,receipt=optimize(buf.getvalue()); target=out/(name+".png");target.write_bytes(data)
        record={"bytes":len(data),"sha256":sha(data),"width":1672,"height":941,"alpha_min":0,"alpha_max":255}
        check=check_file(out,target.name,record,(1672,941),False);assert not check["errors"],check
        (out/(name+"-receipt.json")).write_text(json.dumps({"optimizer":receipt,"audit_check_file":check},indent=2)+"\n")
    for name,digest in {"day":"a18f1948e4c86e4b3d1f5a43b364070632c9e81b33bc7452597ee0f60a172020","night":"f6d255a7a4ae6fce076c6efee168c10a106e9e307618c6c6bbf29a9335995b6c"}.items():
        sky=ImageOps.fit(Image.open(io.BytesIO(load(root/("assets/wallpapers/shared/sky_"+name+".png"),digest))).convert("RGBA"),(1672,941),Image.Resampling.LANCZOS)
        compose(layers,sky).save(out/(name+"-registered.png"),optimize=True)
    print("Candidate-only replay PASS; no production readiness claimed.")
if __name__=="__main__": main()
