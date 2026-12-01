import hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,label
src,out=Path(sys.argv[1]),Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
b=src.read_bytes();assert hashlib.sha256(b).hexdigest()=='c31d3e3ad7c89638da912d5a6151fb6d3b1bd57b1cde76817e77a2fac5f1cb5c'
im=Image.open(src);assert im.mode=='RGB' and im.size==(1672,941)
p=np.asarray(im).astype(np.float32);h,w=p.shape[:2];key=np.median(p[:10,0:300],axis=(0,1));d=np.linalg.norm(p-key,axis=2)
ex=np.minimum(p[:,:,0],p[:,:,2])-p[:,:,1];core=(d<22)&(ex>180);hard=(ex>100)&(d<160)
# Preserve glazed facade interior and solid pavement; only change chroma-bearing pixels elsewhere.
protect=np.zeros((h,w),bool);protect[867:]=True;protect[350:812,960:1085]=True
core&=~protect;hard&=~protect
cont=(ex>18)&(d<340)&~protect;solid=((ex<=12)&(d>90))|protect
_,idx=distance_transform_edt(~solid,return_indices=True);f=p[idx[0],idx[1]]
fe=np.minimum(f[:,:,0],f[:,:,2])-f[:,:,1];ke=min(key[0],key[2])-key[1]
a=np.ones((h,w),np.float32);a[cont]=np.clip((ke-ex[cont])/np.maximum(ke-fe[cont],1),0,1);a[core]=0
alpha=np.rint(a*255).astype(np.uint8);rgb=p.copy();edge=cont&(alpha>0)&(alpha<255)
rec=np.clip((p[edge]-(1-a[edge,None])*key)/np.maximum(a[edge,None],1/255),0,255);bad=(np.minimum(rec[:,0],rec[:,2])-rec[:,1])>18;rec[bad]=f[edge][bad];rgb[edge]=rec;rgb[alpha==0]=0;rgb=np.rint(rgb).astype(np.uint8);rgba=np.dstack((rgb,alpha))
hard_rgba=np.dstack((p.astype(np.uint8),np.where(hard,0,255).astype(np.uint8)))
Image.fromarray(rgba).save(out/'foreground-pilot.png',optimize=True);Image.fromarray(alpha).save(out/'alpha-pilot.png',optimize=True)
for name,color in [('day',(160,196,226)),('night',(16,28,49))]:
 bg=Image.new('RGBA',(w,h),color+(255,));Image.alpha_composite(bg,Image.fromarray(rgba)).convert('RGB').save(out/(name+'-composite.png'),optimize=True)
# Same native scene and fixed crop, no new geometry. Compare thin rail and skybridge edges.
box=(435,405,965,635);ww,hh=box[2]-box[0],box[3]-box[1];sheet=Image.new('RGB',(ww*2,hh+30),'white');draw=ImageDraw.Draw(sheet)
for i,(title,z) in enumerate([('Hard key',hard_rgba),('Soft chroma matte',rgba)]):
 c=Image.alpha_composite(Image.new('RGBA',(w,h),(160,196,226,255)),Image.fromarray(z)).crop(box).convert('RGB');draw.text((i*ww+8,8),title,fill='black');sheet.paste(c,(i*ww,30))
sheet.save(out/'comparison.png',optimize=True)
comp,n=label(core);counts=np.bincount(comp.ravel());holes=int(np.sum(counts[1:]>=8)-1)
strong=lambda z: int(np.sum((z[:,:,3]>0)&(np.minimum(z[:,:,0].astype(int),z[:,:,2].astype(int))-z[:,:,1].astype(int)>40)))
m={'source_sha256':hashlib.sha256(b).hexdigest(),'source_bytes':len(b),'dimensions':[w,h],'key_rgb':key.tolist(),'sky_core_pixels':int(core.sum()),'separate_core_components_ge8_excluding_largest':holes,'transparent_pixels':int((alpha==0).sum()),'partial_alpha_pixels':int(((alpha>0)&(alpha<255)).sum()),'hard_key_removed_but_soft_nonzero':int((hard&(alpha>0)).sum()),'protected_pixels':int(protect.sum()),'protected_unchanged':bool(np.all(alpha[protect]==255) and np.all(rgb[protect]==p[protect])),'opaque_unchanged_pixels':int(((alpha==255)&np.all(rgb==p,axis=2)).sum()),'strong_magenta_hard':strong(hard_rgba),'strong_magenta_soft':strong(rgba),'production_ready':False,'files':{x.name:{'bytes':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()} for x in sorted(out.glob('*.png'))}}
for x in out.glob('*.png'):
 with Image.open(x) as q:q.verify()
(out/'metrics.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m))
