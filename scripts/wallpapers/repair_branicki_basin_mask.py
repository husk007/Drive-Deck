"""Conservative visible water ownership fixture, not final scene geometry."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SOURCE_SHA = 'bb5c599a3584ba3d1de4e05bd4c8e1eb9f008c10a76c5d76de5c083c0ecaf3e8'
SIZE = (1672, 941)
# Interior waterline, inset from masonry and shadowed back rim; manual native points.
POLYGON = [(895,645),(956,643),(1000,641),(1100,641),(1200,641),(1300,641),(1400,643),(1490,645),(1550,650),(1594,656),(1611,660),(1580,667),(1510,669),(1400,669),(1300,670),(1200,670),(1100,670),(1010,667),(961,664),(920,659)]

def sha(data): return hashlib.sha256(data).hexdigest()

def run(source, out):
    out.mkdir(parents=True, exist_ok=True)
    raw=source.read_bytes()
    assert sha(raw)==SOURCE_SHA
    with Image.open(source) as im:
        assert im.size==SIZE and im.mode=='RGB'
        rgb=np.array(im)
    mask=Image.new('L', SIZE, 0)
    ImageDraw.Draw(mask).polygon(POLYGON,fill=255)
    m=np.asarray(mask)==255
    mask.save(out/'water-mask-candidate.png',optimize=True)
    # The fixture partitions RGB source exactly; it does not key the sky or export BASE.
    fixed=np.dstack((rgb,np.where(m,0,255).astype(np.uint8)))
    water=np.dstack((rgb,np.where(m,255,0).astype(np.uint8)))
    fixed[m,:3]=0; water[~m,:3]=0
    fixed_im=Image.fromarray(fixed); water_im=Image.fromarray(water)
    combined=np.array(Image.alpha_composite(fixed_im,water_im))
    assert np.array_equal(combined[:,:,:3],rgb) and np.all(combined[:,:,3]==255)
    assert not np.any((fixed[:,:,3]>0)&(water[:,:,3]>0))
    tint=water.copy(); tint[m,:3]=np.clip(rgb[m].astype(float)*[.53,.76,.98],0,255).astype(np.uint8)
    comp=Image.alpha_composite(fixed_im,Image.fromarray(tint)).convert('RGB')
    delta=np.any(np.array(comp)!=rgb,axis=2)
    assert np.count_nonzero(delta&~m)==0
    # Diagnostic visualizations, not wallpaper exports.
    crop=(800,600,1672,735)
    orig=Image.fromarray(rgb)
    outline=rgb.copy(); outline[m]=np.rint(.55*rgb[m]+.45*np.array([0,235,255])).astype(np.uint8)
    panels=[('Original RGB, native crop',orig.crop(crop)),('Conservative water ownership, cyan',Image.fromarray(outline).crop(crop)),('Water-only color test; rim unchanged',comp.crop(crop))]
    sheet=Image.new('RGB',(872,3*160),(25,25,25)); d=ImageDraw.Draw(sheet)
    for i,(label,img) in enumerate(panels):
        d.text((8,i*160+5),label,fill='white');sheet.paste(img,(0,i*160+24))
    sheet.save(out/'basin-comparison.jpg',quality=95)
    comp.save(out/'source-water-color-test.png',optimize=True)
    mask_raw=(out/'water-mask-candidate.png').read_bytes()
    report={'source_sha256':sha(raw),'source_bytes':len(raw),'canvas':list(SIZE),'polygon':POLYGON,'water_pixels':int(m.sum()),'mask_sha256':sha(mask_raw),'mask_bytes':len(mask_raw),'mask_bbox':mask.getbbox(),'reassembly_rgb_error_pixels':int(np.count_nonzero(np.any(combined[:,:,:3]!=rgb,axis=2))),'overlap_pixels':0,'tint_changed_pixels':int(delta.sum()),'tint_outside_mask_pixels':int(np.count_nonzero(delta&~m)),'comparison_sha256':sha((out/'basin-comparison.jpg').read_bytes())}
    for p in (out/'water-mask-candidate.png',out/'source-water-color-test.png',out/'basin-comparison.jpg'):
        with Image.open(p) as im: im.verify()
    (out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.source,a.out)
