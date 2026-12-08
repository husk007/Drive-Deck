#!/usr/bin/env python3
"""Replay source-specific PKiN park-axis architecture donor (not a complete scene).
Run: python replay_pkin_park_register.py selected.png output_dir
"""
import sys, hashlib
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
SOURCE_SHA = '66ef0ff549f6d28016a2a28aca59f2817aa30c2a26cc1c753c9bcb78ed932b99'
POLYGON = [(278,0),(1658,0),(1658,918),(1654,918),(1654,928),(1200,928),(1200,934),(800,934),(800,928),(285,928),(285,918),(278,918)]
def main(src,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    assert hashlib.sha256(Path(src).read_bytes()).hexdigest()==SOURCE_SHA
    im=Image.open(src).convert('RGBA');assert im.size==(1672,989)
    a=np.asarray(im).copy();original=a.copy()
    mask=Image.new('L',im.size,0);ImageDraw.Draw(mask).polygon(POLYGON,fill=255)
    domain=np.asarray(mask)>0
    a[~domain]=0
    assert np.array_equal(a[domain],original[domain])
    masked=Image.fromarray(a,'RGBA')
    masked.save(out/'architecture_native.png',format='PNG',optimize=True)
    sw,sh=round(im.width*.54),round(im.height*.54)
    sx,sy=sw/im.width,sh/im.height
    tx,ty=round(836-1016.5*sx),round(138-32*sy)
    assert (tx,ty)==(287,121)
    target=Image.new('RGBA',(1672,941));target.paste(masked.resize((sw,sh),Image.Resampling.LANCZOS),(tx,ty))
    aa=np.asarray(target)[:,:,3]
    assert not aa[0].any() and not aa[-1].any() and not aa[:,0].any() and not aa[:,-1].any()
    target.save(out/'architecture_registered.png',format='PNG',optimize=True)
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
