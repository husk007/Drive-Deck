#!/usr/bin/env python3
"""Source-specific RGB chroma matte pilot, not production BASE export."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

EXPECTED='3e193d704a07a88942dccc73f5a5e2ce6b3842f150156744533acec81d0d908b'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('out',type=Path); args=p.parse_args(); out=args.out;out.mkdir(parents=True,exist_ok=True)
 assert sha(args.source)==EXPECTED, 'wrong source'
 src=Image.open(args.source); assert src.mode=='RGB' and src.size==(1672,941)
 a=np.array(src); rgb=a.astype(np.float32); r,g,b=rgb.transpose(2,0,1); excess=np.minimum(r,b)-g
 key=np.median(rgb[:100,:400],axis=(0,1)); dkey=min(key[0],key[2])-key[1]
 # Restrict to sky connected to the canvas top, including antialiased edge.
 eligible=excess>=12; seeds=np.zeros_like(eligible);seeds[0]=eligible[0]
 sky=ndi.binary_propagation(seeds,mask=eligible,structure=np.ones((3,3),bool))
 hard=np.where(sky & (excess>=150),0,255).astype(np.uint8)
 # Include the observed disconnected chroma pocket at the left parapet, never arbitrary interiors.
 labels,_=ndi.label(eligible & ~sky,structure=np.ones((3,3),bool))
 pocket=labels==labels[546,427]; assert labels[546,427]!=0 and pocket.sum()==40
 assert np.max(excess[pocket])>=100
 sky=sky|pocket
 # Fit opacity from magenta excess. Pixels in the open sky (including texture/noise) are fully cleared.
 alpha=np.ones(excess.shape,np.float32); alpha[sky]=np.clip(1-excess[sky]/dkey,0,1);alpha[sky & (excess>=225)]=0
 alpha=np.round(alpha*255).astype(np.uint8); f=alpha.astype(np.float32)/255
 partial=(alpha>0)&(alpha<255)
 fixed=rgb.copy(); fixed[partial]=np.clip((rgb[partial]-(1-f[partial,None])*key)/f[partial,None],0,255)
 fixed=np.rint(fixed).astype(np.uint8);fixed[alpha==0]=0
 assert np.array_equal(fixed[~sky],a[~sky]);assert np.all(alpha[~sky]==255)
 rgba=np.dstack([fixed,alpha]); rawhard=np.dstack([a,hard]); rawhard[hard==0,:3]=0
 Image.fromarray(alpha).save(out/'sky-alpha-candidate.png',optimize=True)
 Image.fromarray(rgba).save(out/'foreground-candidate.png',optimize=True)
 def composite(arr,bg):
  base=Image.new('RGBA',src.size,bg);return Image.alpha_composite(base,Image.fromarray(arr)).convert('RGB')
 day=composite(rgba,(129,181,219,255));night=composite(rgba,(18,27,51,255));hardnight=composite(rawhard,(18,27,51,255))
 day.save(out/'day-composite.png');night.save(out/'night-composite.png')
 # Inspect native-resolution fine finial and crenellated roof on both backgrounds.
 crop=(410,0,700,400); roof=(950,280,1450,560)
 canvas=Image.new('RGB',(870,730),(29,32,39));d=ImageDraw.Draw(canvas)
 for i,(label,im) in enumerate([('Original RGB',src),('Hard threshold 150',hardnight),('Soft matte + unmix',night)]):
  x=i*290;d.text((x+8,8),label,fill='white');canvas.paste(im.crop(crop),(x,30))
 for i,(label,im) in enumerate([('Hard threshold / night',hardnight),('Soft matte / night',night)]):
  x=i*435;d.text((x+8,444),label,fill='white');canvas.paste(im.crop(roof).resize((435,244)),(x,470))
 canvas.save(out/'edge-comparison.jpg',quality=95)
 # Strong magenta in visible near-edge pixels; use same pixel set for comparison.
 region=sky & (excess<225)
 def spill(x):
  rr,gg,bb=x[:,:,:3].astype(np.int16).transpose(2,0,1);return int(np.sum(region&(x[:,:,3]>0)&((np.minimum(rr,bb)-gg)>35)))
 tip=np.s_[0:120,490:590];metrics={'source_sha256':EXPECTED,'source_bytes':args.source.stat().st_size,'dimensions':list(src.size),'key_rgb':key.tolist(),'sky_connected_pixels':int(sky.sum()),'transparent_pixels':int((alpha==0).sum()),'partial_alpha_pixels':int(partial.sum()),'opaque_pixels':int((alpha==255).sum()),'protected_pixels':int((~sky).sum()),'protected_rgb_changes':int(np.sum(np.any(fixed[~sky]!=a[~sky],axis=1))),'disconnected_pocket_pixels':int(pocket.sum()),'strong_visible_spill_hard':spill(rawhard),'strong_visible_spill_soft':spill(rgba),'finial_crop_hard_visible_pixels':int((hard[tip]>0).sum()),'finial_crop_soft_visible_pixels':int((alpha[tip]>0).sum()),'finial_crop_soft_partial_pixels':int(partial[tip].sum()),'alpha_sha256':sha(out/'sky-alpha-candidate.png'),'alpha_bytes':(out/'sky-alpha-candidate.png').stat().st_size,'foreground_sha256':sha(out/'foreground-candidate.png'),'foreground_bytes':(out/'foreground-candidate.png').stat().st_size,'decision':'FIXTURE_ONLY; geometry not frozen; re-register after tower correction'}
 (out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');print(json.dumps(metrics,indent=2))
if __name__=='__main__':main()
