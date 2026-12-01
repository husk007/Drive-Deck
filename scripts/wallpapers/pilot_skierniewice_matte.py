#!/usr/bin/env python3
"""Source-pinned candidate matte, not a production BASE."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt, label
from PIL import Image, ImageDraw
SHA='07c29ef1ccf4a730649094c9c14450d23858d5ba40ae0a7617ee40d2f7baa704'
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('bundle',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 raw=a.source.read_bytes();assert sha(raw)==SHA
 with zipfile.ZipFile(a.bundle) as z:
  m=json.loads(z.read('manifest.json'));assert z.testzip() is None and len(m['items'])==1
  i=m['items'][0];assert i['sha256']==SHA and i['bytes']==len(raw) and z.read(i['file'])==raw
 im=Image.open(io.BytesIO(raw));im.load();assert im.mode=='RGB' and im.size==(1672,941)
 original=np.asarray(im);rgb=original.astype(np.float32);r,g,b=rgb.transpose(2,0,1);q=np.minimum(r,b)-g
 core=(q>190)&(g<45)&(np.minimum(r,b)>210);y,x=np.indices(q.shape);assert not core[745:].any()
 key=np.median(rgb[core],axis=0);dist=distance_transform_edt(~core)
 eligible=((dist<=5)|((x>=48)&(x<=60)&(y>=490)&(y<=530)&(dist<=6)&(q>80)))&(q>10)&(y<745)&~core
 protected=~(eligible|core);_,ind=distance_transform_edt(~protected,return_indices=True)
 f=rgb[ind[0],ind[1]];d=f-key
 proj=np.sum((rgb-key)*d,axis=2)/np.maximum(np.sum(d*d,axis=2),1)
 alpha=np.ones(q.shape,np.float32);alpha[core]=0;alpha[eligible]=np.clip(proj[eligible],0,1)
 A=np.rint(alpha*255).astype(np.uint8);alpha=A.astype(np.float32)/255;partial=(A>0)&(A<255)
 c=rgb.copy();c[partial]=np.clip((rgb[partial]-(1-alpha[partial,None])*key)/alpha[partial,None],0,255)
 c[A==0]=0;v1=np.dstack((np.rint(c).astype(np.uint8),A));q1=np.minimum(v1[:,:,0].astype(int),v1[:,:,2].astype(int))-v1[:,:,1].astype(int)
 # Bound recovered partial-edge colors to the nearby genuine surface; no global recoloring of copper.
 c[partial]=np.clip(c[partial],np.maximum(f[partial]-32,0),np.minimum(f[partial]+32,255))
 fix=eligible&(A>0);spill=np.maximum(np.minimum(c[:,:,0],c[:,:,2])-c[:,:,1]-12,0)
 c[:,:,0][fix]-=spill[fix];c[:,:,2][fix]-=spill[fix];c[A==0]=0
 v2=np.dstack((np.rint(np.clip(c,0,255)).astype(np.uint8),A));q2=np.minimum(v2[:,:,0].astype(int),v2[:,:,2].astype(int))-v2[:,:,1].astype(int)
 assert np.array_equal(v2[:,:,:3][protected],original[protected]) and np.all(A[protected]==255)
 assert np.all(A[745:]==255) and np.all(v2[A==0]==0)
 out=a.out;out.mkdir(parents=True,exist_ok=True)
 Image.fromarray(v2,'RGBA').save(out/'foreground-pilot.png',compress_level=9);Image.fromarray(A).save(out/'alpha-pilot.png',compress_level=9)
 def composite(rgba,color):return Image.alpha_composite(Image.new('RGBA',im.size,color+(255,)),Image.fromarray(rgba,'RGBA')).convert('RGB')
 night=(16,26,51);day=(157,193,221)
 hard=np.dstack((original,np.where(q>=80,0,255).astype(np.uint8)))
 dayim=composite(v2,day);nightim=composite(v2,night)
 dayim.save(out/'day-composite.png',compress_level=9);nightim.save(out/'night-composite.png',compress_level=9)
 cols=[im,composite(hard,night),composite(v1,night),nightim];crops=[('cupola',(650,195,750,330)),('left eave',(20,310,220,510)),('right pavilion',(1310,365,1650,475))]
 cw=345;hh=32+sum(round((b[3]-b[1])*min(1.7,(cw-10)/(b[2]-b[0])))+30 for _,b in crops);sheet=Image.new('RGB',(cw*4,hh),(244,244,244));d=ImageDraw.Draw(sheet)
 for i,title in enumerate(['RGB original','Hard key','Soft matte v1','Bounded matte v2']):d.text((cw*i+5,10),title,fill=(10,10,10))
 yy=32
 for name,box in crops:
  d.text((5,yy+4),name,fill=(10,10,10));w,h=box[2]-box[0],box[3]-box[1];scale=min(1.7,(cw-10)/w)
  for i,img in enumerate(cols):sheet.paste(img.crop(box).resize((round(w*scale),round(h*scale)),Image.Resampling.NEAREST),(i*cw+5,yy+24))
  yy+=round(h*scale)+30
 sheet.save(out/'detail-comparison.jpg',quality=95,subsampling=0)
 with Image.open(out/'foreground-pilot.png') as f0:assert np.array_equal(np.array(f0),v2)
 with Image.open(out/'alpha-pilot.png') as f0:assert np.array_equal(np.array(f0),A)
 report={'source_sha256':SHA,'source_bytes':len(raw),'dimensions':list(im.size),'source_matches_zip':True,'key_rgb':key.tolist(),'sky_core_pixels':int(core.sum()),'transparent_pixels':int((A==0).sum()),'partial_alpha_pixels':int(partial.sum()),'protected_pixels_unchanged':int(protected.sum()),'ground_below_y745_opaque':bool(np.all(A[745:]==255)),'strong_magenta_visible_v1':int(((q1>80)&(A>0)).sum()),'strong_magenta_visible_v2':int(((q2>80)&(A>0)).sum()),'changed_rgb_pixels_v1_to_v2':int(np.any(v1[:,:,:3]!=v2[:,:,:3],axis=2).sum()),'alpha_unchanged_v1_to_v2':bool(np.array_equal(v1[:,:,3],v2[:,:,3])),'production_ready':False,'files':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(out.iterdir()) if p.suffix in ('.png','.jpg')}}
 (out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
