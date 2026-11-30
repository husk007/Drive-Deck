#!/usr/bin/env python3
"""Source-specific RGB chroma pilot; not production BASE or artistic correction."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, label
SOURCE='bf5db20f651c264c3db5c39fe08313b6df9d03f1eb8b76e62cdb709edef8b64c'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('out',type=Path); args=p.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
 assert sha(args.source)==SOURCE, 'source hash mismatch'
 im=Image.open(args.source); assert im.mode=='RGB' and im.size==(1672,941)
 a=np.asarray(im).astype(np.float32); r,g,b=a.transpose(2,0,1); q=np.minimum(r,b)-g
 sky=(q>=200)&(g<=34)&(np.minimum(r,b)>=215)
 dist_s=distance_transform_edt(~sky)
 # Work only in a narrow neighborhood of observed chroma, protecting all other material.
 yy,xx=np.indices(q.shape)
 fence=(xx>=1510)&(yy>=690)&(yy<720)
 eligible=((dist_s<=4)|fence)&(q>12)
 fg=~eligible & ~sky
 dist_f,inds=distance_transform_edt(~fg,return_indices=True)
 nearest=a[inds[0],inds[1]]
 K=np.median(a[sky & (dist_f>8)],axis=0).astype(np.float32)
 direction=nearest-K
 alpha=np.ones(q.shape,np.float32); alpha[sky]=0
 edge=eligible & ~sky
 proj=np.sum((a-K)*direction,axis=2)/np.maximum(np.sum(direction*direction,axis=2),1)
 alpha[edge]=np.clip(proj[edge],0,1)
 # Narrow ironwork gaps have no pure-key core; constrain coverage by chroma.
 fe=edge & fence
 alpha[fe]=np.minimum(alpha[fe],np.clip(1-q[fe]/249,0,1))
 # The small residual at the core boundary is handled by the same color model;
 # low alpha below 1/255 is physically absent.
 alpha[alpha<1/255]=0; alpha[alpha>254/255]=1
 out=a.copy(); m=(alpha>0)&(alpha<1)
 out[m]=np.clip((a[m]-(1-alpha[m,None])*K)/alpha[m,None],0,255)
 # Suppress only residual magenta in the modified edge, not colored facade detail.
 residual=np.maximum(0,np.minimum(out[:,:,0],out[:,:,2])-out[:,:,1]-12)
 despill=eligible & (alpha>0)
 out[:,:,0][despill]-=residual[despill]; out[:,:,2][despill]-=residual[despill]
 out[alpha==0]=0
 rgba=np.dstack((np.rint(out).astype(np.uint8),np.rint(alpha*255).astype(np.uint8)))
 hard=np.dstack((np.asarray(im),np.where(q>=80,0,255).astype(np.uint8)))
 # A hard-mask comparator is diagnostic only; not a prior approved version.
 I=Image.fromarray(rgba,'RGBA'); H=Image.fromarray(hard,'RGBA')
 I.save(args.out/'foreground-pilot.png',compress_level=9)
 Image.fromarray(rgba[:,:,3],'L').save(args.out/'alpha-pilot.png',compress_level=9)
 for name,col in [('day',(157,193,221)),('night',(16,26,51))]:
  bg=Image.new('RGBA',im.size,col+(255,)); Image.alpha_composite(bg,I).convert('RGB').save(args.out/(name+'-composite.png'),compress_level=9)
 # Compare original, hard mask and proposed matte at native crop scale.
 crops=[(1120,8,1190,115),(410,120,565,235),(1090,305,1230,450),(390,590,610,705),(1510,660,1672,755)]
 labels=['Cross','Sword','Tower apertures','Inner arch','Fence finials']
 rows=[]
 for box,title in zip(crops,labels):
  views=[im.crop(box),Image.alpha_composite(Image.new('RGBA',im.size,(16,26,51,255)),H).convert('RGB').crop(box),Image.open(args.out/'night-composite.png').crop(box)]
  cw,ch=views[0].size; row=Image.new('RGB',(3*440, ch*2+30),(242,242,242)); d=ImageDraw.Draw(row); d.text((5,5),title,fill=(10,10,10))
  for i,v in enumerate(views): row.paste(v.resize((cw*2,ch*2),Image.Resampling.NEAREST),(i*440,30))
  rows.append(row)
 sheet=Image.new('RGB',(1320,40+sum(x.height for x in rows)),(242,242,242)); d=ImageDraw.Draw(sheet)
 for i,s in enumerate(['RGB original','Hard key (diagnostic)','Soft matte pilot']):d.text((i*440+5,10),s,fill=(10,10,10))
 y=40
 for row in rows:sheet.paste(row,(0,y));y+=row.height
 sheet.save(args.out/'detail-comparison.jpg',quality=95,subsampling=0)
 opaque=rgba[:,:,3]==255; protected=~eligible & ~sky
 assert np.array_equal(rgba[:,:,:3][protected],np.asarray(im)[protected]) and np.all(opaque[protected])
 assert np.all(rgba[:,:,3][sky]==0)
 labels_s,n=label(sky); main_label=labels_s[0,0] or labels_s[100,100]; counts=np.bincount(labels_s.ravel()); holes=[int(c) for i,c in enumerate(counts) if i not in (0,main_label) and c>=8]
 q2=np.minimum(rgba[:,:,0].astype(int),rgba[:,:,2].astype(int))-rgba[:,:,1].astype(int)
 report={'source_sha256':SOURCE,'source_bytes':args.source.stat().st_size,'dimensions':list(im.size),'key_rgb':K.tolist(),'sky_core_pixels':int(sky.sum()),'transparent_pixels':int((rgba[:,:,3]==0).sum()),'partial_alpha_pixels':int(((rgba[:,:,3]>0)&(rgba[:,:,3]<255)).sum()),'protected_pixels_unchanged':int(protected.sum()),'separate_chroma_components_ge_8px':len(holes),'largest_separate_chroma_components':sorted(holes,reverse=True)[:12],'strong_magenta_in_partial_edges_before':int(((q>80)&(rgba[:,:,3]>0)&(rgba[:,:,3]<255)).sum()),'strong_magenta_in_partial_edges_after':int(((q2>80)&(rgba[:,:,3]>0)&(rgba[:,:,3]<255)).sum()),'strong_magenta_visible_before':int(((q>80)&(rgba[:,:,3]>0)).sum()),'strong_magenta_visible_after':int(((q2>80)&(rgba[:,:,3]>0)).sum()),'production_ready':False,'files':{x.name:{'bytes':x.stat().st_size,'sha256':sha(x)} for x in sorted(args.out.iterdir()) if x.suffix in ('.png','.jpg')}}
 (args.out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
