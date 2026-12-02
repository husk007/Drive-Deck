import hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,label

src,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='a2b81b9fe15e96a4ffb71d234981b2e699fa474d75f11213a831ffa63478fd7e'
im=Image.open(src);assert im.mode=='RGB' and im.size==(1672,941)
u=np.asarray(im);a=u.astype(np.float32);r,g,b=a.transpose(2,0,1);q=np.minimum(r,b)-g
y,x=np.indices(q.shape);core=(q>190)&(g<40)&(np.minimum(r,b)>210)
assert not core[790:].any()
K=np.median(a[core],axis=0);dist=distance_transform_edt(~core)
fence=(y>=750)&(y<790)&(x>=500)&(x<810)
bell=(x>=395)&(x<470)&(y>=540)&(y<690)
eligible=((dist<=4)|fence|(q>65)|(bell&(q>35)))&(q>12)&(y<790)
protected=~(eligible|core)
_,inds=distance_transform_edt(~protected,return_indices=True)
F=a[inds[0],inds[1]];d=F-K
proj=np.sum((a-K)*d,axis=2)/np.maximum(np.sum(d*d,axis=2),1)
alpha=np.ones(q.shape,np.float32);alpha[core]=0
edge=eligible&~core;alpha[edge]=np.clip(proj[edge],0,1)
fine=edge&(fence|(q>65)|bell);alpha[fine]=np.minimum(alpha[fine],np.clip(1-q[fine]/248,0,1))
A=np.rint(alpha*255).astype(np.uint8);alpha=A.astype(np.float32)/255
rgb=a.copy();m=(A>0)&(A<255);rgb[m]=np.clip((a[m]-(1-alpha[m,None])*K)/alpha[m,None],0,255)
q1=np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1]
# Cap residual key colour only on eligible edge pixels; clip after subtraction.
res=np.maximum(q1-12,0);mask=eligible&(A>0);rgb[:,:,0][mask]-=res[mask];rgb[:,:,2][mask]-=res[mask]
# Local correction of green contamination on the neutral metal cross, spires and lamp.
metal=((x>=890)&(x<950)&(y<125))|((x>=1300)&(x<1360)&(y<145))|((x>=670)&(x<720)&(y>=565)&(y<750))
metal_edge=metal&eligible&(A>0)&(A<255)&(dist<=4)
green=np.maximum(rgb[:,:,1]-np.maximum(rgb[:,:,0],rgb[:,:,2])-5,0)
rgb[:,:,1][metal_edge]-=green[metal_edge]
rgb=np.clip(rgb,0,255);rgb[A==0]=0;rgba=np.dstack((np.rint(rgb).astype(np.uint8),A));fg=Image.fromarray(rgba,'RGBA')
assert np.array_equal(rgba[:,:,:3][protected],u[protected]) and np.all(A[protected]==255)
assert np.all(A[790:]==255) and np.all(rgba[A==0]==0)
# Two repaired lower lancets are solid facade, not sky; preserve their original pixels.
for l,t,r,b in [(850,465,937,580),(1290,475,1370,590)]:
 assert np.array_equal(rgba[t:b,l:r,:3],u[t:b,l:r]) and np.all(A[t:b,l:r]==255)
fg.save(out/'foreground-pilot.png',compress_level=9);Image.fromarray(A).save(out/'alpha-pilot.png',compress_level=9)
for name,col in [('day',(157,193,221)),('night',(16,26,51))]:
 Image.alpha_composite(Image.new('RGBA',im.size,col+(255,)),fg).convert('RGB').save(out/(name+'-composite.png'),compress_level=9)
hard=Image.fromarray(np.dstack((u,np.where(q>=80,0,255).astype(np.uint8))),'RGBA')
hard=Image.alpha_composite(Image.new('RGBA',im.size,(16,26,51,255)),hard).convert('RGB');night=Image.open(out/'night-composite.png')
crops=[((890,15,950,125),'Clock tower cross'),((395,540,470,690),'Belfry bell'),((670,565,720,660),'Street lamp'),((505,740,805,825),'Fence and lawn'),((850,465,937,580),'Left repaired lancet'),((1290,475,1370,590),'Right repaired lancet')]
sheet=Image.new('RGB',(960,40+sum((b[3]-b[1])*2+30 for b,_ in crops)),(240,240,240));draw=ImageDraw.Draw(sheet)
for i,t in enumerate(('Original','Hard key','Soft matte + despill')):draw.text((320*i+5,10),t,fill=(0,0,0))
y0=40
for box,title in crops:
 draw.text((5,y0+5),title,fill=(0,0,0));w,h=box[2]-box[0],box[3]-box[1];scale=min(2,310/w)
 for i,v in enumerate((im,hard,night)):sheet.paste(v.crop(box).resize((round(w*scale),round(h*scale)),Image.Resampling.NEAREST),(320*i,y0+30))
 y0+=2*h+30
sheet.save(out/'detail-comparison.png',compress_level=9)
q2=np.minimum(rgba[:,:,0].astype(int),rgba[:,:,2].astype(int))-rgba[:,:,1].astype(int)
l,n=label(core);cc=np.bincount(l.ravel());holes=sorted([int(c) for i,c in enumerate(cc) if i not in (0,l[0,0]) and c>=8],reverse=True)
assert np.array_equal(np.array(Image.open(out/'alpha-pilot.png')),np.array(Image.open(out/'foreground-pilot.png'))[:,:,3])
report={'source_sha256':sha(src),'source_bytes':src.stat().st_size,'dimensions':list(im.size),'key_rgb':K.tolist(),'sky_core_pixels':int(core.sum()),'transparent_pixels':int((A==0).sum()),'partial_alpha_pixels':int(m.sum()),'protected_pixels_unchanged':int(protected.sum()),'ground_below_y790_opaque':bool(np.all(A[790:]==255)),'repaired_lancets_unchanged':True,'separate_chroma_components_ge_8px':holes,'green_edge_corrected_pixels':int((metal_edge&(green>0)).sum()),'strong_magenta_visible_before_despill':int(((q1>80)&(A>0)).sum()),'strong_magenta_visible_after_despill':int(((q2>80)&(A>0)).sum()),'production_ready':False,'files':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(out.iterdir()) if p.suffix=='.png'}}
# Hard key q>=80 eliminates strong magenta by definition, but may leave tinted fringe. Measure q>35 among its opaque pixels.
report['moderate_magenta_hard']=int(((q>35)&(q<80)).sum());report['moderate_magenta_soft']=int(((q2>35)&(A>0)).sum())
(out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
