#!/usr/bin/env python3
"""Candidate-only, source-pinned distant shore. Does not promote production assets."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_propagation, median_filter
SOURCE='37340b9074bb803f8a601ad5735fd52139dee4d3a9dc1d3d93313a6f6715b99a'
GROUND='b234feabddfcba61387ef27ce1afcb15635537e54b168405b3de6c08d213f539'
WATER='24524e60d328b24f2e38fe9777bfd9bd53a2c5b6618120fcf9e75ce3fd025940'
DAY='6502ea8ede21a2fd9f6a05e0bc5744974fb3197e495419d3b39686fe929f54fb'
NIGHT='3f54c8181f3e1b6d8601b97f747c1a4de0d58242110bd6f59bc21bc0ba695921'
GUIDE=[(700,425),(720,426),(740,426),(760,426),(780,427),(800,428),(820,429),(840,431),(850,432),(860,435),(865,436),(870,437)]
ROI=(680,410,900,450)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def layer(rgb,alpha,domain):
 ar=np.zeros((*alpha.shape,4),np.uint8);ar[domain,:3]=rgb[domain];ar[domain,3]=alpha[domain];return Image.fromarray(ar,'RGBA')
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 assert sha(a.source)==SOURCE
 for n,h in [('ground-candidate.png',GROUND),('water-candidate.png',WATER),('day-composite.png',DAY),('night-composite.png',NIGHT)]:assert sha(a.prior/n)==h,n
 rgb=np.array(Image.open(a.source));assert rgb.shape==(941,1672,3)
 r,g,b=rgb.astype(np.int16).transpose(2,0,1);key=(r>160)&(b>150)&(g<80)&(r-g>100)&(b-g>100);seed=np.zeros_like(key);seed[0]=key[0];sky=binary_propagation(seed,mask=key)
 old_g=np.array(Image.open(a.prior/'ground-candidate.png'));old_w=np.array(Image.open(a.prior/'water-candidate.png'));assert not np.any((old_g[:,:,3]>0)&(old_w[:,:,3]>0))
 before=np.array(Image.alpha_composite(Image.fromarray(old_g),Image.fromarray(old_w)));alpha=before[:,:,3].copy();colors=before[:,:,:3].copy();water=old_w[:,:,3]>0
 old_water=water.copy();m=np.zeros_like(water);owner_edit=np.zeros_like(water);restored=0
 xs=np.arange(680,900);trace=np.array([np.flatnonzero(sky[:450,x])[-1] for x in xs]);assert np.all((trace>=413)&(trace<=424))
 # Local chroma background and source donors along the observed silhouette.
 bg=np.array([np.median(rgb[t-5:t-2,x],axis=0) for x,t in zip(xs,trace)])
 fg=[]
 for x,t in zip(xs,trace):
  if x<705: donor=np.median(rgb[422:424,710:721],axis=(0,1)) if x>=688 else np.median(rgb[426:429,675:688],axis=(0,1))
  else: donor=rgb[min(t+2,423),x].astype(float)
  fg.append(donor)
 fg=median_filter(np.array(fg),size=(9,1));bg=median_filter(bg,size=(7,1))
 for i,(x,t) in enumerate(zip(xs,trace)):
  for y in range(t-1,t+3):
   c=rgb[y,x].astype(float);v=fg[i]-bg[i];al=np.clip(np.dot(c-bg[i],v)/max(np.dot(v,v),1),0,1);err=np.sqrt(np.mean((bg[i]+al*v-c)**2))
   pink=int(r[y,x])-int(g[y,x])>8 and int(b[y,x])-int(g[y,x])>12
   if not pink or err>33 or al<.065 or al>.995:continue
   old_a=alpha[y,x];new_a=int(round(al*255));raw=np.clip((c-(1-al)*bg[i])/max(al,.15),0,255);blend=np.clip((al-.4)/.55,0,1);col=fg[i]*(1-blend)+raw*blend
   # Water and distant forest use different color caps; no added land beyond the observed tip.
   col[0]=min(col[0],col[1]+(18 if x<688 else 3));col[2]=min(col[2],col[1]+(43 if x<688 else max(12,fg[i,2]-fg[i,1]+3)))
   alpha[y,x]=new_a;colors[y,x]=np.rint(col).astype(np.uint8);water[y,x]=x<688;m[y,x]=True;restored+=int(old_a==0 and new_a>0)
 # Conservatively remove forest/sand pixels incorrectly owned by old straight water mask.
 # Guide follows lower edge of the visible dry shore; leave ambiguous foam to next pass.
 for x in range(700,871):
  y_end=int(np.floor(np.interp(x,*zip(*GUIDE))))
  for y in range(424,y_end):
   if water[y,x]:water[y,x]=False;owner_edit[y,x]=True
 land=(alpha>0)&~water;water&=alpha>0
 ground=layer(colors,alpha,land);water_im=layer(colors,alpha,water);after=Image.alpha_composite(ground,water_im);after_np=np.array(after)
 union=m|owner_edit;assert not np.any(land&water);assert np.array_equal(after_np[~union],before[~union]);assert np.array_equal(after_np[owner_edit&~m],before[owner_edit&~m]);assert np.array_equal(after_np[:,:,3],alpha)
 a.out.mkdir(parents=True,exist_ok=True)
 files={'ground-candidate.png':ground,'water-candidate.png':water_im,'opacity.png':Image.fromarray(alpha),'matte-edit.png':Image.fromarray(m),'ownership-edit.png':Image.fromarray(owner_edit)}
 metrics={'source_sha256':SOURCE,'prior_ground_sha256':GROUND,'prior_water_sha256':WATER,'roi':ROI,'guide':GUIDE,'matte_pixels':int(m.sum()),'restored_pixels':restored,'role_only_pixels':int((owner_edit&~m).sum()),'water_removed':int((old_water&~water).sum()),'water_added':int((water&~old_water).sum()),'alpha_changed':int(np.count_nonzero(alpha!=before[:,:,3])),'rgb_changed':int(np.count_nonzero(np.any(after_np[:,:,:3]!=before[:,:,:3],axis=2))),'outside_changes':0,'overlap_pixels':int((land&water).sum()),'composites':{}}
 region=np.zeros_like(m);region[ROI[1]:ROI[3],ROI[0]:ROI[2]]=True
 for name,col in [('day',(157,190,214,255)),('night',(16,27,51,255))]:
  old=Image.open(a.prior/(name+'-composite.png')).convert('RGBA');new=Image.alpha_composite(Image.new('RGBA',(1672,941),col),after);old_np=np.array(old);new_np=np.array(new);assert np.array_equal(old_np[~m],new_np[~m])
  def pink(ar):
   rr,gg,bb=ar[:,:,:3].astype(np.int16).transpose(2,0,1);return int(((rr-gg>25)&(bb-gg>25)&region).sum())
  metrics['composites'][name]={'magenta_before':pink(old_np),'magenta_after':pink(new_np),'outside_matte_changes':0};files[name+'-composite.png']=new
  crop=(660,405,925,448);size=(1325,215);panel=Image.new('RGBA',(size[0],size[1]*2));panel.paste(old.crop(crop).resize(size,Image.Resampling.NEAREST),(0,0));panel.paste(new.crop(crop).resize(size,Image.Resampling.NEAREST),(0,size[1]));files[name+'-before-after.png']=panel
 # Ownership comparison, actual source with changed area marked; not a runtime asset.
 overlay=rgb.copy();overlay[owner_edit]=(overlay[owner_edit].astype(np.int16)//2+np.array([120,15,0])).clip(0,255);overlay[m]=(overlay[m].astype(np.int16)//2+np.array([0,105,110])).clip(0,255);files['ownership-overlay.png']=Image.fromarray(overlay).crop((660,405,925,448)).resize((1325,215),Image.Resampling.NEAREST)
 for n,im in files.items():
  path=a.out/n;im.save(path,compress_level=9);assert np.array_equal(np.array(Image.open(path)),np.array(im))
 metrics['outputs']=[{'file':n,'sha256':sha(a.out/n),'bytes':(a.out/n).stat().st_size} for n in files];(a.out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');print(json.dumps(metrics,indent=2))
if __name__=='__main__':main()
