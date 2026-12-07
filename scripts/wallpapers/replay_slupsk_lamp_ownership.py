#!/usr/bin/env python3
"""Conservative lamp-core ownership pilot, not a finished production light layer.
Inputs are exact V1 clock-corrected RGB and registered preliminary RGBA from the
2026-12-07 clock local QA ZIP; no inferred background or generated pixels.
"""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RGB_SHA='9763a77d45c0e7297ead1f9a0293286e23c4681552e49ea78d2e94eb96c2cfa3'
MATTE_SHA='7a74c2d41da025011c242f2adc9bb719d5747ecd0cdb709a7fac69b560412863'
# (y, left x, right x), manually traced from the native master, before erosion.
# Full lamp ownership is NOT implied; gaps and uncertain contours are excluded.
ENVELOPES={
 'left': [(622,388,389),(626,387,390),(629,384,393),(632,386,392),(636,386,393),(639,382,396),(643,376,401),(646,369,405),(649,369,406),(652,372,403),(656,374,402),(665,376,400),(675,378,398),(681,378,397),(683,381,394),(689,385,391),(693,384,392),(695,382,393),(699,384,392),(703,385,391),(706,384,392),(710,385,391),(768,384,391),(772,382,394),(776,381,394),(779,383,393),(783,382,394),(790,380,395),(797,380,395),(802,381,393),(805,383,392),(808,381,394),(811,381,394),(815,377,398),(819,373,402),(823,375,401),(826,376,399),(858,376,399),(862,373,402),(866,371,404),(872,371,404),(874,371,404)],
 'center': [(688,1029,1031),(691,1028,1032),(695,1027,1033),(699,1024,1038),(702,1017,1043),(705,1017,1043),(708,1019,1041),(716,1021,1039),(727,1023,1037),(730,1024,1036),(735,1027,1034),(739,1027,1034),(744,1028,1033),(748,1028,1033),(785,1028,1033),(789,1026,1035),(793,1026,1035),(799,1026,1035),(805,1026,1035),(810,1028,1033),(813,1026,1035),(817,1022,1038),(820,1020,1040),(823,1021,1039),(849,1022,1039),(852,1020,1040),(856,1019,1042),(859,1019,1042)],
 'right': [(714,1584,1586),(719,1583,1587),(723,1581,1589),(726,1577,1594),(729,1574,1596),(732,1577,1594),(735,1578,1593),(742,1579,1592),(748,1580,1591),(752,1583,1588),(756,1583,1588),(760,1583,1588),(764,1584,1587),(792,1584,1587),(796,1582,1590),(800,1583,1589),(805,1582,1590),(810,1583,1589),(815,1582,1590),(819,1579,1593),(822,1578,1594),(826,1579,1593),(842,1579,1593),(845,1577,1595),(848,1577,1596),(849,1577,1596)]
}
# Exclude open triangular braces under left and center glass; do not assume that
# all of the area inside the external silhouette belongs to the lamp.
GLASS={'left':(653,679),'center':(707,727),'right':(733,747)}
HOLES={'left':[[(384,683),(390,683),(387,689)]], 'center':[[(1027,731),(1032,731),(1030,735)]], 'right':[]}

def sha(x): return hashlib.sha256(x).hexdigest()
def png(a):
    b=io.BytesIO(); Image.fromarray(a).save(b,format='PNG',optimize=True); return b.getvalue()
def run(src,out,variant="v2"):
    out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(src) as z: raw=z.read('v1-master.png'); matte=z.read('v1-matte.png')
    assert sha(raw)==RGB_SHA and sha(matte)==MATTE_SHA
    rgb=np.array(Image.open(io.BytesIO(raw)).convert('RGB')); a=np.array(Image.open(io.BytesIO(matte)).convert('RGBA')); assert rgb.shape==(941,1672,3) and a.shape==(941,1672,4)
    results={}; masks=[]; files={}; w,h=1672,941
    for name,rows in ENVELOPES.items():
        poly=[(l,y) for y,l,r in rows]+[(r,y) for y,l,r in reversed(rows)]
        m=Image.new('L',(w,h)); d=ImageDraw.Draw(m); d.polygon(poly,fill=255)
        for hole in HOLES[name]: d.polygon(hole,fill=0)
        # One-pixel safety inset; also protect mixed/transparent sky, and any
        # pixel whose RGB was changed by prior matte work. The narrow stem of
        # the small right lamp intentionally remains conservative.
        mm=np.array(m.filter(ImageFilter.MinFilter(3)))>0
        mm &= (a[:,:,3]==255) & np.all(a[:,:,:3]==rgb,axis=2)
        if variant=="v2":
            # Conservative metal-only chroma gate; leave amber glass intact.
            # Avoid brick, plant, and chroma contaminated mixed pixels.
            c=rgb.astype(np.int16); r,g,b=c.transpose(2,0,1)
            y=np.arange(h)[:,None]; y0,y1=GLASS[name]; glass=(y>=y0)&(y<=y1)
            neutral_metal=(np.abs(r-g)<=18)&(np.abs(r-b)<=28)&(np.abs(g-b)<=20)&(c.max(axis=2)<=145)
            mm &= glass | neutral_metal
        masks.append(mm)
        files[name+'-core-mask.png']=png(mm.astype(np.uint8)*255)
        layer=np.zeros_like(a); layer[mm]=a[mm]
        files[name+'-core-rgba.png']=png(layer)
        ys,xs=np.where(mm); results[name]={'core_pixels':int(mm.sum()),'bounds':[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],'alpha_min':int(layer[mm,3].min())}
    total=np.sum(masks,axis=0); assert total.max()==1
    union=total.astype(bool); rest=a.copy();rest[union]=0
    files['remaining-rgba.png']=png(rest); files['union-mask.png']=png(union.astype(np.uint8)*255)
    recon=rest.copy()
    for mask in masks: recon[mask]=a[mask]
    assert np.array_equal(a,recon)
    for name,bg in [('light',(175,199,221)),('dark',(21,33,58))]:
        background=Image.new('RGBA',(w,h),bg+(255,))
        old=Image.alpha_composite(background,Image.fromarray(a)); new=Image.alpha_composite(background,Image.fromarray(rest))
        for mask in masks:
            layer=np.zeros_like(a); layer[mask]=a[mask]; new=Image.alpha_composite(new,Image.fromarray(layer))
        assert np.array_equal(np.array(old),np.array(new)); files[name+'-recombined.png']=png(np.array(new.convert('RGB')))
    # Diagnostic visual evidence: each native crop, overlay, isolated core.
    panels=[]
    for name,m in zip(ENVELOPES,masks):
        x0,y0,x1,y1=results[name]['bounds']; bounds=(max(0,x0-12),max(0,y0-12),min(w,x1+12),min(h,y1+12)); x0,y0,x1,y1=bounds
        crop=rgb[y0:y1,x0:x1]; sub=m[y0:y1,x0:x1]; overlay=crop.copy(); overlay[sub]=(crop[sub].astype(np.float32)*.45+np.array([32,255,255])*.55).astype(np.uint8)
        isolate=np.full_like(crop,90); isolate[sub]=crop[sub]
        strip=Image.new('RGB',((x1-x0)*3,y1-y0));
        for i,v in enumerate([crop,overlay,isolate]):strip.paste(Image.fromarray(v),((x1-x0)*i,0))
        panels.append((name,strip.resize((strip.width*3,strip.height*3))))
    preview=Image.new('RGB',(sum(im.width for _,im in panels),max(im.height for _,im in panels)+22),(235,235,235));d=ImageDraw.Draw(preview); x=0
    for name,im in panels:d.text((x+4,4),name+' | source / ownership / isolated core',fill=(0,0,0));preview.paste(im,(x,22));x+=im.width
    files['core-comparison.png']=png(np.array(preview))
    # Repeat actual export, verify byte-for-byte output by caller; all layers
    # source-exact and non-overlapping. Do not treat this as LIGHT/DEPTH approval.
    report={'source_rgb_sha256':sha(raw),'source_matte_sha256':sha(matte),'dimensions':[w,h],'variant':variant,'lamps':results,'owned_pixels':int(union.sum()),'overlap_pixels':int((total>1).sum()),'reconstructed_rgba_differences':int(np.count_nonzero(np.any(a!=recon,axis=2))),'light_composite_differences':0,'dark_composite_differences':0,'production_ready':False,'files':{n:{'sha256':sha(v),'bytes':len(v)} for n,v in files.items()}}
    for n,v in files.items(): (out/n).write_bytes(v)
    (out/'measurements.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source_zip',type=Path);p.add_argument('out',type=Path);p.add_argument('--variant',choices=['v1','v2'],default='v2');q=p.parse_args();print(json.dumps(run(q.source_zip,q.out,q.variant),indent=2))
