#!/usr/bin/env python3
"""Replay trial 2 from exact verified existing artwork; candidate only."""
import argparse, hashlib
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

p=argparse.ArgumentParser()
p.add_argument("base",type=Path)
p.add_argument("mask",type=Path)
p.add_argument("donor",type=Path)
p.add_argument("output",type=Path)
args=p.parse_args()
for path,digest in [(args.base,"4005ce96bb3076c4a4f64189e658ed945148d060b1ac41d1e12ed8fe5a257033"),(args.mask,"9ceadf4af4674b26df6f5bcd410b805147f2607eb0370a32040f2e62523a52d7"),(args.donor,"f4b48368635ce42c99b80fd30751824e7812ebd5ba981782d944cbe56db596f6")]:
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f"Incorrect source bytes: {path}")
base=np.array(Image.open(args.base).convert("RGBA"))
mask=np.array(Image.open(args.mask).convert("L"))
donor=np.array(Image.open(args.donor).convert("RGB"))
assert base.shape==(941,1672,4) and mask.shape==(941,1672) and donor.shape==(941,1672,3)
src=np.float32([[0,650],[590,650],[590,720],[0,880]])
dst=np.float32([[0,704],[400,670],[400,702],[0,855]])
H=cv2.getPerspectiveTransform(src,dst)
y,x=np.indices((941,1672),dtype=np.float32)
inv=np.linalg.inv(H)
den=inv[2,0]*x+inv[2,1]*y+inv[2,2]
sx=(inv[0,0]*x+inv[0,1]*y+inv[0,2])/den
sy=(inv[1,0]*x+inv[1,1]*y+inv[1,2])/den
foot=np.clip(880-.27*sx,675,880)
dfoot=(H[1,0]*sx+H[1,1]*foot+H[1,2])/(H[2,0]*sx+1)
sy=np.where(y>dfoot,foot+(940-foot)*(y-dfoot)/np.maximum(1,940-dfoot),sy)
warped=cv2.remap(donor,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
a=mask.astype(np.float32)/255
out=base.copy()
out[:,:,:3]=np.rint(base[:,:,:3]*(1-a[:,:,None])+warped*a[:,:,None]).astype(np.uint8)
assert np.array_equal(out[mask==0],base[mask==0])
assert np.array_equal(out[:,:,3],base[:,:,3])
Image.fromarray(out).save(args.output)
print(hashlib.sha256(args.output.read_bytes()).hexdigest())
