#!/usr/bin/env python3
"""Candidate-only water ownership pilot for the exact Bydgoszcz recovery original.
Requires Pillow and NumPy. No publication or production status changes.
The visible water is NOT neutral: original reflected buildings/trees remain.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

SOURCE = '31f1e1c76755cf3e88d0ed82c7ba5b07dca38cf289a14ca3c122c8f7d6d9e2e2'
# Native pixel coordinates, traced from a 2x inspection of the original quay.
# Intentionally conservative: leave the contact/shadow seam on the fixed quay.
POINTS = [(0,774),(140,778),(290,781),(418,786),(550,790),(690,793),
          (836,796),(940,800),(1100,802),(1254,805),(1285,808),
          (1450,810),(1671,813)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('out', type=Path)
    args = p.parse_args()
    if sha(args.source) != SOURCE:
        raise ValueError('Wrong source; re-trace if the camera changes')
    with Image.open(args.source) as im:
        im.verify()
    with Image.open(args.source) as im:
        if im.mode != 'RGBA' or im.size != (1672,941):
            raise ValueError('Native canvas mismatch')
        a = np.array(im)
    h,w = a.shape[:2]
    y = np.arange(h)[:,None]
    boundary = np.ceil(np.interp(np.arange(w), *zip(*POINTS))).astype(int)
    mask = y >= boundary[None,:]
    # The source has a global opacity defect. Restore opacity only in the
    # independently identified water interior; leave all other source bytes alone.
    if int(a[mask,3].min()) < 225:
        raise ValueError('Unexpected water opacity: inspect source first')
    working = a.copy()
    working[mask,3] = 255
    water = np.where(mask[:,:,None],working,0).astype(np.uint8)
    fixed = np.where(mask[:,:,None],0,working).astype(np.uint8)
    recomposed = np.array(Image.alpha_composite(Image.fromarray(fixed),Image.fromarray(water)))
    visible = working[:,:,3]>0
    assert np.array_equal(recomposed[visible],working[visible])
    assert np.array_equal(working[~mask],a[~mask])
    assert np.array_equal(working[:,:,:3],a[:,:,:3])
    assert not np.any((water[:,:,3]>0)&(fixed[:,:,3]>0))
    assert np.array_equal(water[:,:,3],mask.astype(np.uint8)*255)
    args.out.mkdir(parents=True,exist_ok=True)
    outputs = {'water-candidate.png':water,'fixed-complement.png':fixed,
               'water-mask-candidate.png':mask.astype(np.uint8)*255}
    for name,pixels in outputs.items():
        Image.fromarray(pixels).save(args.out/name,optimize=True)
        with Image.open(args.out/name) as im:
            im.verify()
        with Image.open(args.out/name) as im:
            assert np.array_equal(np.array(im),pixels)
    # Actual source-derived compositing test: tint only the independent water plane.
    # Not an artistic neutral-water replacement, renderer or production preview.
    tint = water.copy()
    tint[mask,:3] = np.round(water[mask,:3]*0.55 + np.array([43,120,165])*0.45).astype(np.uint8)
    bg = Image.new('RGBA',(w,h),(153,180,201,255))
    base = Image.alpha_composite(bg,Image.fromarray(fixed))
    before = Image.alpha_composite(base,Image.fromarray(water)).convert('RGB')
    after = Image.alpha_composite(base,Image.fromarray(tint)).convert('RGB')
    changed = np.any(np.array(before)!=np.array(after),axis=2)
    assert not changed[~mask].any()
    panel = Image.new('RGB',(w,h*2))
    panel.paste(before,(0,0)); panel.paste(after,(0,h))
    panel.resize((836,941),Image.Resampling.LANCZOS).save(args.out/'comparison.jpg',quality=94)
    strip = Image.new('RGB',(w,200*2))
    strip.paste(before.crop((0,730,w,930)),(0,0));strip.paste(after.crop((0,730,w,930)),(0,200))
    strip.save(args.out/'contact-comparison.jpg',quality=96)
    result = {'source_sha256':SOURCE,'source_bytes':args.source.stat().st_size,'native_canvas':[w,h],
              'waterline_points':POINTS,'water_pixels':int(mask.sum()),'water_fraction':float(mask.mean()),
              'water_original_alpha_min':int(a[mask,3].min()),'water_original_alpha_max':int(a[mask,3].max()),
              'newly_opaque_water_pixels':int((mask&(a[:,:,3]!=255)).sum()),
              'nonwater_changed_pixels':int(np.count_nonzero(np.any(working[~mask]!=a[~mask],axis=1))),
              'recomposition_visible_rgba_exact':True,'mask_equals_water_alpha':True,
              'water_fixed_overlap_pixels':0,'tint_changed_pixels':int(changed.sum()),
              'tint_changes_outside_mask':int(changed[~mask].sum()),
              'outputs':{name:{'bytes':(args.out/name).stat().st_size,'sha256':sha(args.out/name)}
                         for name in [*outputs,'comparison.jpg','contact-comparison.jpg']},
              'production_ready':False,'limits':'Visible-water footprint only; contact seam stays fixed, existing reflections and seasonal foliage not removed, original camera not frozen.'}
    (args.out/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__ == '__main__':
    main()
