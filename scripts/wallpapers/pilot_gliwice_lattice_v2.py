import hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,label
src,out=Path(sys.argv[1]),Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
b=src.read_bytes();assert hashlib.sha256(b).hexdigest()=='06ed53711bc958fb219f781c62186acd1824846486326894e39eca3c98c79e0f'
im=Image.open(src);assert im.mode=='RGB' and im.size==(1672,941)
p=np.asarray(im).astype(np.float32);h,w=p.shape[:2];key=np.median(p[:10],axis=(0,1));d=np.linalg.norm(p-key,axis=2)
ex=np.minimum(p[:,:,0],p[:,:,2])-p[:,:,1];core=(d<22)&(ex>180);core[880:]=False
hard=(ex>100)&(d<160);hard[880:]=False
# All chroma-contaminated pixels, including enclosed holes without a pure key core.
# Limit to source-specific above-ground band, preserve original non-key pixels.
contaminated=(ex>18)&(d<340);contaminated[880:]=False
solid=(ex<=12)&(d>90);solid[880:]=True
_,idx=distance_transform_edt(~solid,return_indices=True);f=p[idx[0],idx[1]]
fe=np.minimum(f[:,:,0],f[:,:,2])-f[:,:,1];ke=min(key[0],key[2])-key[1]
a=np.ones((h,w),np.float32);a[contaminated]=np.clip((ke-ex[contaminated])/np.maximum(ke-fe[contaminated],1),0,1);a[core]=0
# A conservative nearest clean color is used in partial coverage, not invented opaque timber.
aa=np.rint(a*255).astype(np.uint8);rgb=p.copy();edge=contaminated&(aa>0)&(aa<255)
rec=(p[edge]-(1-a[edge,None])*key)/np.maximum(a[edge,None],1/255)
rec=np.clip(rec,0,255);re=np.minimum(rec[:,0],rec[:,2])-rec[:,1];bad=re>18;rec[bad]=f[edge][bad]
rgb[edge]=rec;rgb[aa==0]=0;rgb=np.rint(rgb).astype(np.uint8);rgba=np.dstack((rgb,aa))
Image.fromarray(rgba).save(out/'foreground-pilot.png');Image.fromarray(aa).save(out/'alpha-pilot.png')
hard_rgba=np.dstack((p.astype(np.uint8),np.where(hard,0,255).astype(np.uint8)))
for name,color in [('day',(160,196,226)),('night',(16,28,49))]:
 bg=Image.new('RGBA',(w,h),color+(255,));Image.alpha_composite(bg,Image.fromarray(rgba)).convert('RGB').save(out/(name+'-composite.png'))
box=(480,60,575,470);contact=Image.new('RGB',(380,850),'white');draw=ImageDraw.Draw(contact)
for i,(title,z) in enumerate([('Hard key',hard_rgba),('Chroma matte',rgba)]):
 c=Image.alpha_composite(Image.new('RGBA',(w,h),(160,196,226,255)),Image.fromarray(z)).crop(box).convert('RGB').resize((190,820));draw.text((i*190+8,8),title,fill='black');contact.paste(c,(i*190,30))
contact.save(out/'comparison.png');comp,n=label(core);counts=np.bincount(comp.ravel());holes=int(np.sum(counts[1:]>=8)-1)
strong=int(np.sum((aa>0)&(np.minimum(rgb[:,:,0].astype(int),rgb[:,:,2].astype(int))-rgb[:,:,1].astype(int)>40)))
m={'source_sha256':hashlib.sha256(b).hexdigest(),'source_bytes':len(b),'dimensions':[w,h],'key_rgb':key.tolist(),'sky_core_pixels':int(core.sum()),'separate_core_components_ge8_excluding_largest':holes,'transparent_pixels':int((aa==0).sum()),'partial_alpha_pixels':int(((aa>0)&(aa<255)).sum()),'hard_key_removed_but_soft_nonzero':int((hard&(aa>0)).sum()),'protected_pixels_unchanged':int(((aa==255)&np.all(rgb==p,axis=2)).sum()),'bottom_61_rows_opaque_unchanged':bool(np.all(aa[880:]==255) and np.all(rgb[880:]==p[880:])),'strong_magenta_visible':strong,'production_ready':False,'files':{x.name:{'bytes':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()} for x in sorted(out.glob('*.png'))}}
(out/'metrics.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m))
