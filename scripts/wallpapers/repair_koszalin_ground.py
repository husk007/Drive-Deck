import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

EXPECTED='b9d10df6e38614b71367262359cce563811605a710a2edc02a6ea0594c6f1c4e'
POLY=[(1207,786),(1300,783),(1400,780),(1500,780),(1600,781),(1671,782),(1671,838),(1550,824),(1450,811),(1350,798),(1250,789)]
# Conservative exclusions protect trunks and root contact, and remain unresolved.
HOLES=[[(1337,777),(1360,777),(1365,789),(1333,789)],[(1449,777),(1469,777),(1480,800),(1440,800)],[(1548,777),(1579,777),(1590,815),(1538,815)]]

def sha(b): return hashlib.sha256(b).hexdigest()
def linear(x): return np.where(x<=0.04045,x/12.92,((x+0.055)/1.055)**2.4)
def srgb(x):
    x=np.clip(x,0,1); return np.where(x<=0.0031308,12.92*x,1.055*x**(1/2.4)-0.055)
def save(path, a): Image.fromarray(a).save(path,compress_level=9)
def run(src,out):
    raw=Path(src).read_bytes()
    if zipfile.is_zipfile(io.BytesIO(raw)):
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            item=json.loads(z.read('manifest.json'))['items'][0];raw=z.read(item['file']);assert item['sha256']==sha(raw) and item['bytes']==len(raw)
    assert sha(raw)==EXPECTED, 'unexpected source'
    im=Image.open(io.BytesIO(raw)); assert im.size==(1672,941) and im.mode=='RGB'
    rgb=np.asarray(im).copy(); h,w=rgb.shape[:2]; out=Path(out);out.mkdir(parents=True,exist_ok=True)
    domain=Image.new('L',(w,h));d=ImageDraw.Draw(domain);d.polygon(POLY,fill=255)
    for p in HOLES:d.polygon(p,fill=0)
    hard=np.asarray(domain)>0
    broad=Image.new('L',(w,h));ImageDraw.Draw(broad).polygon(POLY,fill=255)
    broad_hard=np.asarray(broad)>0
    # Feather only inward, so no change outside hand-verified ownership.
    soft=np.asarray(domain.filter(ImageFilter.GaussianBlur(2))).astype(np.float64)/255
    a=np.where(hard,soft,0)
    a[a<0.05]=0
    f=linear(rgb.astype(np.float64)/255); weights=np.array([.2126,.7152,.0722]); y=f@weights
    # Neutral earthy chromaticity, normalized to the exact same linear luminance.
    chroma=np.array([1.13,1.00,.84]);chroma/=chroma@weights
    target=np.clip(y[...,None]*chroma,0,1)
    masks=np.round(a*255).astype(np.uint8);save(out/'ground-ownership.png',masks)
    result={'source_sha256':sha(raw),'source_bytes':len(raw),'size':[w,h],'domain_pixels':int(hard.sum()),'root_exclusions':HOLES,'polygon':POLY,'variants':{},'method':'linear luminance-preserving chroma attenuation; conservative ownership, not final seasonal export'}
    for name,strength in [('V1',.50),('V2',.80),('V3',.65)]:
        own=a;allowed=hard
        if name=='V3':
            # Extend into the conservative exclusions only for chromatically grass-like pixels.
            z=rgb.astype(float);r,g,b=z.transpose(2,0,1)
            gate=np.clip((g-b-22)/28,0,1)*np.clip((g-65)/30,0,1)*np.clip((g/(r+1)-.68)/.16,0,1)
            grass=Image.fromarray(np.round(gate*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))
            broad_soft=np.asarray(broad.filter(ImageFilter.GaussianBlur(2))).astype(float)/255
            own=np.where(broad_hard,np.maximum(a,np.asarray(grass)/255*broad_soft),0)
            own[own<.05]=0;allowed=broad_hard
            save(out/'V3-ground-ownership.png',np.round(own*255).astype(np.uint8))
        amount=(own*strength)[...,None]; neutral=np.round(srgb(f*(1-amount)+target*amount)*255).astype(np.uint8)
        neutral[~allowed]=rgb[~allowed]
        changed=np.any(neutral!=rgb,axis=2);assert not np.any(changed&~allowed)
        # Original RGB on all changed pixels, zero alpha elsewhere: exact original-state replay.
        layer=np.zeros((h,w,4),np.uint8);layer[changed,:3]=rgb[changed];layer[changed,3]=255
        restored=np.asarray(Image.alpha_composite(Image.fromarray(neutral).convert('RGBA'),Image.fromarray(layer)))[:,:,:3]
        assert np.array_equal(restored,rgb)
        save(out/(name+'-neutral.png'),neutral);save(out/(name+'-original-state-overlay.png'),layer)
        crop=(1150,720,1672,880)
        canvas=Image.new('RGB',(1044,320));canvas.paste(im.crop(crop).resize((522,160)),(0,0));canvas.paste(Image.fromarray(neutral).crop(crop),(0,160));canvas.paste(Image.fromarray(layer).convert('RGB').crop(crop),(522,0));canvas.paste(Image.fromarray(restored).crop(crop),(522,160));canvas.save(out/(name+'-comparison.png'))
        after=linear(neutral.astype(np.float64)/255); ya=after@weights
        def spread(x): return (x.max(2)-x.min(2))[changed].mean()
        result['variants'][name]={'changed_pixels':int(changed.sum()),'outside_domain_changed':int((changed&~allowed).sum()),'restored_rgb_differences':int(np.count_nonzero(restored!=rgb)),'linear_luminance_mean_abs_error':float(np.abs(ya-y)[changed].mean()),'linear_luminance_max_abs_error':float(np.abs(ya-y)[changed].max()),'linear_chroma_spread_before':float(spread(f)),'linear_chroma_spread_after':float(spread(after))}
    result['files']={p.name:{'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in sorted(out.glob('*.png'))}
    (out/'measurements.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('output');args=ap.parse_args();print(json.dumps(run(args.source,args.output),indent=2))
