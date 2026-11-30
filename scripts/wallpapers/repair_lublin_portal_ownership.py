#!/usr/bin/env python3
"""Candidate-only semantic ownership pilot on the exact recovered Lublin master.

Does not freeze camera, assign production depth, repair clipped finial, or export BASE.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SOURCE_SHA = '7fc2289c2241bb1bf1ecbb6723a1d03ed12dde1dcb0208a2dc83ca5eb4f1d7bb'
SIZE = (1672, 941)
# Native coordinates traced from 4x inspection of the original gateway.
# Intentionally conservative near the ambiguous contact line and brick intrados.
REAR = [(421,755),(425,758),(430,763),(435,769),(439,775),(442,782),(445,790),(447,800),(447,815),(446,835),(445,848),(436,848),(426,846),(421,844),(421,834),(423,831),(423,820),(421,818)]
FLOOR = [(400,850),(412,849),(419,848),(429,850),(439,851),(445,852),(445,858),(459,861),(473,863),(490,865),(509,867),(518,868),(518,870),(400,870)]

def sha(raw): return hashlib.sha256(raw).hexdigest()

def main():
    p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('output',type=Path); a=p.parse_args()
    raw=a.source.read_bytes(); assert sha(raw)==SOURCE_SHA, 'different master; retrace polygons'
    with Image.open(a.source) as im: im.verify()
    src=np.array(Image.open(a.source).convert('RGBA')); assert src.shape==(941,1672,4)
    a.output.mkdir(parents=True,exist_ok=True)
    def mask(poly):
        im=Image.new('L',SIZE); ImageDraw.Draw(im).polygon(poly,fill=255); return np.asarray(im)>0
    rear=mask(REAR); floor=mask(FLOOR)
    assert not (rear&floor).any() and np.all(src[:,:,3][rear|floor]>=225)
    combined=rear|floor
    fixed=~combined
    # These are solid scene objects, never holes to the sky. Repair opacity only here.
    baseline=src.copy(); baseline[:,:,3][combined]=255
    layers=[]
    for name,m in [('portal-rear',rear),('portal-floor',floor),('fixed-complement',fixed)]:
        layer=np.zeros_like(baseline); layer[m]=baseline[m]; layers.append(layer)
        Image.fromarray(layer).save(a.output/(name+'-candidate.png'),optimize=True)
        if name!='fixed-complement': Image.fromarray((m*255).astype('uint8')).save(a.output/(name+'-mask.png'),optimize=True)
    merged=np.zeros_like(baseline)
    for m,layer in zip((rear,floor,fixed),layers): merged[m]=layer[m]
    assert np.array_equal(merged,baseline)
    # Genuine alpha composition of disjoint visible objects over a uniform inspection backdrop.
    def compose(arrays):
        b=Image.new('RGBA',SIZE,(175,195,220,255))
        for arr in arrays: b.alpha_composite(Image.fromarray(arr))
        return np.array(b)
    original_composite=compose([baseline]); split_composite=compose([layers[2],layers[0],layers[1]])
    assert np.array_equal(original_composite,split_composite)
    # Local lighting proof: only rear facade is warmed and brightened; floor and arch walls are unchanged.
    lit=layers[0].copy(); lit[:,:,:3][rear]=np.clip(lit[:,:,:3][rear].astype('float32')*np.array([1.28,1.12,0.87])+np.array([12,6,0]),0,255).astype('uint8')
    after=compose([layers[2],lit,layers[1]])
    changed=np.any(after!=split_composite,axis=2)
    assert not (changed&~rear).any() and changed.any()
    # Inspection panel: original / independent rear lighting / semantic ownership.
    mask_vis=split_composite.copy(); mask_vis[:,:,:3][rear]=(mask_vis[:,:,:3][rear]*0.45+np.array([64,220,130])*0.55).astype('uint8'); mask_vis[:,:,:3][floor]=(mask_vis[:,:,:3][floor]*0.45+np.array([60,170,255])*0.55).astype('uint8')
    panels=[]
    for arr in (original_composite,after,mask_vis):
        panels.append(Image.fromarray(arr).convert('RGB').crop((370,690,560,885)).resize((380,390)))
    panel=Image.new('RGB',(1140,420),'white'); draw=ImageDraw.Draw(panel)
    for i,(im,label) in enumerate(zip(panels,['Original / repaired local opacity','Independent rear lighting','Rear facade (green) / passage floor (blue)'])):
        panel.paste(im,(380*i,30)); draw.text((380*i+8,9),label,fill='black')
    panel.save(a.output/'portal-comparison.jpg',quality=95)
    out={f.name:{'sha256':sha(f.read_bytes()),'bytes':f.stat().st_size} for f in a.output.iterdir() if f.suffix in ('.png','.jpg')}
    for f in a.output.glob('*.png'):
        with Image.open(f) as im: im.verify()
    report={'source_sha256':SOURCE_SHA,'source_bytes':len(raw),'native_canvas':list(SIZE),'rear_polygon':REAR,'floor_polygon':FLOOR,'rear_pixels':int(rear.sum()),'floor_pixels':int(floor.sum()),'overlap_pixels':int((rear&floor).sum()),'newly_opaque_pixels':int((combined&(src[:,:,3]!=255)).sum()),'nonowned_rgba_changes':int(np.any(src!=baseline,axis=2)[fixed].sum()),'native_reassembly_exact':True,'alpha_composite_exact':True,'rear_lighting_changed_pixels':int(changed.sum()),'lighting_changes_outside_rear':int((changed&~rear).sum()),'outputs':out,'production_ready':False,'disposition':'CANDIDATE_ONLY'}
    (a.output/'metrics.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
if __name__=='__main__': main()
