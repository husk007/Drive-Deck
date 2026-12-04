#!/usr/bin/env python3
"""Candidate-only exact source forest-edge matte, preserving prior water replay."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_propagation, median_filter, distance_transform_edt
SOURCE='37340b9074bb803f8a601ad5735fd52139dee4d3a9dc1d3d93313a6f6715b99a'
FIXTURE='5050e3c341c428ef7eb5dfb96494ff0aeae71dd867c6378cd3ccd5fe49e1161b'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def layer(colors,opacity,domain):
 ar=np.zeros((941,1672,4),np.uint8);ar[domain,:3]=colors[domain];ar[domain,3]=opacity[domain];return Image.fromarray(ar,'RGBA')
def replay_prior(rgb,sky,oldwater):
 alpha=(~sky).astype(np.uint8)*255; rgb2=rgb.copy();water=oldwater.copy()
 for y in range(423,426):
  bg=np.median(rgb[419:423,:680,:],axis=0).astype(float);fg=np.median(rgb[426:429,:680,:],axis=0).astype(float)
  bg=median_filter(bg,size=(9,1));fg=median_filter(fg,size=(9,1));c=rgb[y,:680,:].astype(float);v=fg-bg
  al=np.clip(np.sum((c-bg)*v,axis=1)/np.maximum(np.sum(v*v,axis=1),1),0,1)
  col=np.clip((c-(1-al[:,None])*bg)/np.maximum(al[:,None],.15),0,255);blend=np.clip((al-.35)/.5,0,1)[:,None];col=fg*(1-blend)+col*blend
  al=np.rint(al*255).astype(np.uint8);alpha[y,:680]=al;rgb2[y,:680]=np.rint(col).astype(np.uint8);water[y,:680]=al>0
 return alpha,rgb2,water

def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('fixture',type=Path);p.add_argument('out',type=Path);p.add_argument('--restore-sky-edge',action='store_true');a=p.parse_args()
 assert sha(a.source)==SOURCE and sha(a.fixture)==FIXTURE
 rgb=np.array(Image.open(a.source));assert rgb.shape==(941,1672,3)
 r,g,b=rgb.astype(np.int16).transpose(2,0,1);key=(r>160)&(b>150)&(g<80)&(r-g>100)&(b-g>100);seed=np.zeros_like(key);seed[0]=key[0];sky=binary_propagation(seed,mask=key)
 oldwater=np.array(Image.open(a.fixture).convert('RGBA'))[:,:,3]==255
 alpha0,rgb0,water=replay_prior(rgb,sky,oldwater);alpha=alpha0.copy();colors=rgb0.copy()
 y,x=np.indices(sky.shape);region=(x>=900)&(y>=320)&(y<430)&~water
 d=distance_transform_edt(~sky);ds=distance_transform_edt(sky)
 # Limit correction to thin mixed chroma boundary of the actual forest silhouette.
 # Donors are opaque vegetation pixels nearby, not arbitrary shoreline or sand.
 core=(~sky)&(d>=3)&(b-g<8)&(r-g<45)&(g<115)&(y<445)&(x>=895)
 _,ix=distance_transform_edt(~core,return_indices=True)
 skycore=sky&(ds>=4);_,ib=distance_transform_edt(~skycore,return_indices=True)
 fg=rgb[ix[0],ix[1]].astype(float);bg=rgb[ib[0],ib[1]].astype(float);c=rgb.astype(float)
 v=fg-bg;proj=np.clip(((c-bg)*v).sum(2)/np.maximum((v*v).sum(2),1),0,1)
 predicted=bg+proj[:,:,None]*v;err=np.sqrt(((predicted-c)**2).mean(2))
 donor_dist=np.hypot(ix[0]-y,ix[1]-x)
 # Only pixels on visible side with clear blue/red contamination are altered.
 m=region&(~sky)&(d<=3)&(b-g>10)&(r-g>12)&(donor_dist<=9)&(err<32)&(proj<.98)
 restore=np.zeros_like(m)
 if a.restore_sky_edge:
  # Restore only partially visible edge pixels previously classified as sky.
  restore=region&sky&(ds<=1.5)&(proj>=.13)&(proj<=.55)&(donor_dist<=9)&(err<18)
 m|=restore
 # Prefer local opaque color at low alpha, unmix high alpha where stable.
 al=np.rint(proj[m]*255).astype(np.uint8);raw=np.clip((c[m]-(1-proj[m,None])*bg[m])/np.maximum(proj[m,None],.15),0,255)
 w=np.clip((proj[m]-.40)/.55,0,1)[:,None];new=np.rint(fg[m]*(1-w)+raw*w).astype(np.uint8)
 # Keep residual purple out of decontaminated pine RGB without modifying interior.
 new[:,2]=np.minimum(new[:,2],np.minimum(255,new[:,1].astype(int)+8));new[:,0]=np.minimum(new[:,0],np.minimum(255,new[:,1].astype(int)+45))
 colors[m]=new;alpha[m]=al
 assert np.array_equal(colors[~m],rgb0[~m]) and np.array_equal(alpha[~m],alpha0[~m]) and not np.any(water&m)
 land=(alpha>0)&~water;before=Image.alpha_composite(layer(rgb0,alpha0,(alpha0>0)&~water),layer(rgb0,alpha0,water));after=Image.alpha_composite(layer(colors,alpha,land),layer(colors,alpha,water))
 assert np.array_equal(np.array(after)[:,:,3],alpha)
 a.out.mkdir(parents=True,exist_ok=True)
 files={'forest-edit-mask.png':Image.fromarray(m),'ground-candidate.png':layer(colors,alpha,land),'water-candidate.png':layer(colors,alpha,water),'opacity.png':Image.fromarray(alpha)}
 metrics={'source_sha256':SOURCE,'prior_fixture_sha256':FIXTURE,'roi':[900,320,1672,430],'edited_pixels':int(m.sum()),'restored_sky_edge_pixels':int(restore.sum()),'alpha_changed':int(np.count_nonzero(alpha!=alpha0)),'rgb_changed':int(np.count_nonzero((colors!=rgb0).any(2))),'outside_changes':0,'water_changed_pixels':0,'overlap_pixels':int((land&water).sum()),'composites':{}}
 for name,col in [('day',(157,190,214,255)),('night',(16,27,51,255))]:
  plate=Image.new('RGBA',(1672,941),col);bef=Image.alpha_composite(plate,before);aft=Image.alpha_composite(plate,after);files[name+'-composite.png']=aft
  crop=(900,320,1672,430);aa=bef.crop(crop);bb=aft.crop(crop);comp=Image.new('RGBA',(1544,440));comp.paste(aa.resize((1544,220),Image.Resampling.NEAREST),(0,0));comp.paste(bb.resize((1544,220),Image.Resampling.NEAREST),(0,220));files[name+'-before-after.png']=comp
  def pink(im):
   rr,gg,bb=np.array(im).astype(np.int16)[:,:,:3].transpose(2,0,1);return int(((rr-gg>25)&(bb-gg>25)&region).sum())
  metrics['composites'][name]={'magenta_before':pink(bef),'magenta_after':pink(aft),'outside_changes':int(np.count_nonzero(np.any(np.array(bef)!=np.array(aft),2)&~m))}
 for name,im in files.items():
  path=a.out/name;im.save(path,compress_level=9);assert np.array_equal(np.array(Image.open(path)),np.array(im))
 metrics['outputs']=[{'file':n,'sha256':sha(a.out/n),'bytes':(a.out/n).stat().st_size} for n in files]
 (a.out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');print(json.dumps(metrics,indent=2))
if __name__=='__main__':main()
