#!/usr/bin/env python3
"""Reversible integer camera-registration pilot for the unfrozen Gliwice master.
Usage: python pilot_gliwice_reframe.py ORIGINAL.png OUTDIR
Requires Pillow, numpy, scipy. No production export, no replacement of source.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
src,out=Path(sys.argv[1]),Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
b=src.read_bytes();assert hashlib.sha256(b).hexdigest()=='06ed53711bc958fb219f781c62186acd1824846486326894e39eca3c98c79e0f'
im=Image.open(src);assert im.mode=='RGB' and im.size==(1672,941)
p=np.asarray(im).astype(np.float32);h,w=p.shape[:2];key=np.median(p[:10],axis=(0,1));d=np.linalg.norm(p-key,axis=2)
# Replay the previously reviewed lattice v2 matte on the exact original bytes.
ex=np.minimum(p[:,:,0],p[:,:,2])-p[:,:,1];core=(d<22)&(ex>180);core[880:]=False
contaminated=(ex>18)&(d<340);contaminated[880:]=False
solid=(ex<=12)&(d>90);solid[880:]=True
_,idx=distance_transform_edt(~solid,return_indices=True);f=p[idx[0],idx[1]]
fe=np.minimum(f[:,:,0],f[:,:,2])-f[:,:,1];ke=min(key[0],key[2])-key[1]
a=np.ones((h,w),np.float32);a[contaminated]=np.clip((ke-ex[contaminated])/np.maximum(ke-fe[contaminated],1),0,1);a[core]=0
#aa uses straight alpha, exact RGB of opaque non-key pixels preserved.
aa=np.rint(a*255).astype(np.uint8);rgb=p.copy();edge=contaminated&(aa>0)&(aa<255)
rec=(p[edge]-(1-a[edge,None])*key)/np.maximum(a[edge,None],1/255)
rec=np.clip(rec,0,255);re=np.minimum(rec[:,0],rec[:,2])-rec[:,1];bad=re>18;rec[bad]=f[edge][bad]
rgb[edge]=rec;rgb[aa==0]=0;rgb=np.rint(rgb).astype(np.uint8);rgba=np.dstack((rgb,aa))
# Before/after is one shared integer translation. No resampling, no crop of tower.
# Only proven opaque foreground along bottom is removed, with transparent top padding.
# Visual review must check that the cropped band has no fixed object contact.
choices=[0,24,36];selected=24
source_rgb=p.astype(np.uint8)
first_row=int(np.flatnonzero(((ex<=100)&(d>90)).any(axis=1))[0]);assert first_row==21
# Manually observed conservative lower bound of tower foundation and lamp contact area.
# The max row 905 covers both, based on native-resolution review.
contact_max_y=905
assert np.all(aa[h-max(choices):]==255)
outputs={};metrics={}
for dy in choices:
 v=np.zeros_like(rgba);m=np.empty_like(source_rgb);m[:]=key.astype(np.uint8)
 v[dy:]=rgba[:h-dy];m[dy:]=source_rgb[:h-dy]
 assert np.array_equal(v[dy:],rgba[:h-dy]);assert np.array_equal(m[dy:],source_rgb[:h-dy]);assert np.array_equal(v[dy:dy+contact_max_y+1],rgba[:contact_max_y+1]) if dy+contact_max_y<h else dy==36
 for label,color in [('day',(160,196,226)),('night',(16,28,49))]:
  c=Image.alpha_composite(Image.new('RGBA',(w,h),color+(255,)),Image.fromarray(v)).convert('RGB');outputs[(dy,label)]=c
  if dy==selected:c.save(out/(label+'-composite.png'))
 metrics[str(dy)]={'top_clearance_nonkey_px':first_row+dy,'retained_source_pixels':w*(h-dy),'cropped_ground_band_px':dy,'conservative_contact_clearance_px':h-1-contact_max_y-dy,'rgba_retained_identical':bool(np.array_equal(v[dy:],rgba[:h-dy])),'rgb_retained_identical':bool(np.array_equal(m[dy:],source_rgb[:h-dy]))}
 if dy==selected:
  Image.fromarray(m).save(out/'reframed-master-pilot.png');Image.fromarray(v).save(out/'reframed-foreground-pilot.png');Image.fromarray(v[:,:,3]).save(out/'reframed-alpha-pilot.png')
# Full frames at half resolution, plus full-res summit crops for the real margin.
contact=Image.new('RGB',(836*3,500),'white');draw=ImageDraw.Draw(contact)
for i,dy in enumerate(choices):
 draw.text((i*836+10,8),f'{dy:+d}px: summit {first_row+dy}px; ground crop {dy}px',fill='black');contact.paste(outputs[(dy,'day')].resize((836,470),Image.Resampling.LANCZOS),(i*836,30))
contact.save(out/'comparison.png')
report={'source_sha256':hashlib.sha256(b).hexdigest(),'source_bytes':len(b),'dimensions':[w,h],'source_mode':im.mode,'source_first_nonkey_row':first_row,'transform':{'matrix':[[1,0,0],[0,1,selected],[0,0,1]],'padding_top':'key RGB / zero alpha','crop_bottom_px':selected,'resampling':False,'camera_frozen':False},'choices':metrics,'selected_shift':selected,'production_ready':False,'files':{x.name:{'bytes':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()} for x in sorted(out.glob('*.png'))}}
(out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
