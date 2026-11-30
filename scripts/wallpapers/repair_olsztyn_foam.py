#!/usr/bin/env python3
"""Source-specific foam contact pilot, not production BASE or SURFACE."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw

SOURCE_SHA = 'd5f364ad2c8ae066b620257a9a9b60171ab7308c3280639ab27867510d412e82'
CASCADE_SHA = 'f4d48714dfd7ecbc70bd18538f456acdd28da067989129eda57a0411524d82af'
SIZE = (1672, 941)
CASCADE = [(742,783),(760,781),(800,780),(950,780),(1100,780),(1250,779),(1286,779),(1292,803),(1289,810),(1260,811),(1100,811),(950,811),(800,811),(756,810),(736,810),(738,800)]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def maskfile(p,m): Image.fromarray(m.astype(np.uint8)*255,'L').convert('1').save(p,optimize=True)
def main(src,out):
    out.mkdir(parents=True,exist_ok=True)
    assert sha(src)==SOURCE_SHA
    im=Image.open(src); assert im.mode=='RGB' and im.size==SIZE
    rgb=np.asarray(im); x=rgb.astype(np.float32)
    cas=Image.new('1',SIZE,0); ImageDraw.Draw(cas).polygon(CASCADE,fill=1); cas=np.asarray(cas,dtype=bool)
    assert cas.sum()==17497
    maskfile(out/'cascade_parent_mask.png',cas)
    # The previous source-pinned mask is reproducible with identical decoded pixels;
    # compressed bytes depend on encoder version, so record the actual hash.
    lum=x@np.array([.2126,.7152,.0722],np.float32)
    # Contact ridge at y806..810; use nearby water/curtain colors, not the bridge.
    up=ndi.median_filter(np.median(x[800:805],axis=0),size=(3,1))
    down=ndi.median_filter(np.median(x[813:818],axis=0),size=(3,1))
    estimate=x.copy()
    for y in range(805,812):
        w=(y-804)/8; estimate[y]=(1-w)*up+w*down
    delta=lum-estimate@np.array([.2126,.7152,.0722],np.float32)
    band=np.zeros_like(cas);band[805:812]=True;band &=cas
    seeds=band&(delta>42)
    allowed=band&(delta>12)
    foam=ndi.binary_propagation(seeds,mask=allowed)
    curtain=cas&~foam
    assert not np.any(foam&curtain) and np.array_equal(foam|curtain,cas)
    # Preserve exact ownership separately from the approximate foam-off appearance.
    neutral=x.copy(); weight=np.clip((delta-12)/32,0,1)
    neutral[foam]=x[foam]*(1-weight[foam,None])+estimate[foam]*weight[foam,None]
    neutral=np.rint(np.clip(neutral,0,255)).astype(np.uint8)
    assert np.array_equal(neutral[~foam],rgb[~foam])
    restored=neutral.copy(); restored[foam]=rgb[foam]
    assert np.array_equal(restored,rgb)
    maskfile(out/'foam_contact_mask.png',foam);maskfile(out/'falling_curtain_mask.png',curtain)
    for name,m in [('foam_contact',foam),('falling_curtain',curtain)]:
        assert np.array_equal(np.asarray(Image.open(out/(name+'_mask.png')),dtype=bool),m)
    Image.fromarray(neutral).save(out/'foam-off-composite.png',optimize=True)
    overlay=rgb.copy();overlay[foam]=np.rint(.3*x[foam]+.7*np.array([255,130,50])).astype(np.uint8)
    crop=(720,770,1310,830); canvas=Image.new('RGB',(1180,3*145),(25,29,35));d=ImageDraw.Draw(canvas)
    for i,(label,img) in enumerate([('Before: original waterfall and bright contact foam',im),('Foam ownership (orange): constrained to previous cascade',Image.fromarray(overlay)),('After: approximate local foam-off composite; no geometry change',Image.fromarray(neutral))]):
        d.text((8,i*145+5),label,fill='white');canvas.paste(img.crop(crop).resize((1180,120)),(0,i*145+23))
    canvas.save(out/'foam-comparison.jpg',quality=95,subsampling=0)
    before=lum[foam];after=(neutral.astype(np.float32)@np.array([.2126,.7152,.0722],np.float32))[foam]
    report={'source_sha256':sha(src),'source_bytes':src.stat().st_size,'dimensions':list(SIZE),'cascade_parent_expected_sha256':CASCADE_SHA,'cascade_parent_actual_sha256':sha(out/'cascade_parent_mask.png'),'parent_pixels':int(cas.sum()),'foam_pixels':int(foam.sum()),'curtain_pixels':int(curtain.sum()),'overlap_pixels':int((foam&curtain).sum()),'partition_missing_pixels':int((cas&~(foam|curtain)).sum()),'outside_foam_changed':int(np.any(neutral[~foam]!=rgb[~foam],axis=1).sum()),'changed_foam_pixels':int(np.any(neutral[foam]!=rgb[foam],axis=1).sum()),'exact_restore_error_pixels':int(np.any(restored!=rgb,axis=2).sum()),'foam_mean_luminance_before':float(before.mean()),'foam_mean_luminance_after':float(after.mean()),'production_ready':False,'limitations':['Foam-off color is estimated from adjacent water, not observed hidden water.','Contact band only; residual pale spray and reflected streaks beyond the original cascade mask remain.','Binary mask is an ownership fixture, not final foam alpha or animation.','Re-register after the geometry and weir are corrected.'],'files':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in out.iterdir() if p.is_file() and p.name!='measurement.json'}}
    (out/'measurement.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.out)
