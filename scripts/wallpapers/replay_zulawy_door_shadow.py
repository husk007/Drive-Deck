#!/usr/bin/env python3
"""Replay source-locked Zulawy V1 donor crop. NOT production BASE."""
import argparse, hashlib
from pathlib import Path
from PIL import Image

SOURCE_SHA = "cb1b50c32489728dbdf8082e1d7289dccdbc675bb1d4db5ce2fb94010231fc6a"
BEFORE_CROP_SHA = "5d7a42b503087bc94beec828369f5346330b15b2b36a84b13b5674bcf4135902"
PATCH_SHA = "66ed359698b48fa167387e0e2bc0c273ef41b5af0e1d9334268dde9f0c3e3aa8"
PATCH_PIXELS_SHA = "5663f2df2bd4c39e706631daea3c16baf757afd416c74758f65fcde6d4f6eefd"
BOX = (1040, 630, 1420, 870)
DOOR = [(137,119),(167,116),(168,181),(137,183)]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def inside(x,y,poly):
    on = False
    for (a,b),(c,d) in zip(poly,poly[-1:]+poly[:-1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:
            on = not on
    return on

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("patch",type=Path)
    parser.add_argument("output",type=Path)
    a=parser.parse_args()
    if a.output.exists() or a.output.resolve() in (a.source.resolve(),a.patch.resolve()):
        raise SystemExit("output must be a new separate file")
    assert sha(a.source.read_bytes())==SOURCE_SHA, "wrong source"
    assert sha(a.patch.read_bytes())==PATCH_SHA, "wrong patch"
    with Image.open(a.source) as im:
        im.load()
        assert im.mode=="RGB" and im.size==(1672,941)
        source=im.copy()
    with Image.open(a.patch) as im:
        im.load()
        assert im.mode=="RGB" and im.size==(380,240)
        patch=im.copy()
    before=source.crop(BOX)
    assert sha(before.tobytes())==BEFORE_CROP_SHA
    assert sha(patch.tobytes())==PATCH_PIXELS_SHA
    a0=before.load(); a1=patch.load()
    changes=0
    for y in range(240):
        for x in range(380):
            if a0[x,y]!=a1[x,y]:
                assert inside(x+.5,y+.5,DOOR), ("outside door",x,y)
                changes+=1
    assert changes==1966, changes
    result=source.copy()
    result.paste(patch,BOX[:2])
    a.output.parent.mkdir(parents=True,exist_ok=True)
    result.save(a.output,format="PNG",optimize=True)
    with Image.open(a.output) as im:
        im.load()
        assert im.mode=="RGB" and im.size==source.size and im.tobytes()==result.tobytes()
    print("PARTIAL_DONOR_ONLY",changes,"pixels",sha(a.output.read_bytes()),a.output.stat().st_size)

if __name__=="__main__":
    main()
