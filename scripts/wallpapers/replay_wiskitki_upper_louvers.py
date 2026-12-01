#!/usr/bin/env python3
import hashlib,sys
from pathlib import Path
import numpy as np
from PIL import Image
S='aed5f6ea330c5b3d53185e171838188468d27bbf3f60e135eefdb3b77a4a3951'
D='43ec59822523fb24d05d31306d7a97c98db9a16ba515e18609e276bb872be2ae'
P=[((631,274,643,315),(899,219,915,285)),((1065,274,1079,315),(1329,236,1347,302))]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(src,donor,out):
 assert sha(src)==S and sha(donor)==D
 a=Image.open(src);d=Image.open(donor);assert a.mode==d.mode=='RGB' and a.size==d.size==(1672,941)
 orig=np.array(a);res=orig.copy();allowed=np.zeros(orig.shape[:2],bool)
 for db,tb in P:
  x0,y0,x1,y1=tb;w=x1-x0;h=y1-y0
  s=orig[y0:y1,x0:x1].astype(float)
  donor_rgb=np.array(d.crop(db).resize((w,h),Image.Resampling.LANCZOS)).astype(float)
  lum=s.mean(axis=2);alpha=np.clip((100-lum)/60,0,1)
  yy,xx=np.indices((h,w));dist=np.minimum.reduce([xx,yy,w-1-xx,h-1-yy]);alpha*=np.clip(dist/2,0,1)
  tint=donor_rgb*np.clip((lum+28)/(donor_rgb.mean(axis=2)+28),.65,1.10)[:,:,None]
  p=np.rint(s*(1-alpha[:,:,None])+tint*alpha[:,:,None]).clip(0,255).astype('uint8')
  res[y0:y1,x0:x1]=p;allowed[y0:y1,x0:x1]=True
 changed=np.any(orig!=res,axis=2);assert changed.sum()==1183 and not changed[~allowed].any()
 Image.fromarray(res).save(out,compress_level=9)
 assert np.array_equal(np.array(Image.open(out)),res)
 print(sha(out))
if __name__=='__main__':main(*sys.argv[1:])
