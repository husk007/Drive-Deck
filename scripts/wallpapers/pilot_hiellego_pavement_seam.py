#!/usr/bin/env python3
"""Bounded photometric seam correction, no synthesized geometry or image pixels.
Usage: python pilot_pavement_seam.py candidate.png repair-mask.png output_dir
"""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
import numpy as np
import cv2

SRC_SHA='f19b6e44d028e39213cd769f3f7cae100ca884cbe3ad5e71083408bf46ac4313'
MASK_SHA='9ceadf4af4674b26df6f5bcd410b805147f2607eb0370a32040f2e62523a52d7'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(src,mask,out):
    src,mask,out=Path(src),Path(mask),Path(out);out.mkdir(parents=True,exist_ok=True)
    assert sha(src)==SRC_SHA and sha(mask)==MASK_SHA
    a=np.array(Image.open(src).convert('RGBA')); m=np.array(Image.open(mask).convert('L'))
    assert a.shape==(941,1672,4) and m.shape==a.shape[:2]
    f=a[:,:,:3].astype(np.float32); eligible=(m>0)&(a[:,:,3]==255)
    # The dark retained original pavement island ends at x228; only correct donor pixels on its right.
    ys=np.arange(793,835); xs=np.arange(229,274)
    delta=np.median(f[ys,218:225,:],axis=1)-np.median(f[ys,231:239,:],axis=1)
    delta=cv2.GaussianBlur(delta[:,None,:],(1,11),2.5)[:,0,:]
    # Limit correction to low-frequency tone; don't clone or paint any joints.
    delta=np.clip(delta,-37,37)
    wy=np.clip(np.minimum((ys-793)/7,(834-ys)/6),0,1);wy=wy*wy*(3-2*wy)
    wx=np.clip(1-(xs-229)/44,0,1);wx=wx*wx*(3-2*wx)
    correction=delta[:,None,:]*wy[:,None,None]*wx[None,:,None]
    b=a.copy();reg=np.ix_(ys,xs);allow=eligible[reg]
    fixed=np.clip(np.rint(f[reg]+correction),0,255).astype(np.uint8)
    b[reg]=np.where(allow[:,:,None],np.concatenate([fixed,a[reg][:,:,3:]],axis=2),a[reg])
    v1=b.copy()
    # Second independent branch from v1: soften the lower horizontal boundary only on donor side.
    xs2=np.arange(128,229);ys2=np.arange(829,862)
    delta2=np.median(f[823:829,xs2,:],axis=0)-np.median(f[831:838,xs2,:],axis=0)
    delta2=cv2.GaussianBlur(delta2[None,:,:],(19,1),4)[0]
    delta2=np.clip(delta2,-40,40)
    wx2=np.clip(np.minimum((xs2-128)/16,(229-xs2)/8),0,1);wx2=wx2*wx2*(3-2*wx2)
    wy2=np.clip(1-(ys2-829)/32,0,1);wy2=wy2*wy2*(3-2*wy2)
    reg2=np.ix_(ys2,xs2);allow2=eligible[reg2]
    fixed2=np.clip(np.rint(b[reg2][:,:,:3].astype(np.float32)+delta2[None,:,:]*wx2[None,:,None]*wy2[:,None,None]),0,255).astype(np.uint8)
    b[reg2]=np.where(allow2[:,:,None],np.concatenate([fixed2,a[reg2][:,:,3:]],axis=2),b[reg2])
    v2=b.copy()
    Image.fromarray(v2).save(out/'trial2.png',compress_level=9)
    assert np.array_equal(np.array(Image.open(out/'trial2.png')),v2)
    assert not np.any(np.any(a!=v2,axis=2)&~eligible) and np.array_equal(a[:,:,3],v2[:,:,3])
    # Keep trial 1: the additional bottom-boundary pass makes the dark area larger.
    b=v1
    changed=np.any(a!=b,axis=2)
    assert not np.any(changed & ~eligible) and np.array_equal(a[:,:,3],b[:,:,3])
    p=out/'candidate.png'; Image.fromarray(b).save(p,compress_level=9)
    p2=out/'replay.png'; Image.fromarray(b).save(p2,compress_level=9);assert p.read_bytes()==p2.read_bytes();p2.unlink()
    assert np.array_equal(np.array(Image.open(p)),b)
    def seam(arr):
        x=arr[800:828,:,:3].astype(float)
        return float(np.mean(np.abs(x[:,228]-x[:,229])))
    for tag,bg in [('day',(164,187,207,255)),('night',(16,23,39,255))]:
        imgs=[]
        for ar in [a,b]:
            c=Image.new('RGBA',(1672,941),bg);c.alpha_composite(Image.fromarray(ar));imgs.append(c.convert('RGB'))
        crop=(110,745,335,895); w,h=225,150
        panel=Image.new('RGB',(w*4,h*2));panel.paste(imgs[0].crop(crop).resize((w*2,h*2),Image.Resampling.NEAREST),(0,0));panel.paste(imgs[1].crop(crop).resize((w*2,h*2),Image.Resampling.NEAREST),(w*2,0));panel.save(out/f'{tag}-before-after.png')
        if tag=='day':imgs[1].resize((1000,563)).save(out/'day-full.jpg',quality=95)
    report={'source_sha256':sha(src),'mask_sha256':sha(mask),'width':1672,'height':941,'changed_pixels':int(changed.sum()),'outside_mask_changes':int(np.count_nonzero(changed & (m==0))),'alpha_changes':int(np.count_nonzero(a[:,:,3]!=b[:,:,3])),'seam_mean_absolute_RGB_step_before':seam(a),'seam_mean_absolute_RGB_step_after':seam(b),'candidate_sha256':sha(p),'candidate_bytes':p.stat().st_size,'repeatability':'2/2 byte-identical','full_decode':True,'regions':[[229,793,274,835],[128,829,229,862]],'trial2_sha256':sha(out/'trial2.png'),'trial2_changed_pixels':int(np.count_nonzero(np.any(a!=v2,axis=2))),'horizontal_step_before':float(np.mean(np.abs(a[829,145:219,:3].astype(float)-a[830,145:219,:3].astype(float)))),'horizontal_step_trial2':float(np.mean(np.abs(v2[829,145:219,:3].astype(float)-v2[830,145:219,:3].astype(float))))}
    (out/'measurements.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':run(*sys.argv[1:])
