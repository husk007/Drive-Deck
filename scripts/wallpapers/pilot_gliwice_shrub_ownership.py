#!/usr/bin/env python3
"""Provisional two-shrub ownership on the pinned original Gliwice master.
No background reconstruction, alpha estimation or camera freeze is claimed.
Usage: python pilot_gliwice_shrub_ownership.py SOURCE.png OUTPUT_DIR
"""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

EXPECTED = '06ed53711bc958fb219f781c62186acd1824846486326894e39eca3c98c79e0f'
# Outlines traced on the original (not shifted) canvas, deliberately provisional.
POLYGONS = [
    [(1109,857),(1112,851),(1118,849),(1122,846),(1128,847),
     (1135,845),(1148,846),(1158,845),(1170,846),(1182,844),
     (1194,845),(1204,848),(1210,850),(1215,855),(1219,860),
     (1218,866),(1213,867),(1115,867),(1110,864)],
    [(1278,869),(1280,862),(1284,858),(1290,853),(1298,851),
     (1301,849),(1308,850),(1315,847),(1324,850),(1330,848),
     (1338,849),(1348,848),(1357,850),(1365,851),(1372,855),
     (1378,858),(1382,865),(1383,872),(1380,876),(1376,877),
     (1286,877),(1280,874)]
]

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def run(src, out):
    raw=Path(src).read_bytes()
    assert sha(raw)==EXPECTED, 'Wrong source; do not reuse masks after art/framing changes'
    im=Image.open(src); assert im.mode=='RGB' and im.size==(1672,941)
    rgb=np.array(im); w,h=im.size
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    outline=Image.new('L',(w,h)); d=ImageDraw.Draw(outline)
    for p in POLYGONS: d.polygon(p,fill=255)
    support=np.array(outline.filter(ImageFilter.MaxFilter(5)))>0
    core=np.array(outline.filter(ImageFilter.MinFilter(5)))>0
    # Do not assign the overlapped sapling trunk or the uncertain rear/tree edges.
    yy,xx=np.ogrid[:h,:w]
    overlap=((xx>=1127)&(xx<=1133)&(yy>=840)&(yy<=868)) | ((xx<=1293)&(xx>=1275)&(yy<=860)&(yy>=847))
    core &= ~overlap
    uncertain=support & ~core
    keep=~support
    assert np.all(core.astype(np.uint8)+uncertain+keep==1)
    def mask(name,m):
        Image.fromarray(m.astype(np.uint8)*255).save(out/name,optimize=True)
    def rgba(name,m):
        a=np.zeros((h,w,4),np.uint8); a[m,:3]=rgb[m]; a[m,3]=255
        Image.fromarray(a).save(out/name,optimize=True)
        return a
    mask('shrub-core.png',core); mask('unresolved-edge.png',uncertain); mask('exclusion.png',support)
    a=rgba('shrub-core-rgba.png',core); b=rgba('unresolved-rgba.png',uncertain); c=rgba('retained-rgba.png',keep)
    rec=a[:,:,:3]+b[:,:,:3]+c[:,:,:3]
    assert np.array_equal(rec,rgb)
    # Diagnostic overlay, NOT production image. Orange = unresolved ownership.
    over=rgb.copy(); over[core]=(over[core].astype(np.uint16)+np.array([0,240,240],np.uint16))//2
    over[uncertain]=(over[uncertain].astype(np.uint16)+np.array([255,130,0],np.uint16))//2
    crop=(1085,835,1400,884)
    panels=[('Original RGB',im),('Cyan: core / orange: unresolved',Image.fromarray(over)),('Excluded area (not reconstructed)',Image.fromarray(c)),('Isolated known shrub core',Image.fromarray(a))]
    sheet=Image.new('RGB',(1260,4*220),(30,30,30)); sd=ImageDraw.Draw(sheet)
    for i,(label,img) in enumerate(panels):
        sd.text((10,i*220+5),label,fill='white')
        r=img.crop(crop).convert('RGBA').resize((1260,196),Image.Resampling.NEAREST)
        bg=Image.new('RGBA',r.size,(120,120,120,255)); bg.alpha_composite(r)
        sheet.paste(bg.convert('RGB'),(0,i*220+24))
    sheet.save(out/'comparison.png',optimize=True)
    files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(out.glob('*.png'))}
    result={'source_sha256':sha(raw),'source_bytes':len(raw),'dimensions':[w,h],'source_mode':im.mode,'core_pixels':int(core.sum()),'unresolved_pixels':int(uncertain.sum()),'exclusion_pixels':int(support.sum()),'retained_pixels':int(keep.sum()),'changed_outside_exclusion':int(np.count_nonzero(np.any(c[keep,:3]!=rgb[keep],axis=1))),'exact_original_reconstruction':True,'production_ready':False,'polygons':POLYGONS,'files':files}
    (out/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    print(json.dumps(run(sys.argv[1],sys.argv[2]),indent=2))
