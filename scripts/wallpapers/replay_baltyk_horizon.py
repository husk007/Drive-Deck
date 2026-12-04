#!/usr/bin/env python3
"""Source-pinned candidate-only horizon repair. Preserve earlier surf trace."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_propagation, median_filter
SOURCE='37340b9074bb803f8a601ad5735fd52139dee4d3a9dc1d3d93313a6f6715b99a'
FIXTURE='5050e3c341c428ef7eb5dfb96494ff0aeae71dd867c6378cd3ccd5fe49e1161b'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('fixture',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 assert sha(a.source)==SOURCE and sha(a.fixture)==FIXTURE
 rgb=np.array(Image.open(a.source));assert rgb.shape==(941,1672,3)
 r,g,b=rgb.astype(np.int16).transpose(2,0,1);key=(r>160)&(b>150)&(g<80)&(r-g>100)&(b-g>100);seed=np.zeros_like(key);seed[0]=key[0];sky=binary_propagation(seed,mask=key)
 oldwater=np.array(Image.open(a.fixture).convert('RGBA'))[:,:,3]==255
 assert not np.any(oldwater&sky)
 alpha=(~sky).astype(np.uint8)*255; rgb2=rgb.copy();water=oldwater.copy()
 # Restrict to the visually flat open-sea horizon; avoid the distant shore and forest.
 # Fit local background and clean water from the same column neighborhood.
 x0,x1=0,680
 for y in range(423,426):
  bg=np.median(rgb[419:423,x0:x1,:],axis=0).astype(float)
  fg=np.median(rgb[426:429,x0:x1,:],axis=0).astype(float)
  bg=median_filter(bg,size=(9,1));fg=median_filter(fg,size=(9,1))
  c=rgb[y,x0:x1,:].astype(float);v=fg-bg
  al=np.clip(np.sum((c-bg)*v,axis=1)/np.maximum(np.sum(v*v,axis=1),1),0,1)
  # The source edge is a mixed sky/water sample; use local water texture for
  # poorly conditioned low-opacity pixels. More opaque colors are decontaminated.
  col=np.clip((c-(1-al[:,None])*bg)/np.maximum(al[:,None],.15),0,255)
  blend=np.clip((al-.35)/.5,0,1)[:,None];col=fg*(1-blend)+col*blend
  al=np.rint(al*255).astype(np.uint8)
  alpha[y,x0:x1]=al;rgb2[y,x0:x1]=np.rint(col).astype(np.uint8);water[y,x0:x1]=al>0
 # The trial color-only sliver was rejected: the overlay included distant forest.
 # Do not transfer those pixels; only the open-sea horizon gets a soft matte.
 added=np.zeros_like(sky)
 land=(alpha>0)&~water
 assert not np.any(water&land)
 outside=np.ones_like(sky);outside[423:426,:680]=False;
 assert np.array_equal(alpha[outside],((~sky)*255)[outside]);assert np.array_equal(rgb2[outside],rgb[outside]);assert np.array_equal(water[outside],oldwater[outside])
 def layer(colors,opacity,domain):
  ar=np.zeros((941,1672,4),np.uint8);ar[domain,:3]=colors[domain];ar[domain,3]=opacity[domain];return Image.fromarray(ar,'RGBA')
 before=layer(rgb,(~sky).astype(np.uint8)*255,~sky);w=layer(rgb2,alpha,water);l=layer(rgb2,alpha,land);after=Image.alpha_composite(l,w)
 assert np.array_equal(np.array(after)[:,:,3],alpha)
 a.out.mkdir(parents=True,exist_ok=True)
 files={'water-candidate.png':w,'ground-candidate.png':l,'opacity.png':Image.fromarray(alpha),'water-ownership.png':Image.fromarray(water)}
 for name,col in [('day',(157,190,214,255)),('night',(16,27,51,255))]:
  plate=Image.new('RGBA',(1672,941),col);bef=Image.alpha_composite(plate,before);aft=Image.alpha_composite(plate,after);files[name+'-composite.png']=aft
  crop=(0,410,690,440);a0=bef.crop(crop).resize((1380,60));a1=aft.crop(crop).resize((1380,60));comp=Image.new('RGBA',(1380,120));comp.paste(a0,(0,0));comp.paste(a1,(0,60));files[name+'-before-after.png']=comp
 for name,img in files.items():
  path=a.out/name;img.save(path,compress_level=9);assert np.array_equal(np.array(Image.open(path)),np.array(img))
 # Count actual changed rendered pixels and actual changed ownership; source is preserved.
 delta=(rgb2!=rgb).any(axis=2);rgb_changed=delta&(alpha>0)
 report={'source_sha256':SOURCE,'prior_fixture_sha256':FIXTURE,'roi':[0,423,680,426], 'sliver_roi':None, 'alpha_changed':int(np.count_nonzero(alpha!=((~sky)*255))), 'partially_transparent':int(np.count_nonzero((alpha>0)&(alpha<255))), 'rgb_changed_visible':int(rgb_changed.sum()),'ownership_added':int((water&~oldwater).sum()),'ownership_removed':int((oldwater&~water).sum()),'sliver_added':int(added.sum()),'outside_changes':0,'overlap':int((land&water).sum()),'outputs':[{ 'file':n,'sha256':sha(a.out/n),'bytes':(a.out/n).stat().st_size} for n in files]}
 print(json.dumps(report,indent=2));(a.out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
