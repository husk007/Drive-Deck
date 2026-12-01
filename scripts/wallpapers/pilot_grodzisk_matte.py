#!/usr/bin/env python3
"""Source-locked Grodzisk candidate matte; not production BASE or artistic correction."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt, label
from PIL import Image, ImageDraw
SHA='7c87d1e895ec135b512b1aaef909c9323c1aef542babe90ce20064866ebd4263'
HORIZON_LIMIT=780
# Inclusive-exclusive rectangles only for fine structures, not semantic ownership.
ROIS={'cross':(505,0,583,112),'lantern_ironwork':(481,117,621,234),'lamp':(43,515,105,675),'gate':(231,745,343,877)}
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('--zip',type=Path,required=True);a=p.parse_args()
 raw=a.source.read_bytes();assert sha(raw)==SHA
 with zipfile.ZipFile(a.zip) as z:
  m=json.loads(z.read('manifest.json'));assert z.testzip() is None and len(m['items'])==1
  i=m['items'][0];assert i['sha256']==SHA and i['bytes']==len(raw) and z.read(i['file'])==raw
 im=Image.open(io.BytesIO(raw));im.load();assert im.mode=='RGB' and im.size==(1672,941)
 original=np.asarray(im);rgb=original.astype(np.float32);r,g,b=rgb.transpose(2,0,1);q=np.minimum(r,b)-g
 y,x=np.indices(q.shape);core=(q>190)&(g<40)&(np.minimum(r,b)>210);assert not core[HORIZON_LIMIT:].any()
 key=np.median(rgb[core],axis=0);dist=distance_transform_edt(~core)
 fine=np.zeros(q.shape,dtype=bool)
 for x0,y0,x1,y1 in ROIS.values():fine[y0:y1,x0:x1]=True
 eligible=((dist<=4)|fine|(q>65))&(q>12)&(y<HORIZON_LIMIT)
 protected=~(eligible|core);_,ind=distance_transform_edt(~protected,return_indices=True)
 f=rgb[ind[0],ind[1]];d=f-key
 proj=np.sum((rgb-key)*d,axis=2)/np.maximum(np.sum(d*d,axis=2),1)
 alpha=np.ones(q.shape,np.float32);alpha[core]=0;edge=eligible&~core;alpha[edge]=np.clip(proj[edge],0,1)
 delicate=edge&(fine|(q>65));alpha[delicate]=np.minimum(alpha[delicate],np.clip(1-q[delicate]/250,0,1))
 A=np.rint(alpha*255).astype(np.uint8);alpha=A.astype(np.float32)/255;partial=(A>0)&(A<255)
 c=rgb.copy();c[partial]=np.clip((rgb[partial]-(1-alpha[partial,None])*key)/alpha[partial,None],0,255)
 c[A==0]=0;v1=np.dstack((np.rint(c).astype(np.uint8),A));q1=np.minimum(v1[:,:,0].astype(int),v1[:,:,2].astype(int))-v1[:,:,1].astype(int)
 # v2 bounded despill for eligible chroma edge only. Do not recolor the architecture, hedge or ground.
 remaining=np.maximum(np.minimum(c[:,:,0],c[:,:,2])-c[:,:,1]-12,0);fix=eligible&(A>0)
 c[:,:,0][fix]-=remaining[fix];c[:,:,2][fix]-=remaining[fix];c[A==0]=0
 # Neutralize excessive green from unmixing only in partially transparent metal ROIs.
 metal=np.zeros(q.shape,dtype=bool)
 for name in ('cross','lantern_ironwork','lamp'):
  x0,y0,x1,y1=ROIS[name];metal[y0:y1,x0:x1]=True
 green_region=metal&eligible&partial
 excess=np.maximum(c[:,:,1]-np.maximum(c[:,:,0],c[:,:,2])-12,0)
 green_before=int((green_region&(excess>0)).sum());c[:,:,1][green_region]-=excess[green_region]
 green_after=int((green_region&(c[:,:,1]-np.maximum(c[:,:,0],c[:,:,2])>12.01)).sum())
 v2=np.dstack((np.rint(np.clip(c,0,255)).astype(np.uint8),A));q2=np.minimum(v2[:,:,0].astype(int),v2[:,:,2].astype(int))-v2[:,:,1].astype(int)
 assert np.array_equal(v2[:,:,:3][protected],original[protected]) and np.all(A[protected]==255)
 assert np.all(A[HORIZON_LIMIT:]==255) and np.all(v2[A==0]==0)
 out=a.output;out.mkdir(parents=True,exist_ok=True)
 fg=Image.fromarray(v2,'RGBA');fg.save(out/'foreground-pilot.png',compress_level=9);Image.fromarray(A).save(out/'alpha-pilot.png',compress_level=9)
 def composite(rgba,color):return Image.alpha_composite(Image.new('RGBA',im.size,color+(255,)),Image.fromarray(rgba,'RGBA')).convert('RGB')
 night=(16,26,51);day=(157,193,221)
 hard=np.dstack((original,np.where(q>=80,0,255).astype(np.uint8)))
 dayim=composite(v2,day);nightim=composite(v2,night)
 dayim.save(out/'day-composite.png',compress_level=9);nightim.save(out/'night-composite.png',compress_level=9)
 hardim=composite(hard,night);v1im=composite(v1,night)
 cols=[im,hardim,v1im,nightim];crops=[(k,v) for k,v in ROIS.items()];cw=320;ch=40+sum((v[3]-v[1])*2+30 for _,v in crops)
 sheet=Image.new('RGB',(cw*4,ch),(244,244,244));d=ImageDraw.Draw(sheet)
 for i,title in enumerate(['RGB original','Hard key','Soft matte v1','Soft matte v2 + despill']):d.text((cw*i+5,10),title,fill=(10,10,10))
 yy=40
 for name,box in crops:
  d.text((5,yy+4),name,fill=(10,10,10));w,h=box[2]-box[0],box[3]-box[1];scale=min(2,(cw-10)/w)
  for i,img in enumerate(cols):sheet.paste(img.crop(box).resize((round(w*scale),round(h*scale)),Image.Resampling.NEAREST),(i*cw+5,yy+28))
  yy+=h*2+30
 sheet.save(out/'detail-comparison.jpg',quality=95,subsampling=0)
 with Image.open(out/'foreground-pilot.png') as f:assert np.array_equal(np.array(f),v2)
 with Image.open(out/'alpha-pilot.png') as f:assert np.array_equal(np.array(f),A)
 lab,_=label(core);cc=np.bincount(lab.ravel());holes=sorted([int(n) for i,n in enumerate(cc) if i not in (0,lab[0,0]) and n>=8],reverse=True)
 report={'source_sha256':SHA,'source_bytes':len(raw),'dimensions':list(im.size),'source_matches_zip':True,'key_rgb':key.tolist(),'sky_core_pixels':int(core.sum()),'transparent_pixels':int((A==0).sum()),'partial_alpha_pixels':int(partial.sum()),'protected_pixels_unchanged':int(protected.sum()),'ground_below_y780_opaque':bool(np.all(A[780:]==255)),'separate_chroma_components_ge_8px':holes,'strong_magenta_visible_v1':int(((q1>80)&(A>0)).sum()),'strong_magenta_visible_v2':int(((q2>80)&(A>0)).sum()),'changed_rgb_pixels_v1_to_v2':int(np.any(v1[:,:,:3]!=v2[:,:,:3],axis=2).sum()),'green_excess_metal_before':green_before,'green_excess_metal_after':green_after,'alpha_unchanged_v1_to_v2':bool(np.array_equal(v1[:,:,3],v2[:,:,3])),'production_ready':False,'files':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(out.iterdir()) if p.suffix in ('.png','.jpg')}}
 (out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
