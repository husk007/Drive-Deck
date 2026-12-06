#!/usr/bin/env python3
"""Replay selected diagnostic matte only; original input archive unchanged."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image
SOURCES = {"kalisz-ratusz":"07af6a629b7bdca73b9253cc3af51b6ea4394d1bf0633c1b2827bf5e659d43ed","gorzow-katedra":"9ce09192769fd54646358cc3d53771141cb893efc15fdb2abbae05dbaa9dd700"}
def matte(rgb):
    a=rgb.astype(np.float32)
    d=np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]
    strong=d>=240
    key=np.median(a[strong],axis=0)
    domain=((d>20)&(distance_transform_edt(~strong)<=5))|(d>=80)
    op=np.ones(d.shape,np.float32)
    op[domain]=np.clip((240-d[domain])/220,0,1)
    alpha=np.rint(op*255).astype(np.uint8)
    op=alpha.astype(np.float32)/255
    out=a.copy()
    mixed=(alpha>0)&(alpha<255)
    out[mixed]=(a[mixed]-(1-op[mixed,None])*key)/op[mixed,None]
    out[alpha==0]=0
    return np.dstack((np.clip(np.rint(out),0,255).astype(np.uint8),alpha)),key,domain
def run(archive,out):
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for item in json.loads(z.read("manifest.json"))["items"]:
            scene=item["scene_id"]
            if scene not in SOURCES: continue
            b=z.read(item["file"])
            assert hashlib.sha256(b).hexdigest()==item["sha256"]==SOURCES[scene] and len(b)==item["bytes"]
            im=Image.open(io.BytesIO(b)); im.load()
            assert im.size==(1672,941) and im.mode=="RGB"
            a=np.array(im); rgba,key,domain=matte(a); alpha=rgba[:,:,3]
            assert np.array_equal(rgba,matte(a)[0])
            assert np.array_equal(rgba[~domain,:3],a[~domain]) and np.all(alpha[~domain]==255)
            p=out/scene; p.mkdir(parents=True,exist_ok=True)
            for name,arr in [("matte.png",rgba),("alpha.png",alpha)]:
                dest=p/name; Image.fromarray(arr).save(dest,optimize=True)
                assert np.array_equal(np.array(Image.open(dest)),arr)
                print(scene,name,len(dest.read_bytes()),hashlib.sha256(dest.read_bytes()).hexdigest())
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("archive",type=Path); p.add_argument("--out",type=Path,required=True)
    args=p.parse_args(); run(args.archive,args.out)
