#!/usr/bin/env python3
"""Source-specific edit authorization mask, not a production wallpaper.
0 = preserve, 255 = reconstruct, 1..254 = permitted feathering.
No generative repair performed here. A candidate edit must retain registration.
"""
import argparse, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE=(1672,941)
SOURCE_SHA='0537c450c8ec5e8950b0b22b843bfb85dcb6f1a3a86595b37c3b1a80bb53da65'
POLYGONS={
 'solid_parapet': [(0,706),(394,670),(396,704),(278,746),(237,768),(150,804),(75,835),(0,858)],
 'front_planter': [(0,854),(42,836),(297,838),(301,844),(297,940),(0,940)],
 'middle_planter': [(237,753),(278,740),(425,740),(430,747),(426,829),(419,834),(237,834)],
 'receding_planters': [(314,724),(345,712),(357,706),(378,695),(396,687),(418,679),(437,669),(455,661),(472,659),(475,668),(465,691),(457,713),(447,736),(444,762),(425,763),(421,740),(313,741)],
}

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def make_mask():
    core=Image.new('L',SIZE);d=ImageDraw.Draw(core)
    for polygon in POLYGONS.values(): d.polygon(polygon,fill=255)
    # Compact, nonzero blend band, no unrelated geometry changes.
    broad=core.filter(ImageFilter.MaxFilter(17))
    feather=broad.filter(ImageFilter.GaussianBlur(2))
    v=np.asarray(feather).copy();v[np.asarray(broad)==0]=0;v[np.asarray(core)==255]=255
    return Image.fromarray(v),core

def patch(source,candidate,output):
    if sha(source)!=SOURCE_SHA: raise ValueError('Wrong source bytes; use pinned old v2, not alternate or library original')
    src=Image.open(source).convert('RGBA');edit=Image.open(candidate).convert('RGBA')
    if src.size!=SIZE or edit.size!=SIZE: raise ValueError('Unregistered canvas')
    mask,_=make_mask(); result=Image.composite(edit,src,mask)
    a=np.asarray(src);b=np.asarray(result);m=np.asarray(mask)
    if np.any(a[m==0]!=b[m==0]): raise AssertionError('Protected pixels changed')
    if np.any(b[m==255,3]!=255): raise ValueError('Repair core must be opaque architecture/ground')
    result.save(output,optimize=True)
    with Image.open(output) as reopened:
        if not np.array_equal(np.asarray(reopened.convert('RGBA')),b): raise AssertionError('Readback mismatch')
    return int(np.count_nonzero(np.any(a!=b,axis=2)))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mask');p.add_argument('--source');p.add_argument('--candidate');p.add_argument('--output');a=p.parse_args()
    if a.mask: make_mask()[0].save(a.mask,optimize=True)
    if a.source or a.candidate or a.output:
        if not all((a.source,a.candidate,a.output)): p.error('source, candidate, output required together')
        print('Changed pixels:',patch(a.source,a.candidate,a.output))
