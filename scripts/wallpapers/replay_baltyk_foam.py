#!/usr/bin/env python3
"""Candidate-only Baltic foam and wet sand core; does not promote BASE or SURFACE."""
import argparse, hashlib, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import median_filter, binary_propagation, label, distance_transform_edt
SOURCE='37340b9074bb803f8a601ad5735fd52139dee4d3a9dc1d3d93313a6f6715b99a'
FIXTURE='5050e3c341c428ef7eb5dfb96494ff0aeae71dd867c6378cd3ccd5fe49e1161b'
DAY='94de841ed91caa5c262e576ebb9adbd9d85f53ac05e46f0223316e1274ab1b07'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('fixture',type=Path);p.add_argument('prior_day',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 assert sha(a.source)==SOURCE and sha(a.fixture)==FIXTURE and sha(a.prior_day)==DAY
 rgb=np.array(Image.open(a.source));old=np.array(Image.open(a.prior_day).convert('RGB'));w=np.array(Image.open(a.fixture).convert('RGBA'))[:,:,3]>0
 assert rgb.shape==old.shape==(941,1672,3) and w.shape==(941,1672)
 Y,X=np.indices(w.shape);lim=780;edge=np.array([np.flatnonzero(w[:,x])[-1] for x in range(lim)]);edge=np.pad(edge,(0,w.shape[1]-lim),constant_values=-100);d=Y-edge
 r,g,b=rgb.astype(float).transpose(2,0,1);lum=.2126*r+.7152*g+.0722*b
 dry=np.pad(median_filter(np.array([np.median(lum[e+30:e+46,x]) for x,e in enumerate(edge[:lim])]),size=15),(0,w.shape[1]-lim));sea=np.pad(median_filter(np.array([np.median(lum[e-47:e-31,x]) for x,e in enumerate(edge[:lim])]),size=15),(0,w.shape[1]-lim))
 trials=[];files={}
 for name,bright,neutral,wetdiff in [('v1',30,15,20),('v2',23,20,13)]:
  foam=(X<lim)&w&(d>=-30)&(d<=0)&(lum-sea>=bright)&(b-r<neutral)&(r-g<17)&(lum>150)
  lab,n=label(foam);sizes=np.bincount(lab.ravel());foam&=sizes[lab]>=3
  wet=(X<lim)&~w&(d>0)&(d<=29)&(r-g>12)&(g-b>8)&(dry-lum>wetdiff);wet=binary_propagation(wet&(d<=5),mask=wet)
  assert not np.any(foam&wet) and np.array_equal(old[foam|wet],rgb[foam|wet])
  overlay=old.copy();overlay[foam]=np.rint(old[foam]*.40+np.array([0,225,250])*.60).astype('uint8');overlay[wet]=np.rint(old[wet]*.45+np.array([255,130,0])*.55).astype('uint8')
  files[name+'-overlay.png']=Image.fromarray(overlay).crop((0,450,780,800));trials.append({'name':name,'foam_pixels':int(foam.sum()),'wet_sand_pixels':int(wet.sum())})
 # The v2 high-confidence cores are provisional surface masks, not complete coverage.
 # Inpaint only foam pixels using a source-backed ocean neighborhood. Extend valid water
 # into the non-water side for the solver so that dry sand cannot be a color donor.
 _,ix=distance_transform_edt(~w,return_indices=True);ocean=rgb.copy();ocean[~w]=rgb[ix[0][~w],ix[1][~w]]
 inpaint=cv2.inpaint(ocean,foam.astype(np.uint8)*255,3,cv2.INPAINT_TELEA)
 foam_off=old.copy();foam_off[foam]=inpaint[foam];rgba=np.zeros((941,1672,4),np.uint8);rgba[foam,:3]=old[foam];rgba[foam,3]=255
 on=Image.alpha_composite(Image.fromarray(foam_off).convert('RGBA'),Image.fromarray(rgba));on_np=np.array(on.convert('RGB'));assert np.array_equal(on_np,old)
 # Wet sand stays in ground: demonstrate independent role using a bounded diagnostic tint.
 wet_test=old.copy();wet_test[wet]=np.rint(old[wet]*.80).astype('uint8');assert np.array_equal(wet_test[~wet],old[~wet])
 assert np.array_equal(foam_off[~foam],old[~foam])
 files.update({'foam-core.png':Image.fromarray(foam),'wet-sand-core.png':Image.fromarray(wet),'foam-extract.png':Image.fromarray(rgba),'foam-off-diagnostic.png':Image.fromarray(foam_off),'foam-on-recombined.png':on,'wetness-diagnostic.png':Image.fromarray(wet_test)})
 crop=(0,450,780,800);panel=Image.new('RGB',(780,700));panel.paste(Image.fromarray(old).crop(crop),(0,0));panel.paste(Image.fromarray(foam_off).crop(crop),(0,350));files['foam-before-after.png']=panel
 a.out.mkdir(parents=True,exist_ok=True)
 for n,im in files.items():
  dest=a.out/n;im.save(dest,compress_level=9);assert np.array_equal(np.array(Image.open(dest)),np.array(im))
 metrics={'source_sha256':SOURCE,'fixture_sha256':FIXTURE,'prior_day_sha256':DAY,'trials':trials,'chosen':'v2','foam_core_pixels':int(foam.sum()),'wet_sand_core_pixels':int(wet.sum()),'foam_off_changed_pixels':int(np.count_nonzero(np.any(foam_off!=old,2))),'wet_test_changed_pixels':int(np.count_nonzero(np.any(wet_test!=old,2))),'overlap_pixels':int((foam&wet).sum()),'recombined_rgb_difference_pixels':int(np.count_nonzero(np.any(on_np!=old,2))),'outside_foam_changes':0,'outside_wet_changes':0,'outputs':[{'file':n,'sha256':sha(a.out/n),'bytes':(a.out/n).stat().st_size} for n in files]}
 (a.out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');print(json.dumps(metrics,indent=2))
if __name__=='__main__':main()
