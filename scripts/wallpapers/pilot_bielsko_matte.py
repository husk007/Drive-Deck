#!/usr/bin/env python3
"""Reproducible Bielsko RGB matte fixture; not a production BASE."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, label
SOURCE='3da1c4292a7f05182c9da722113771c3afeaabaadac88dbfdbccd7202f962830'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('out',type=Path); args=p.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
 assert sha(args.source)==SOURCE
 im=Image.open(args.source); assert im.mode=='RGB' and im.size==(1672,941)
 a=np.asarray(im).astype(np.float32); r,g,b=a.transpose(2,0,1); q=np.minimum(r,b)-g
 yy,xx=np.indices(q.shape)
 upper=(xx>=1315)&(xx<=1350)&(yy>=190)&(yy<=214)
 sky=((q>=200)&(g<=34)&(np.minimum(r,b)>=215))|(upper&(q>=150)&(g<=55))
 ds=distance_transform_edt(~sky)
 # Only observed roof railings and tower gallery, not windows/plantings.
 detail=((yy>=292)&(yy<=390)&(xx>=430)&(xx<=1075))|((yy>=280)&(yy<=390)&(xx>=1210)&(xx<=1450))|upper
 eligible=((ds<=4)|detail)&(q>12)
 fg=~eligible & ~sky
 df,inds=distance_transform_edt(~fg,return_indices=True); nearest=a[inds[0],inds[1]]
 K=np.median(a[sky & (df>8)],axis=0).astype(np.float32)
 direction=nearest-K; edge=eligible & ~sky
 proj=np.sum((a-K)*direction,axis=2)/np.maximum(np.sum(direction*direction,axis=2),1)
 alpha=np.ones(q.shape,np.float32); alpha[sky]=0; alpha[edge]=np.clip(proj[edge],0,1)
 fe=edge & detail; alpha[fe]=np.minimum(alpha[fe],np.clip(1-q[fe]/max(1,float(min(K[0],K[2])-K[1])),0,1))
 alpha[alpha<1/255]=0; alpha[alpha>254/255]=1
 out=a.copy(); m=(alpha>0)&(alpha<1)
 out[m]=np.clip((a[m]-(1-alpha[m,None])*K)/alpha[m,None],0,255)
 # Limit residual key only in modified edge; preserve original opaque interior.
 residual=np.maximum(0,np.minimum(out[:,:,0],out[:,:,2])-out[:,:,1]-12)
 despill=eligible & (alpha>0); out[:,:,0][despill]-=residual[despill]; out[:,:,2][despill]-=residual[despill]
 out[alpha==0]=0
 rgba=np.dstack((np.rint(out).astype(np.uint8),np.rint(alpha*255).astype(np.uint8)))
 hard=np.dstack((np.asarray(im),np.where(q>=80,0,255).astype(np.uint8)))
 I=Image.fromarray(rgba,'RGBA'); H=Image.fromarray(hard,'RGBA')
 I.save(args.out/'foreground-pilot.png',compress_level=9)
 Image.fromarray(rgba[:,:,3],'L').save(args.out/'alpha-pilot.png',compress_level=9)
 for name,col in [('day',(157,193,221)),('night',(16,26,51))]:
  bg=Image.new('RGBA',im.size,col+(255,)); Image.alpha_composite(bg,I).convert('RGB').save(args.out/(name+'-composite.png'),compress_level=9)
 crops=[(1300,12,1365,118),(1300,170,1365,230),(1220,278,1450,392),(440,295,690,400),(760,285,1075,400)]
 labels=['Finial','Upper lantern','Tower gallery','Left roof railing','Central roof railing']
 rows=[]; night=Image.open(args.out/'night-composite.png'); hc=Image.alpha_composite(Image.new('RGBA',im.size,(16,26,51,255)),H).convert('RGB')
 for box,title in zip(crops,labels):
  views=[im.crop(box),hc.crop(box),night.crop(box)]; cw,ch=views[0].size
  row=Image.new('RGB',(3*650,ch*2+30),(242,242,242)); d=ImageDraw.Draw(row); d.text((5,5),title,fill=(10,10,10))
  for i,v in enumerate(views): row.paste(v.resize((cw*2,ch*2),Image.Resampling.NEAREST),(i*650,30))
  rows.append(row)
 sheet=Image.new('RGB',(1950,40+sum(x.height for x in rows)),(242,242,242)); d=ImageDraw.Draw(sheet)
 for i,s in enumerate(['RGB original','Hard key (diagnostic)','Soft matte pilot']):d.text((i*650+5,10),s,fill=(10,10,10))
 y=40
 for row in rows:sheet.paste(row,(0,y));y+=row.height
 sheet.save(args.out/'detail-comparison.jpg',quality=94,subsampling=0)
 opaque=rgba[:,:,3]==255; protected=~eligible & ~sky
 assert np.array_equal(rgba[:,:,:3][protected],np.asarray(im)[protected]) and np.all(opaque[protected])
 assert np.all(rgba[:,:,3][sky]==0)
 ls,n=label(sky); main_label=ls[0,0]; counts=np.bincount(ls.ravel()); holes=[int(c) for i,c in enumerate(counts) if i not in (0,main_label) and c>=8]
 q2=np.minimum(rgba[:,:,0].astype(int),rgba[:,:,2].astype(int))-rgba[:,:,1].astype(int)
 report={'source_sha256':SOURCE,'source_bytes':args.source.stat().st_size,'dimensions':list(im.size),'key_rgb':K.tolist(),'sky_core_pixels':int(sky.sum()),'transparent_pixels':int((rgba[:,:,3]==0).sum()),'partial_alpha_pixels':int(((rgba[:,:,3]>0)&(rgba[:,:,3]<255)).sum()),'protected_pixels_unchanged':int(protected.sum()),'separate_chroma_components_ge_8px':len(holes),'largest_separate_chroma_components':sorted(holes,reverse=True)[:12],'strong_magenta_in_visible_edge_before':int(((q>80)&(rgba[:,:,3]>0)).sum()),'strong_magenta_in_visible_edge_after':int(((q2>80)&(rgba[:,:,3]>0)).sum()),'production_ready':False,'files':{x.name:{'bytes':x.stat().st_size,'sha256':sha(x)} for x in sorted(args.out.iterdir()) if x.suffix in ('.png','.jpg')}}
 (args.out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
