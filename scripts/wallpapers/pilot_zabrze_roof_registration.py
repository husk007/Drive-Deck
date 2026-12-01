#!/usr/bin/env python3
"""Local geometric pilot only. Re-register existing RGB roof pixels without drawing new art."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
SRC='c31d3e3ad7c89638da912d5a6151fb6d3b1bd57b1cde76817e77a2fac5f1cb5c'
ROI=(340,112,920,320)
CENTER=628.0
YS=[112,130,145,160,175,190,205,220,235,245,260,280,300,319]
SCALES=[1,.98,.94,.91,.86,.81,.79,.80,.82,.84,.88,.93,.98,1]
ROWS=[145,175,190,205,220,235,245,260,280,300,319]
def digest(b):return hashlib.sha256(b).hexdigest()
def profile(a):
 p=a.astype(np.int16);q=np.minimum(p[:,:,0],p[:,:,2])-p[:,:,1];k=(q>100)&(p[:,:,0]>160)&(p[:,:,2]>160)
 return {str(y):int(np.count_nonzero(~k[y,340:920])) for y in ROWS}
def warp(a,strength):
 x0,y0,x1,y1=ROI; out=a.copy(); xx=np.arange(x0,x1,dtype=float)
 for y in range(y0,y1):
  scale=1-strength*(1-np.interp(y,YS,SCALES)); x=CENTER+(xx-CENTER)/scale
  # Reuse the source row's plain key background where inverse projection exits the ROI.
  lo=np.clip(np.floor(x).astype(int),x0,x1-1);hi=np.clip(lo+1,x0,x1-1);f=(x-np.floor(x))[:,None]
  v=np.rint(a[y,lo]*(1-f)+a[y,hi]*f).astype(np.uint8)
  v[(x<x0)|(x>x1-1)]=a[y,x0]
  # Keep the original key background byte-for-byte where both samples are pure key.
  orig=a[y,x0:x1]; ex=lambda z:np.minimum(z[:,0].astype(int),z[:,2].astype(int))-z[:,1].astype(int)
  keep=(ex(orig)>205)&(ex(v)>205); v[keep]=orig[keep]
  out[y,x0:x1]=v
 return out
def composite(a,color):
 # Same soft matte family as the prior Zabrze pilot; no unchanged-master acceptance claim.
 p=a.astype(np.float32);h,w=p.shape[:2];key=np.median(p[:10,0:300],axis=(0,1));d=np.linalg.norm(p-key,axis=2)
 ex=np.minimum(p[:,:,0],p[:,:,2])-p[:,:,1];core=(d<22)&(ex>180)
 protect=np.zeros((h,w),bool);protect[867:]=True;protect[350:812,960:1085]=True
 core&=~protect;cont=(ex>18)&(d<340)&~protect;solid=((ex<=12)&(d>90))|protect
 _,idx=distance_transform_edt(~solid,return_indices=True);f=p[idx[0],idx[1]]
 fe=np.minimum(f[:,:,0],f[:,:,2])-f[:,:,1];ke=min(key[0],key[2])-key[1]
 alpha=np.ones((h,w),np.float32);alpha[cont]=np.clip((ke-ex[cont])/np.maximum(ke-fe[cont],1),0,1);alpha[core]=0
 aa=np.rint(alpha*255).astype(np.uint8);rgb=p.copy();edge=cont&(aa>0)&(aa<255)
 rec=np.clip((p[edge]-(1-alpha[edge,None])*key)/np.maximum(alpha[edge,None],1/255),0,255);bad=(np.minimum(rec[:,0],rec[:,2])-rec[:,1])>18;rec[bad]=f[edge][bad];rgb[edge]=rec;rgb[aa==0]=0
 rgba=np.dstack((np.rint(rgb).astype(np.uint8),aa));return Image.alpha_composite(Image.new('RGBA',(w,h),color+(255,)),Image.fromarray(rgba)).convert('RGB')
def main(src,out):
 src,out=Path(src),Path(out);out.mkdir(parents=True,exist_ok=True);b=src.read_bytes();assert digest(b)==SRC
 im=Image.open(src);assert im.mode=='RGB' and im.size==(1672,941);a=np.array(im);x0,y0,x1,y1=ROI
 allowed=np.zeros(a.shape[:2],bool);allowed[y0:y1,x0:x1]=True
 variants=[a,warp(a,.65),warp(a,1.)];names=['Original','A - mild','B - stronger'];day=[composite(v,(160,196,226)) for v in variants]
 crop=(340,0,920,370);cw,ch=crop[2]-crop[0],crop[3]-crop[1];sheet=Image.new('RGB',(cw*3,ch+26),'white');d=ImageDraw.Draw(sheet)
 for i,(n,co) in enumerate(zip(names,day)):d.text((i*cw+10,7),n,fill='black');sheet.paste(co.crop(crop),(i*cw,26))
 sheet.save(out/'comparison.png',optimize=True)
 metrics={'source_sha256':SRC,'dimensions':[1672,941],'roi_xyxy':ROI,'center_x':CENTER,'anchors_y':YS,'strong_scales':SCALES,'widths_original':profile(a),'variants':{},'production_ready':False}
 for n,v,co in zip(['A','B'],variants[1:],day[1:]):
  changed=np.any(a!=v,axis=2);assert not changed[~allowed].any();assert np.array_equal(a[319:],v[319:]);assert np.array_equal(a[:112],v[:112]);
  Image.fromarray(v).save(out/f'candidate-{n}.png',compress_level=9);co.save(out/f'day-{n}.png',optimize=True);composite(v,(16,28,49)).save(out/f'night-{n}.png',optimize=True)
  metrics['variants'][n]={'widths':profile(v),'changed_pixels':int(changed.sum()),'unchanged_pixels':int((~changed).sum()),'outside_roi_changed':0,'top_cupola_and_lower_structure_unchanged':True}
 for p in sorted(out.glob('*.png')):
  with Image.open(p) as q:q.verify()
 metrics['files']={p.name:{'bytes':p.stat().st_size,'sha256':digest(p.read_bytes())} for p in sorted(out.glob('*.png'))}
 (out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');print(json.dumps(metrics))
if __name__=='__main__':main(*sys.argv[1:])
