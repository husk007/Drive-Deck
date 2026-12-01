#!/usr/bin/env python3
"""Candidate-only repair: transplant two ImageGen lancets onto the pinned RGB master.
No synthetic architecture, no geometry change outside registered patch rectangles.
"""
import hashlib,json,sys
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np

SOURCE_SHA='b6c5a9a17f950fbb6d47bec26cd7e585200730ce9f4e8c0a3d58b1c6cbf6a720'
DONOR_SHA='43ec59822523fb24d05d31306d7a97c98db9a16ba515e18609e276bb872be2ae'
PATCHES=[((609,443,666,559),(867,469,916,570)),((1044,443,1101,559),(1309,470,1358,571))]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(src,donor,out):
 src,donor,out=map(Path,(src,donor,out));out.mkdir(parents=True,exist_ok=True)
 assert sha(src)==SOURCE_SHA and sha(donor)==DONOR_SHA
 source=Image.open(src);art=Image.open(donor)
 assert source.mode==art.mode=='RGB' and source.size==art.size==(1672,941)
 original=np.asarray(source).copy(); result=original.copy(); allowed=np.zeros(original.shape[:2],bool); details=[]
 for db,tb in PATCHES:
  x0,y0,x1,y1=tb; w,h=x1-x0,y1-y0
  p=np.asarray(art.crop(db).resize((w,h),Image.Resampling.LANCZOS)).astype(float)
  s=original[y0:y1,x0:x1].astype(float)
  yy,xx=np.indices((h,w));distance=np.minimum.reduce([xx,yy,w-1-xx,h-1-yy]).astype(float)
  boundary=distance<=3
  offset=np.median(s[boundary]-p[boundary],axis=0)
  # Match pale plaster; leave the generated glass and its dark metal substantially unchanged.
  light=np.clip((p.mean(axis=2)-75)/95,0,1)
  corrected=np.clip(p+light[:,:,None]*offset,0,255)
  weight=np.clip(distance/6,0,1);weight=weight*weight*(3-2*weight)
  patch=np.rint(s*(1-weight[:,:,None])+corrected*weight[:,:,None]).astype(np.uint8)
  result[y0:y1,x0:x1]=patch;allowed[y0:y1,x0:x1]=True
  details.append({'donor_box':db,'target_box':tb,'median_wall_offset':offset.tolist(),'changed_pixels':int(np.any(patch!=s,axis=2).sum())})
 changed=np.any(result!=original,axis=2)
 assert not changed[~allowed].any();assert changed.sum()>0
 dest=out/'wiskitki-lancets-candidate.png';Image.fromarray(result).save(dest,compress_level=9)
 assert np.array_equal(np.asarray(Image.open(dest)),result)
 # Before/after closeups, unmodified original retained separately.
 sheet=Image.new('RGB',(960,440),(240,240,240));d=ImageDraw.Draw(sheet)
 for i,(label,img) in enumerate([('BEFORE',source),('AFTER',Image.fromarray(result))]):
  d.text((i*480+8,8),label,fill='black')
  for k,box in enumerate([(817,345,966,583),(1260,350,1409,588)]):
   p=img.crop(box).resize((225,360),Image.Resampling.LANCZOS);sheet.paste(p,(i*480+k*235+5,35))
 sheet.save(out/'before-after.png',compress_level=9)
 metrics={'source_sha256':SOURCE_SHA,'donor_sha256':DONOR_SHA,'dimensions':list(source.size),'patches':details,'changed_pixels':int(changed.sum()),'unchanged_pixels':int((~changed).sum()),'changed_outside_patches':int(changed[~allowed].sum()),'new_sky_or_ground_pixels':0,'candidate_sha256':sha(dest),'candidate_bytes':dest.stat().st_size,'production_ready':False}
 (out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');print(json.dumps(metrics))
if __name__=='__main__':main(*sys.argv[1:])
