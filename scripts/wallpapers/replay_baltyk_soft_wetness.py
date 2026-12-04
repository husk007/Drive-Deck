#!/usr/bin/env python3
"""Candidate-only, source-pinned wet-sand soft transition. No BASE/SURFACE approval."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import median_filter, binary_propagation, gaussian_filter
SOURCE='37340b9074bb803f8a601ad5735fd52139dee4d3a9dc1d3d93313a6f6715b99a'
SHORE='5050e3c341c428ef7eb5dfb96494ff0aeae71dd867c6378cd3ccd5fe49e1161b'
DAY='94de841ed91caa5c262e576ebb9adbd9d85f53ac05e46f0223316e1274ab1b07'
CORE='a7d48e337c44b46415a9ee04bf168c67dc18943ae41506ed143e826f42674a11'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('shore',type=Path);p.add_argument('day',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 assert (sha(a.source),sha(a.shore),sha(a.day))==(SOURCE,SHORE,DAY)
 rgb=np.array(Image.open(a.source).convert('RGB'));old=np.array(Image.open(a.day).convert('RGB'));w=np.array(Image.open(a.shore).convert('RGBA'))[:,:,3]>0
 assert rgb.shape==old.shape==(941,1672,3) and w.shape==(941,1672)
 Y,X=np.indices(w.shape);lim=780;edge=np.array([np.flatnonzero(w[:,x])[-1] for x in range(lim)]);edge=np.pad(edge,(0,w.shape[1]-lim),constant_values=-100);d=Y-edge
 r,g,b=rgb.astype(float).transpose(2,0,1);lum=.2126*r+.7152*g+.0722*b
 dry=np.pad(median_filter(np.array([np.median(lum[e+30:e+46,x]) for x,e in enumerate(edge[:lim])]),size=15),(0,w.shape[1]-lim));contrast=dry-lum
 core=(X<lim)&~w&(d>0)&(d<=29)&(r-g>12)&(g-b>8)&(contrast>13);core=binary_propagation(core&(d<=5),mask=core)
 assert int(core.sum())==10875 and np.array_equal(old[core],rgb[core])
 a.out.mkdir(parents=True,exist_ok=True);Image.fromarray(core).save(a.out/'core-check.png',compress_level=9);assert sha(a.out/'core-check.png')==CORE
 # Limit to existing dry-side ownership, taper before the unsupported distant tip.
 domain=(X<lim)&~w&(d>0)&(d<=38);t=np.clip((lim-1-X)/60,0,1);taper=t*t*(3-2*t)
 hard=core.astype(float);guide=np.clip((contrast-3)/26,0,1)
 def render(m):return np.rint(old.astype(float)*(1-.20*m[:,:,None])).astype('uint8')
 def metrics(m):
  q=np.rint(m*255).astype('uint8');v=render(q/255.);changed=np.any(v!=old,2)
  assert not np.any(q[w]) and not np.any(changed[~domain]);assert np.array_equal(old[domain],rgb[domain])
  # Count discontinuities in mask gradients at land-only neighbor pairs.
  h=(np.abs(np.diff(q.astype(int),axis=1))>=128)&domain[:,1:]&domain[:,:-1];vv=(np.abs(np.diff(q.astype(int),axis=0))>=128)&domain[1:]&domain[:-1]
  return q,v,{'nonzero':int((q>0).sum()),'partial':int(((q>0)&(q<255)).sum()),'hard_internal_jumps':int(h.sum()+vv.sum()),'last_6_columns_alpha_max':int(q[:,774:780].max()),'water_overlap':int((q[w]>0).sum()),'changed_pixels':int(changed.sum()),'outside_changes':int(changed[~domain].sum())}
 # Two approaches: purely spatial feather and source-contrast modulation of feather.
 spatial=gaussian_filter(hard, sigma=(2.0,2.0),truncate=3)
 v1=np.clip(spatial,0,1)*taper*domain
 v2=np.clip(gaussian_filter(spatial*(.40+.60*guide),sigma=(.65,.65),truncate=3),0,1)*taper*domain
 outputs={};stats={}
 for name,m in [('hard',hard),('v1',v1),('v2',v2)]:
  q,v,st=metrics(m);stats[name]=st;outputs[name+'-mask.png']=Image.fromarray(q);outputs[name+'-wetness.png']=Image.fromarray(v)
 # Matched close-up at natural scale, same source and tint strength in all trials.
 crop=(520,450,820,650);panel=Image.new('RGB',(300,600));
 for i,name in enumerate(['hard','v1','v2']):panel.paste(outputs[name+'-wetness.png'].crop(crop),(0,i*200))
 outputs['hard-v1-v2-crop.png']=panel
 for n,im in outputs.items():
  dst=a.out/n;im.save(dst,compress_level=9);assert np.array_equal(np.array(Image.open(dst)),np.array(im))
 report={'source_sha256':SOURCE,'shore_sha256':SHORE,'prior_day_sha256':DAY,'prior_core_sha256':CORE,'metrics':stats,'outputs':[{'file':n,'sha256':sha(a.out/n),'bytes':(a.out/n).stat().st_size} for n in outputs]}
 (a.out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
