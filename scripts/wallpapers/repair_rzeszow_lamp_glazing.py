#!/usr/bin/env python3
"""Conservative glass interior mask and chroma correction on the pinned original.
Candidate only; does not freeze camera, approve BASE or implement light spill.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SOURCE = '13003ed8cebc4f227d14e88a739579688c144347ba3e33edf65be059f0264a98'
# Traced on 3x inspection crop at (350,310), conservative interior only.
PANES_3X = [
    [(84,224),(112,209),(126,354),(113,359)],
    [(126,207),(183,204),(174,350),(139,351)],
    [(197,210),(229,225),(205,354),(187,351)],
    [(433,282),(460,271),(472,403),(458,407)],
    [(473,265),(527,265),(515,398),(483,399)],
    [(541,272),(569,284),(546,405),(527,398)],
]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    raw = a.source.read_bytes()
    if sha(raw) != SOURCE:
        raise ValueError('Wrong source bytes; re-trace if camera or geometry changes')
    im = Image.open(a.source)
    im.verify()
    im = Image.open(a.source).convert('RGB')
    if im.size != (1672,941):
        raise ValueError('Wrong canvas')
    a.output.mkdir(parents=True, exist_ok=True)
    rgb = np.asarray(im).copy()
    mask = Image.new('L',im.size)
    draw = ImageDraw.Draw(mask)
    polygons = [[(350+round(x/3),310+round(y/3)) for x,y in pane] for pane in PANES_3X]
    for pane in polygons:
        draw.polygon(pane, fill=255)
    owned = np.asarray(mask)>0
    v = rgb.astype(np.int16)
    magenta = np.minimum(v[:,:,0],v[:,:,2])-v[:,:,1]
    corrected = rgb.copy()
    repair = owned & (magenta>3)
    # Keep red and blue and only lift green; retain luminance texture, metal untouched.
    corrected[:,:,1][repair] = (np.minimum(v[:,:,0],v[:,:,2])-3)[repair].astype(np.uint8)
    changed = np.any(corrected!=rgb,axis=2)
    assert not np.any(changed & ~owned)
    residual = np.minimum(corrected[:,:,0],corrected[:,:,2]).astype(np.int16)-corrected[:,:,1]
    assert not np.any(owned & (residual>3))
    # Compare day and night on the actual source crop, with a conservative sky key
    # for visualization only. No claims about global alpha or edge acceptance.
    sky = (v[:,:,0]>200)&(v[:,:,2]>200)&(v[:,:,1]<80)&(magenta>100)
    assert not np.any(sky & owned)
    alpha = np.where(sky,0,255).astype(np.uint8)
    def composite(arr,bg):
        fg=Image.fromarray(np.dstack((arr,alpha)))
        return np.array(Image.alpha_composite(Image.new('RGBA',im.size,bg),fg).convert('RGB'))
    day0=composite(rgb,(152,187,214,255)); day1=composite(corrected,(152,187,214,255))
    night_rgb=np.round(corrected.astype(float)*np.array([.32,.37,.49])).astype(np.uint8)
    off=composite(night_rgb,(22,35,60,255))
    on=off.copy()
    # Diagnostic emissive glass color only. No bloom or inferred lighting outside glass.
    warm=np.array([255,207,137])
    on[owned]=np.round(.72*warm+.28*corrected[owned]).astype(np.uint8)
    lit_changed=np.any(on!=off,axis=2)
    assert np.array_equal(lit_changed,owned)
    assert not np.any(np.any(day0!=day1,axis=2)&~owned)
    # Persist a source-registered mask, corrected master (local only) and contact sheet.
    mask.save(a.output/'lamp-glass-mask.png',optimize=True)
    Image.fromarray(corrected).save(a.output/'corrected-rgb-candidate.png',optimize=True)
    # Visualize ownership overlay, corrected day, off/on using same source coordinates.
    overlay=day1.copy();overlay[owned]=np.round(.45*overlay[owned]+.55*np.array([0,240,100])).astype(np.uint8)
    crop=(350,310,560,520);sz=(420,420)
    sheet=Image.new('RGB',(1260,880),(240,240,240));d=ImageDraw.Draw(sheet)
    panels=[('Original / day',day0),('Glass ownership',overlay),('Corrected / day',day1),('Night / lamp off',off),('Night / lamp on',on)]
    for i,(label,arr) in enumerate(panels):
        x=(i%3)*420;y=(i//3)*440
        d.text((x+10,y+5),label,fill=(10,10,10))
        sheet.paste(Image.fromarray(arr).crop(crop).resize(sz,Image.Resampling.NEAREST),(x,y+20))
    sheet.save(a.output/'lamp-comparison.jpg',quality=94)
    result={'source_sha256':sha(raw),'source_bytes':len(raw),'native_canvas':list(im.size),'polygons':polygons,'glass_pixels':int(owned.sum()),'magenta_excess_gt3_before':int((owned&(magenta>3)).sum()),'magenta_excess_gt3_after':int((owned&(residual>3)).sum()),'corrected_pixels':int(changed.sum()),'changed_outside_mask':int((changed&~owned).sum()),'night_on_changed_pixels':int(lit_changed.sum()),'night_on_changes_outside_mask':int((lit_changed&~owned).sum()),'outputs':{}}
    for f in a.output.iterdir():
        if f.suffix in ('.png','.jpg'):
            with Image.open(f) as check:check.verify()
            data=f.read_bytes();result['outputs'][f.name]={'bytes':len(data),'sha256':sha(data),'git_blob':hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()}
    (a.output/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
