#!/usr/bin/env python3
"""Radom source-specific candidate matte. Does not export production BASE."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw

EXPECTED = 'c38a8adce93a2df2631db6cf661fdac97cc82bf631ad3a36e71e8fb3aaa1cf6a'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('out',type=Path); args=p.parse_args()
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    assert sha(args.source)==EXPECTED
    src=Image.open(args.source); assert src.size==(1672,941) and src.mode=='RGB'
    original=np.asarray(src); rgb=original.astype(np.float32); r,g,b=rgb.transpose(2,0,1)
    excess=np.minimum(r,b)-g; key=np.median(rgb[:90],axis=(0,1)); dkey=min(key[0],key[2])-key[1]
    eligible=excess>=12; seeds=np.zeros_like(eligible); seeds[0]=eligible[0]
    sky=ndi.binary_propagation(seeds,mask=eligible,structure=np.ones((3,3),bool))
    # Exclude disconnected magenta details in walls/pavement. No sky pockets were observed.
    rawhard=np.dstack([original,np.where(sky & (excess>=150),0,255).astype(np.uint8)])
    rawhard[rawhard[:,:,3]==0,:3]=0
    # Use nearest protected foreground to estimate local key mixture; preserve all non-sky RGB.
    near=ndi.distance_transform_edt(sky,return_distances=False,return_indices=True)
    idx=tuple(near[:,sky]); fg=rgb[idx]; obs=rgb[sky]; v=fg-key
    fit=np.clip(np.sum((obs-key)*v,axis=1)/np.maximum(np.sum(v*v,axis=1),1),0,1)
    # Minimum opacity that allows reconstruction without out-of-range channel values.
    lower=np.max(np.where(obs>=key,(obs-key)/np.maximum(255-key,1),(key-obs)/np.maximum(key,1)),axis=1)
    # Keep only real boundary; near-uniform open chroma fully transparent.
    est=fit.copy(); est[excess[sky]>=225]=0
    alpha=np.full(sky.shape,255,np.uint8); alpha[sky]=np.clip(np.ceil(est*255),0,255).astype(np.uint8)
    a=alpha.astype(np.float32)/255; partial=(alpha>0)&(alpha<255)
    fixed=rgb.copy(); fixed[partial]=np.clip((rgb[partial]-(1-a[partial,None])*key)/a[partial,None],0,255)
    # Correct impossible chroma on the edge using nearest clean foreground,
    # only when the recovered color contains strong excess unlike its neighbor.
    fgmap=rgb[tuple(near)]; rr,gg,bb=fixed.transpose(2,0,1); fr,fgc,fb=fgmap.transpose(2,0,1)
    excess_fixed=np.minimum(rr,bb)-gg; excess_neighbor=np.minimum(fr,fb)-fgc
    repair=(sky & (alpha>0) & (excess_fixed>35) & (excess_fixed>excess_neighbor+20))
    fixed[repair]=fgmap[repair]
    fixed=np.rint(fixed).astype(np.uint8);fixed[alpha==0]=0
    rgba=np.dstack([fixed,alpha]); assert np.array_equal(fixed[~sky],original[~sky]);assert np.all(alpha[~sky]==255)
    Image.fromarray(alpha).save(out/'sky-alpha-candidate.png',optimize=True)
    Image.fromarray(rgba).save(out/'foreground-candidate.png',optimize=True)
    def composite(arr,bg): return Image.alpha_composite(Image.new('RGBA',src.size,bg),Image.fromarray(arr)).convert('RGB')
    day=composite(rgba,(129,181,219,255));night=composite(rgba,(18,27,51,255));hardnight=composite(rawhard,(18,27,51,255))
    day.save(out/'day-composite.png');night.save(out/'night-composite.png')
    # Compare native resolution edges: clock tower cap and facade parapet.
    canvas=Image.new('RGB',(960,760),(28,31,38));d=ImageDraw.Draw(canvas)
    for i,(label,im) in enumerate([('Original RGB',src),('Hard threshold 150',hardnight),('Soft matte + local fit',night)]):
        x=i*320;d.text((x+8,8),label,fill='white');canvas.paste(im.crop((335,72,655,362)),(x,30))
        d.text((x+8,340),label,fill='white');canvas.paste(im.crop((960,315,1280,510)),(x,360))
    canvas.paste(day.resize((360,203)),(300,557));canvas.save(out/'edge-comparison.jpg',quality=95)
    region=sky & (excess<225)
    def spill(x):
        rr,gg,bb=x[:,:,:3].astype(np.int16).transpose(2,0,1);return int(np.sum(region&(x[:,:,3]>0)&((np.minimum(rr,bb)-gg)>35)))
    recon=fixed.astype(np.float32)*a[...,None]+key*(1-a[...,None]);err=np.abs(recon-rgb)
    m={'source_sha256':EXPECTED,'source_bytes':args.source.stat().st_size,'dimensions':list(src.size),'key_rgb':key.tolist(),'sky_connected_pixels':int(sky.sum()),'disconnected_eligible_pixels_protected':int((eligible&~sky).sum()),'transparent_pixels':int((alpha==0).sum()),'partial_alpha_pixels':int(partial.sum()),'opaque_pixels':int((alpha==255).sum()),'protected_pixels':int((~sky).sum()),'protected_rgb_changes':int(np.sum(np.any(fixed[~sky]!=original[~sky],axis=1))),'strong_visible_spill_hard':spill(rawhard),'strong_visible_spill_soft':spill(rgba),'local_chroma_repair_pixels':int(repair.sum()),'partial_reconstruction_mae':float(err[partial].mean()),'partial_reconstruction_max':float(err[partial].max()),'decision':'FIXTURE_ONLY; geometry not frozen; re-register after artistic correction'}
    m['outputs']={n:{'sha256':sha(out/n),'bytes':(out/n).stat().st_size} for n in ['sky-alpha-candidate.png','foreground-candidate.png','day-composite.png','night-composite.png','edge-comparison.jpg']}
    (out/'metrics.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m,indent=2))
if __name__=='__main__':main()
