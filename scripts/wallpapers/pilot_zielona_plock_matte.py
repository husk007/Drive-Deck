import sys, hashlib, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image

# Source-specific, reversible matte; no geometry change and no image resampling.
# Hard key is very close to measured magenta; mixed pixels are solved only in a narrow neighborhood or strong key color.
def matte(im):
    rgb=np.asarray(im.convert('RGB'),dtype=np.uint8)
    x=rgb.astype(np.float32)
    key=np.array([255,0,255],np.float32)
    dist=np.max(np.abs(x-key),axis=-1)
    mag=np.minimum(x[...,0],x[...,2])-x[...,1]
    hard=dist<=12
    edge=(ndi.distance_transform_edt(~hard)<=12)&(mag>12)
    domain=hard|edge|((mag>75)&(dist<125))
    # Nearest confident foreground estimates the true edge RGB; never alter outside domain.
    confident=(mag<8)&(dist>70)
    _,ii=ndi.distance_transform_edt(~confident,return_indices=True)
    fg=x[ii[0],ii[1]]
    d=fg-key
    alpha=np.clip(np.sum((x-key)*d,axis=-1)/np.maximum(np.sum(d*d,axis=-1),1),0,1)
    # A straight-alpha RGB solution must fit inside [0,255].
    lower=np.maximum.reduce(((255-x[...,0])/255,x[...,1]/255,(255-x[...,2])/255))
    alpha=np.maximum(alpha,lower)
    a=np.where(domain,alpha,1); a[hard]=0
    aq=np.rint(a*255).astype(np.uint8)
    unmix=(x-key*(1-aq[...,None]/255.0))/np.maximum(aq[...,None]/255.0,1/255.)
    out=np.where(domain[...,None],np.clip(np.rint(unmix),0,255),rgb).astype(np.uint8)
    # Remove visible magenta/green spill on mixed pixels using nearby real foreground hue.
    # Keep alpha and protect all pixels outside the source-key domain.
    mix=(aq>0)&domain
    o=out.astype(np.float32)
    excess=np.minimum(o[...,0],o[...,2])-o[...,1]
    green=o[...,1]-np.maximum(o[...,0],o[...,2])
    sample_excess=np.minimum(fg[...,0],fg[...,2])-fg[...,1]
    sample_green=fg[...,1]-np.maximum(fg[...,0],fg[...,2])
    repair=mix&((excess>np.maximum(sample_excess+14,18))|((aq<235)&(green>np.maximum(sample_green+20,26))))
    # Transfer only hue/chroma, preserve the unmix luminance where possible.
    lum=np.array([.2126,.7152,.0722],np.float32)
    shift=np.sum((o-fg)*lum,axis=-1)
    corrected=np.clip(fg+shift[...,None],0,255)
    out[repair]=np.rint(corrected[repair]).astype(np.uint8)
    out[aq==0]=0
    rgba=np.dstack((out,aq))
    return rgb,rgba,domain,hard

def main(src,outdir):
    src=Path(src); outdir=Path(outdir); outdir.mkdir(parents=True,exist_ok=True)
    original=Image.open(src); original.load(); rgb,rgba,domain,hard=matte(original)
    layer=Image.fromarray(rgba,'RGBA'); layer.save(outdir/'foreground.png',optimize=True)
    layer.getchannel('A').save(outdir/'alpha.png',optimize=True)
    Image.fromarray((domain*255).astype(np.uint8)).save(outdir/'repair-domain.png',optimize=True)
    h,w=rgb.shape[:2]; colors={'day':(151,192,218),'night':(18,26,47),'key':(255,0,255)}
    for tag,c in colors.items():
        bg=Image.new('RGBA',(w,h),c+(255,)); Image.alpha_composite(bg,layer).convert('RGB').save(outdir/(tag+'.png'),optimize=True)
    recon=np.asarray(Image.open(outdir/'key.png')).astype(np.int16); err=np.abs(recon-rgb.astype(np.int16)); a=rgba[...,3]; residual=(np.minimum(rgba[...,0].astype(int),rgba[...,2].astype(int))-rgba[...,1]>60)&(a>20)
    result={'source':src.name,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'source_bytes':src.stat().st_size,'size':[w,h],'mode':original.mode,'transparent':int((a==0).sum()),'fractional':int(((a>0)&(a<255)).sum()),'opaque':int((a==255).sum()),'outside_domain_rgb_changes':int(np.any(rgba[...,:3]!=rgb,axis=-1)[~domain].sum()),'outside_domain_alpha_changes':int((a[~domain]!=255).sum()),'hard_key_pixels':int(hard.sum()),'key_reconstruction_mean_abs_error':float(err.mean()),'key_reconstruction_max_error':int(err.max()),'key_reconstruction_pixels_gt_12':int((err.max(axis=-1)>12).sum()),'residual_strong_magenta_pixels':int(residual.sum()),'foreground_sha256':hashlib.sha256((outdir/'foreground.png').read_bytes()).hexdigest(),'foreground_bytes':(outdir/'foreground.png').stat().st_size}
    # Validate PNG decode and repeat the deterministic pixel calculation.
    reread=np.asarray(Image.open(outdir/'foreground.png')); assert np.array_equal(reread,rgba)
    assert np.array_equal(matte(original)[1],rgba)
    (outdir/'metrics.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main(*sys.argv[1:])
