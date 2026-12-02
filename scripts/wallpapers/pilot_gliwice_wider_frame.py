#!/usr/bin/env python3
"""Unfrozen framing trial; use exact registered RGB ZIP and prior RGBA matte.
Usage: python pilot_gliwice_wider_frame.py ZIP RGBA.png OUTDIR
Never substitutes for the original or production BASE. Unknown side strips
are explicitly masked; no invented terrain or outpainting.
"""
import hashlib, io, json, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

zip_path, matte_path, out = map(Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)
sha = lambda b: hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    m = json.loads(z.read('manifest.json'))['items'][0]
    b = z.read(m['file'])
    assert m['handoff_id'] == 'gliwice-radiostacja-20261202T0001Z-redelivery'
    assert len(b) == m['bytes'] == 1777164
    assert sha(b) == m['sha256'] == '527c9afc5262d6eafed56fb039960f9ad8f588ebad6cbd2077c7812319b0d7a8'
assert sha(matte_path.read_bytes()) == '1cf99bfee2b617ea532c672c4fe21b5fc1d6d04fa6fca3c896e6928cdad38408'
source = Image.open(io.BytesIO(b)); matte = Image.open(matte_path)
assert source.mode == 'RGB' and matte.mode == 'RGBA' and source.size == matte.size == (1672,941)
w,h = source.size
p = np.array(matte); assert np.all(p[p[:,:,3] == 0,:3] == 0)
assert np.all(p[:10,:,3] == 0)
# One exact isotropic transform, bottom anchored: output (x,y) = s*(x,y)+(tx,ty).
# At s<1 no source rectangle is cropped. Use bicubic in premultiplied alpha.
# PIL's RGBA transform converts internally to RGBa before resampling.
scales = [1.0, .94, .90]; picked = .94
metrics = {}; previews = []
for s in scales:
    tx = (1-s)*w/2; ty = (1-s)*h
    inv = (1/s,0,-tx/s,0,1/s,-ty/s)
    q = np.array(matte.transform((w,h),Image.Transform.AFFINE,inv,Image.Resampling.BICUBIC,fillcolor=(0,0,0,0))) if s < 1 else p.copy()
    q[q[:,:,3] == 0,:3] = 0
    yy,xx = np.indices((h,w)); u = (xx+.5-tx)/s; v = (yy+.5-ty)/s
    unknown = (u<0)|(u>=w)
    q[unknown] = 0
    img = Image.fromarray(q,'RGBA')
    first = int(np.flatnonzero((q[:,:,3]>32).any(axis=1))[0])
    # The source-native landmarks were inspected: antenna at x~626, y~15;
    # lower footings around y~860; right lamp ground contact around y~908.
    metrics[str(s)] = {'scale':s,'matrix':[[s,0,tx],[0,s,ty],[0,0,1]],'top_clearance_alpha_gt32_px':first,'unknown_pixels':int(unknown.sum()),'source_rectangle_cropped':False,'bottom_ground_contact_source_y908_mapped':s*908+ty,'source_rectangle_output_edges':[tx,ty,tx+s*w,ty+s*h]}
    for label,color in [('day',(160,196,226)),('night',(16,28,49))]:
        c = np.array(Image.alpha_composite(Image.new('RGBA',(w,h),color+(255,)),img).convert('RGB'))
        # Diagnostic hatch, never exported as art.
        c[unknown] = np.where((((xx+yy)//8)%2)[unknown,None],(86,86,86),(145,145,145))
        comp=Image.fromarray(c,'RGB')
        if label == 'day': previews.append(comp.resize((836,470),Image.Resampling.LANCZOS))
        if s == picked: comp.save(out/f'{label}-diagnostic.png')
    if s == picked:
        img.save(out/'foreground-pilot.png')
        Image.fromarray(q[:,:,3],'L').save(out/'alpha-pilot.png')
        Image.fromarray((unknown*255).astype('uint8'),'L').save(out/'unknown-mask.png')
contact = Image.new('RGB',(836*3,500),'white'); draw = ImageDraw.Draw(contact)
for i,s in enumerate(scales):
    d=metrics[str(s)];draw.text((i*836+12,9),f'Scale {s:.2f} | summit margin {d["top_clearance_alpha_gt32_px"]} px | hatch = missing source',fill='black')
    contact.paste(previews[i],(836*i,30))
contact.save(out/'comparison.png')
report={'source_sha256':sha(b),'source_bytes':len(b),'zip_sha256':sha(zip_path.read_bytes()),'matte_sha256':sha(matte_path.read_bytes()),'size':[w,h],'trials':metrics,'selected_scale':picked,'camera_frozen':False,'production_ready':False,'files':{x.name:{'bytes':x.stat().st_size,'sha256':sha(x.read_bytes())} for x in sorted(out.glob('*.png'))}}
(out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
