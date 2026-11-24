#!/usr/bin/env python3
"""Candidate-only vertical seam repair. Requires numpy/Pillow; preserves canvas.
Use a verified native source and a separate output path; do not promote automatically.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image


def blend(a, b, distance):
    t=np.clip((15-np.asarray(distance,dtype=float))/12,0,1)
    m=(t*t*(3-2*t))[:,None,None]
    x=a.astype(float); y=b.astype(float)
    alpha=x[...,3:4]*(1-m)+y[...,3:4]*m
    prem=x[...,:3]*x[...,3:4]*(1-m)+y[...,:3]*y[...,3:4]*m
    rgb=np.divide(prem,alpha,out=x[...,:3].copy(),where=alpha>0)
    out=np.floor(np.concatenate((rgb,alpha),axis=2)+0.5).clip(0,255).astype(np.uint8)
    # Keep donor RGB even at alpha=0 in the fully replaced center; keep source outside band.
    out[m[:,0,0]==1]=b[m[:,0,0]==1]
    out[m[:,0,0]==0]=a[m[:,0,0]==0]
    return out


def repair(a, shift=None):
    h,w,_=a.shape
    if h<64 or h%2: raise ValueError('Even native height >=64 required')
    distance=np.minimum(np.arange(h),h-1-np.arange(h))
    shift=h//2 if shift is None else shift
    if not 32<=shift<=h-32: raise ValueError("Donor must be at least 32 rows from either edge")
    return blend(a,np.roll(a,-shift,axis=0),distance)


def metrics(a):
    x=a[...,3].astype(np.int16)
    d=np.abs(x-np.roll(x,1,axis=0)).mean(axis=1)
    return {'vertical_seam_mae':float(d[0]),'interior_max_mae':float(d[1:].max()),'interior_p95_mae':float(np.sort(d[1:])[int((len(d)-1)*.95)]),'mean_alpha':float(x.mean()),'nonzero':int(np.count_nonzero(x))}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--source-sha256',required=True)
    ap.add_argument("--shift",type=int,default=None)
    args=ap.parse_args()
    if args.output.exists() or args.source.resolve()==args.output.resolve(): raise SystemExit('Output must be new and separate')
    raw=args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=args.source_sha256: raise SystemExit('Source SHA-256 mismatch')
    with Image.open(args.source) as im: a=np.array(im.convert('RGBA'))
    b=repair(a,args.shift); Image.fromarray(b).save(args.output,optimize=True)
    with Image.open(args.output) as im: assert np.array_equal(np.array(im.convert('RGBA')),b)
    assert np.array_equal(a[15:-15],b[15:-15])
    print(json.dumps({'source_sha256':args.source_sha256,'output_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest(),'native_canvas':[a.shape[1],a.shape[0]],'before':metrics(a),'after':metrics(b),'donor_shift':args.shift if args.shift is not None else a.shape[0]//2,'candidate':True,'production_ready':False},indent=2))

if __name__=='__main__':main()
