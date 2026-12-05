#!/usr/bin/env python3
"""Replay source-pinned diagnostic day/night seasonal composites, NOT production PREVIEW.
The original native sources and all patch placements are immutable.
Night tint is diagnostic, not an implementation of the app renderer.
"""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image

W, H = 1672, 941
WP = "assets/wallpapers/"
SPECS = {
    "far": ("candidates/region-mazury-v2/terrain_far.png", "46a2eb1c914d45d0663b0083527673b823f15ff2154ee0856f59a754b33a8adb", (W,H), "RGBA"),
    "water": ("candidates/region-mazury-v2-water-reed-pilot-20261203/water.png", "faa16f0041cd3aadae7f87dc913b6e3de2dfb68589e95e2cb23d2fe7191f138e", (W,H), "RGBA"),
    "right": ("fixtures/mazury-right-bank-broad-donor-20261205/right-bank-patch.png", "3bcd7743e664cdce02f220e75cd492b877a946bf320c68c6f254df2183a94818", (592,360), "RGBA"),
    "left": ("fixtures/mazury-left-bank-broad-donor-20261205/left-bank-patch.png", "3fac09e33b9c9fe116e7d9ec2e87fc7d0a67ee4cbf486d8a71aed5b6277cf910", (480,330), "RGBA"),
    "near": ("candidates/region-mazury-v2/terrain_near.png", "c1e178b8e4476b217c745ba6e0f82042b618fa46f47c55bc9b760c65bdfd6fa1", (W,H), "RGBA"),
    "sand": ("fixtures/mazury-near-sand-donor-20261205/near-terrain-patch.png", "7f74ba30d8667e72be96b5fca2dc7bd20ad46134c7ea9cc3d33fc09a037d2a5e", (W,126), "RGBA"),
    "root": ("fixtures/mazury-root-contact-20261205/root-contact-patch.png", "9faca32f8553ff49054d158cf529310d14d77f5dc8de7d56ef9bc88aa96d4462", (W,126), "RGBA"),
    "reeds": ("candidates/region-mazury-v2/reeds_front.png", "ddb937bf8e76df9527a68f86cd209e17d55cb32b9a0d8f1410190ec241c1fe7a", (W,H), "RGBA"),
    "day": ("shared/sky_day.png", "a18f1948e4c86e4b3d1f5a43b364070632c9e81b33bc7452597ee0f60a172020", (2048,1152), "P"),
    "night": ("shared/sky_night.png", "f6d255a7a4ae6fce076c6efee168c10a106e9e307618c6c6bbf29a9335995b6c", (2048,1152), "P"),
}
EXPECTED = {
    "day-off": "e789cda5f37b2051666f5d8ca5a62ae21711789f876d758afd073efcfc4f1974",
    "day-on": "ad981ebf51fb73360145d3007ff7713e2eaf6a4310113c3d27830cf960d5964f",
    "night-off": "baf8f406611adab1222d3b8495ce035804eca47a641d31d774529423ba53e458",
    "night-on": "e55665b06814259a4813f135957b69b6d2d4f38e4045ea4113943a3b71d82266",
}
def sha(b):
    return hashlib.sha256(b).hexdigest()

def load(root, spec):
    rel, expected, size, mode = spec
    p = root / WP / rel
    if sha(p.read_bytes()) != expected:
        raise ValueError(f"source hash: {p}")
    with Image.open(p) as im:
        im.load()
        if im.size != size or im.mode != mode:
            raise ValueError(f"source canvas/mode: {p}")
        return np.array(im.convert("RGBA"), dtype=np.uint8)

def patch(dst, src, x, y, expected):
    h,w = src.shape[:2]
    region=dst[y:y+h,x:x+w]
    if not np.array_equal(region[:,:,3], src[:,:,3]):
        raise ValueError("alpha changed")
    region[:] = src
    if sha(dst.tobytes()) != expected:
        raise ValueError("decoded patch mismatch")

def compose(imgs, phase, on):
    sky=imgs[phase]
    y=((np.arange(H,dtype=np.int64)*2+1)*sky.shape[0])//(2*H)
    x=((np.arange(W,dtype=np.int64)*2+1)*sky.shape[1])//(2*W)
    out=sky[y[:,None],x[None,:],:3].copy()
    tint=np.array([30,39,52] if phase=="night" else [100,100,100], dtype=np.uint32)
    def over(src, x=0, y=0):
        h,w=src.shape[:2]
        dst=out[y:y+h,x:x+w]
        a=src[:,:,3:4].astype(np.uint32)
        rgb=(src[:,:,:3].astype(np.uint32)*tint+50)//100
        dst[:]=(rgb*a+dst.astype(np.uint32)*(255-a)+127)//255
    for name in ("far","water","near"):
        over(imgs[name])
    if on:
        over(imgs["root"],0,815)
        over(imgs["reeds"])
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path("."))
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():
        raise ValueError("output must be a new directory")
    imgs={k:load(a.root,v) for k,v in SPECS.items()}
    patch(imgs["water"],imgs["right"],1080,470,"5f9038e8e0b5067329ced5ff6c2ff01cb755be4c7d55c6e9c5f32edaecbd9261")
    patch(imgs["water"],imgs["left"],0,500,"a94f95d4f11764edc1e9e4eda13d1ea1e2b0f612c5e02897f5c6d1b13eae8a0b")
    patch(imgs["near"],imgs["sand"],0,815,"3b1a4d57f80d1d061a48ae85b10c367012269c51dd56d1a6f7c265940f5bb2f7")
    if sha(imgs["root"].tobytes()) != "6ce046b51c6dffe73c110fdbe28de4cf1d5f2fdb5bb5a528d83b51f9c4f8d9e6":
        raise ValueError("root mismatch")
    results={}
    for phase in ("day","night"):
        for on in (False,True):
            name=phase+("-on" if on else "-off")
            out=compose(imgs,phase,on)
            if sha(out.tobytes()) != EXPECTED[name]:
                raise ValueError(f"decoded composite mismatch: {name}")
            results[name]=out
    a.output.mkdir(parents=True)
    for name,out in results.items():
        p=a.output/(name+".png")
        Image.fromarray(out).save(p,optimize=True)
        with Image.open(p) as im:
            im.load()
            if im.size!=(W,H) or im.mode!="RGB" or sha(im.tobytes())!=EXPECTED[name]:
                raise ValueError("encoded output mismatch")
        print(name,sha(p.read_bytes()),p.stat().st_size)
    print("Diagnostic only; not approved BASE/PREVIEW/runtime.")
if __name__=="__main__":
    main()
