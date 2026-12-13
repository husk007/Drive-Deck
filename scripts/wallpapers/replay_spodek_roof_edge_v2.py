#!/usr/bin/env python3
"""Reproduce the selected source-specific roof-edge RGB correction.
Input: prior optimized skylight V2 architecture-selected.png; output: unoptimized PNG.
No alpha or geometry change. Run optimize_png_idat.py separately if desired.
"""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image

SOURCE = 'cf6b9c06e712a2d741e7fc2e521eeca00ccb9f0534c69669e7a4e94898abe891'
DECODED = 'f83c92727d5da4fbbf5a7a8f7f80e86483c3fd3f59589aa571af34ab0da7ee1b'
W = np.array([0.2126,0.7152,0.0722])
def repair(source):
    assert source.shape == (941,1672,4)
    target=source.copy()
    alpha=source[:,:,3]; rgb=source[:,:,:3].astype(float)
    top=np.argmax(alpha>0,axis=0); luma=rgb@W
    chrom=rgb-luma[:,:,None]
    for x in range(12,1577):
        yy=int(top[x])
        if yy>=470:continue
        donors=[]
        for xx in range(x-2,x+3):
            if abs(int(top[xx])-yy)>4:continue
            for offset in range(6,11):
                y=int(top[xx])+offset
                if alpha[y,xx]==255 and np.ptp(rgb[y,xx])<=28:donors.append(chrom[y,xx])
        if len(donors)<5:continue
        donor=np.median(donors,axis=0)
        for dep in range(4):
            y=yy+dep
            if alpha[y,x]==0:continue
            if np.max(np.abs(chrom[y,x]-donor))<12:continue
            target[y,x,:3]=np.clip(np.rint(luma[y,x]+chrom[y,x]*(1-0.85)+donor*0.85),0,255).astype(np.uint8)
    assert np.array_equal(alpha,target[:,:,3])
    assert np.count_nonzero(np.any(source!=target,axis=2))==3558
    assert hashlib.sha256(target.tobytes()).hexdigest()==DECODED
    return target

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    assert hashlib.sha256(a.source.read_bytes()).hexdigest()==SOURCE
    with Image.open(a.source) as im:target=repair(np.array(im.convert('RGBA')))
    with a.output.open('xb') as f:Image.fromarray(target).save(f,format='PNG',compress_level=6)
    with Image.open(a.output) as im:assert hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()==DECODED
if __name__=='__main__':main()
