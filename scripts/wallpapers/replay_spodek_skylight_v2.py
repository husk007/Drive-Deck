#!/usr/bin/env python3
"""Candidate-only source-bound replay of Spodek's corrected skylight. No production promotion."""
import argparse
import hashlib
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator

SOURCE = '3418d591efc82afd3f1247bc3c2cae88f7f0e8dae63499d286de54c9c0724829'
RESULT = 'bb6d22b86245a7d62deef50d8488477a19b0416aaf1aca0e6dcdfe7ce9c56c85'
POINTS = [(660,269),(680,268),(700,267),(720,266),(740,265),(760,264),(780,264),(800,264),(820,264),(840,264),(860,264),(880,264),(900,265),(920,265),(940,265),(960,266),(980,267),(1000,269),(1020,270),(1040,271),(1060,272),(1080,273)]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def repair(source):
    if sha(source.read_bytes()) != SOURCE:
        raise ValueError('Wrong source: exact historical field architecture required')
    src = np.array(Image.open(source).convert('RGBA'))
    H,W = src.shape[:2]
    if (W,H) != (1672,941):
        raise ValueError('Wrong native canvas')
    Y,X = np.indices((H,W),dtype=np.float32)
    pts = np.array(POINTS,float)
    curve = PchipInterpolator(pts[:,0],pts[:,1])
    baseline = curve(np.clip(X,660,1080))
    domain = (X>=665)&(X<=1079)&(Y<baseline)
    premul = src.astype(np.float32)/255
    premul[:,:,:3] *= premul[:,:,3:4]
    source_top = np.array([np.where(src[:300,x,3]>127)[0][0] for x in range(660,1081)],float)
    u = (X-874)/85
    sx = 874+u*204
    sb = curve(np.clip(sx,660,1080))
    st = np.interp(np.clip(sx,660,1080),np.arange(660,1081),source_top)
    hs = np.maximum(1,sb-st)
    ht = 42*np.maximum(0,1-u*u)**.65
    sy = sb+(Y-baseline)*hs/np.maximum(ht,1)
    warped = cv2.remap(premul,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    a = warped[:,:,3].copy()
    valid = domain&(abs(u)<=1)&(sy<sb)&(Y>=210)&(Y>=baseline-ht-1)
    a[~valid] = 0
    result = src.copy()
    result[domain] = 0
    write = valid&(a>0)
    result[write,:3] = np.clip(np.round(warped[write,:3]/np.maximum(warped[write,3:4],1e-8)*255),0,255).astype(np.uint8)
    result[write,3] = np.clip(np.round(a[write]*255),0,255).astype(np.uint8)
    result[(result[:,:,3]==0)&domain] = 0
    if not np.array_equal(result[~domain],src[~domain]) or sha(result.tobytes()) != RESULT:
        raise ValueError('Pixel replay mismatch; do not publish or promote')
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    args = p.parse_args()
    result = repair(args.source)
    with args.output.open('xb') as f:
        Image.fromarray(result).save(f,format='PNG',optimize=True)
    print('Decoded RGBA SHA256:',sha(result.tobytes()))
    print('PNG SHA256:',sha(args.output.read_bytes()))

if __name__ == '__main__':
    main()
