#!/usr/bin/env python3
"""Candidate-only chroma unmixing on the exact Rzeszow RGB source. No geometry changes."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw

SOURCE = '13003ed8cebc4f227d14e88a739579688c144347ba3e33edf65be059f0264a98'
PANES = [[(378,385),(387,380),(392,428),(388,430)],[(392,379),(411,378),(408,427),(396,427)],[(416,380),(426,385),(418,428),(412,427)],[(494,404),(503,400),(507,444),(503,446)],[(508,398),(526,398),(522,443),(511,443)],[(530,401),(540,405),(532,445),(526,443)]]

def sha(raw): return hashlib.sha256(raw).hexdigest()
def chroma(a): return (a[...,0]+a[...,2])/2-a[...,1]
def pack(rgb,alpha):
    rgb=rgb.copy();rgb[alpha==0]=0
    return np.dstack((rgb,alpha))
def stats(a):
    return {k:int(v.sum()) for k,v in {'transparent':a==0,'partial':(a>0)&(a<255),'opaque':a==255}.items()}
def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
    raw=args.source.read_bytes();assert sha(raw)==SOURCE
    with Image.open(args.source) as im: im.verify()
    im=Image.open(args.source); assert im.mode=='RGB' and im.size==(1672,941)
    rgb=np.array(im);x=rgb.astype(np.float32);r,g,b=x.transpose(2,0,1);exc=np.minimum(r,b)-g
    h,w=exc.shape;yy=np.arange(h)[:,None]
    glass_im=Image.new('L',im.size);d=ImageDraw.Draw(glass_im)
    for pane in PANES:d.polygon(pane,fill=255)
    glass=np.array(glass_im)>0
    glass_repair=glass&(exc>3);corrected=rgb.copy();corrected[...,1][glass_repair]=(np.minimum(r,b)-3)[glass_repair].astype(np.uint8)
    # Recreate the prior report's threshold segmentation (not a claim of byte-identical prior PNG).
    key=(exc>120)&(np.minimum(r,b)>155)
    labels,n=ndi.label(key);sizes=np.bincount(labels.ravel());sky_ids=np.unique(labels[0,:]);sky_ids=sky_ids[sky_ids>0]
    sky=np.isin(labels,sky_ids)
    for i in range(1,n+1):
        if i not in sky_ids and sizes[i]<5000:
            pix=labels==i
            if np.all(yy.repeat(w,axis=1)[pix]<700) and np.mean(exc[pix])>165:sky|=pix
    assert not np.any(sky&glass)
    # Baseline from earlier reported method: a two-pixel band with empirical alpha and nearest solid RGB.
    dist_out=ndi.distance_transform_edt(~sky);dist_in=ndi.distance_transform_edt(sky)
    oldband=(~sky)&(dist_out<=2)&(exc>0)&~glass
    oldalpha=np.where(sky,0,255).astype(np.uint8)
    oldalpha[oldband]=np.clip(255-1.3*exc[oldband],1,254).astype(np.uint8)
    oldrgb=corrected.copy();oldsolid=(~sky)&~oldband
    oldidx=ndi.distance_transform_edt(~oldsolid,return_distances=False,return_indices=True)
    oldrgb[oldband]=corrected[oldidx[0][oldband],oldidx[1][oldband]]
    before=pack(oldrgb,oldalpha)
    # Estimate the actual key colour from its deep interior, not ideal #ff00ff.
    key_color=np.median(x[sky&(dist_in>8)],axis=0)
    # Keep low-chroma thin details as potential foreground samples rather than eroding them away.
    solid=(~sky)&((dist_out>3)|(exc<12))&~glass
    distances,idx=ndi.distance_transform_edt(~solid,return_indices=True)
    near=x[idx[0],idx[1]]
    c=chroma(x);f=chroma(near);k=float(chroma(key_color))
    excess=c-f
    # Narrow band around sky including strong-key edge pixels that might contain thin details.
    edge=((sky&(dist_in<=2.25))|((~sky)&(dist_out<=3.25)))&~glass
    denom=np.maximum(k-f,40)
    frac=np.clip((k-c)/denom,0,1)
    # Protect clearly solid pixels and reject poorly supported extrapolations.
    outside=edge&~sky&(excess>8)&(distances<=6)&(exc>5)
    inside=edge&sky&(distances<=6)&(c<k-18)&(frac>=0.075)
    adjust=outside|inside
    alpha=np.where(sky,0,255).astype(np.uint8)
    alpha[adjust]=np.clip(np.round(255*frac[adjust]),1,254).astype(np.uint8)
    # Invert the color mixture and constrain low-alpha colors using nearby real foreground.
    a=alpha.astype(np.float32)/255
    safe=np.maximum(a,.075)
    unmixed=(x-(1-a[...,None])*key_color)/safe[...,None]
    # At low coverage the inverse amplifies source quantization; taper to a local color prior.
    weight=np.clip((a-.08)/.50,0,1)[...,None]
    reconstructed=np.clip(weight*unmixed+(1-weight)*near,0,255)
    # Reduce residual positive magenta without desaturating unrelated warm brick/metal colors.
    cap=np.maximum(np.minimum(near[...,0],near[...,2])-near[...,1],0)+4
    m=np.minimum(reconstructed[...,0],reconstructed[...,2])-reconstructed[...,1]
    reconstructed[...,1]+=np.maximum(m-cap,0)
    out=corrected.copy();out[adjust]=np.round(np.clip(reconstructed[adjust],0,255)).astype(np.uint8)
    result=pack(out,alpha)
    assert np.array_equal(result[(~sky)&~edge&~glass,:3],rgb[(~sky)&~edge&~glass])
    assert np.all(alpha[glass]==255) and np.array_equal(result[glass,:3],corrected[glass])
    assert not np.any(result[alpha==0,:3])
    # Source-key reconstruction residual, restricted to the same edge support in both versions.
    def compose(arr,bg):
        return np.array(Image.alpha_composite(Image.new('RGBA',im.size,tuple(int(i) for i in bg)+(255,)),Image.fromarray(arr)).convert('RGB'))
    # Compare against exact flat background for key inversion, not a ground-truth alpha claim.
    compare=edge&~glass&((before[...,3]>0)|(result[...,3]>0))
    def error(arr):
        pred=compose(arr,key_color);return float(np.abs(pred.astype(np.float32)-x)[compare].mean())
    def residual(arr):
        v=arr[...,:3].astype(np.int16);mg=np.minimum(v[...,0],v[...,2])-v[...,1]
        return int((edge&(arr[...,3]>0)&(mg>25)).sum())
    args.output.mkdir(parents=True,exist_ok=True)
    Image.fromarray(before).save(args.output/'baseline.png',optimize=True)
    Image.fromarray(result).save(args.output/'edge-matte-candidate.png',optimize=True)
    Image.fromarray(alpha).save(args.output/'sky-alpha-candidate.png',optimize=True)
    # Two real composites on opposing skies, native crops, no art or camera shift.
    day=(155,192,218);night=(23,34,53)
    crops=[(350,310,560,520),(1080,0,1200,180),(915,225,1095,420)]
    sheet=Image.new('RGB',(1260,3*300+40),(240,240,240));d=ImageDraw.Draw(sheet)
    for j,(label,arr,bg) in enumerate([('Prior method / day',before,day),('Unmix / day',result,day),('Prior method / dark',before,night),('Unmix / dark',result,night)]):
        d.text((j*315+8,8),label,fill=(10,10,10)); comp=Image.fromarray(compose(arr,bg))
        for i,box in enumerate(crops):
            c=comp.crop(box); c.thumbnail((310,290),Image.Resampling.NEAREST);scale=min(310/c.width,290/c.height);c=c.resize((int(c.width*scale),int(c.height*scale)),Image.Resampling.NEAREST)
            sheet.paste(c,(j*315+(315-c.width)//2,30+i*300+(290-c.height)//2))
    sheet.save(args.output/'edge-comparison.jpg',quality=95)
    for name,bg in [('day',day),('dark',night)]:
        Image.fromarray(compose(result,bg)).save(args.output/(name+'-composite.png'),optimize=True)
    metrics={'source_sha256':SOURCE,'source_bytes':len(raw),'native_canvas':[w,h],'key_rgb':key_color.tolist(),'prior_sky_pixels':int(sky.sum()),'prior_alpha':stats(oldalpha),'candidate_alpha':stats(alpha),'glass_protected_pixels':int(glass.sum()),'glass_color_corrected_pixels':int(glass_repair.sum()),'adjusted_edge_pixels':int(adjust.sum()),'recovered_partial_from_prior_zero':int((sky&(alpha>0)).sum()),'edge_support_pixels':int(edge.sum()),'comparison_support_pixels':int(compare.sum()),'prior_residual_magenta_gt25':residual(before),'candidate_residual_magenta_gt25':residual(result),'prior_key_reconstruction_mae':error(before),'candidate_key_reconstruction_mae':error(result),'unchanged_opaque_interior':int(((~sky)&~edge&~glass).sum()),'new_generations':0,'production_ready':False,'outputs':{}}
    for f in args.output.iterdir():
        if f.suffix in ('.png','.jpg'):
            with Image.open(f) as check:check.verify()
            data=f.read_bytes();metrics['outputs'][f.name]={'bytes':len(data),'sha256':sha(data)}
    (args.output/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n');print(json.dumps(metrics,indent=2))
if __name__=='__main__':main()
