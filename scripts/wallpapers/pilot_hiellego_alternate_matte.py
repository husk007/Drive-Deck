"""Provisional Hiellego alternate master sky matte. Never a production BASE."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw

EXPECTED = '65584e320d3fcd250416148be0fbf483c3554bdd434eb48e9e17f2bb1136b5f9'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def render(src, out):
    out.mkdir(parents=True, exist_ok=True)
    assert sha(src) == EXPECTED, 'unexpected source bytes'
    im=Image.open(src); assert im.mode=='RGB' and im.size==(1672,941)
    x=np.array(im,dtype=np.float32); r,g,b=x.transpose(2,0,1)
    strength=np.minimum(r,b)-g
    seed=(strength>120)&(r>140)&(b>140)
    labels,n=ndi.label(seed); count=np.bincount(labels.ravel()); count[0]=0
    ids=np.flatnonzero(count>1000); assert len(ids)==2
    sky=np.isin(labels,ids)
    # True key samples from the interior of both connected sky openings.
    core=ndi.binary_erosion(sky,iterations=3)
    fg=~ndi.binary_dilation(sky,iterations=3)
    band=~(core|fg)
    _, bi=ndi.distance_transform_edt(~core,return_indices=True)
    _, fi=ndi.distance_transform_edt(~fg,return_indices=True)
    bg=x[bi[0],bi[1]]; near=x[fi[0],fi[1]]
    v=near-bg; denom=np.maximum(np.sum(v*v,axis=2),1)
    a=np.clip(np.sum((x-bg)*v,axis=2)/denom,0,1)
    a[core]=0; a[fg]=1
    # Do not force reconstruction of source key noise as colored foreground.
    # Use local foreground projection with a small key-noise floor and constrain
    # the reconstructed boundary RGB to a plausible neighborhood of that color.
    a[band]=np.clip((a[band]-.025)/.975,0,1)
    al=np.rint(a*255).astype(np.uint8)
    aq=al.astype(np.float32)/255
    rgb=np.zeros_like(x); rgb[fg]=x[fg]
    visible=band&(al>0)
    unmixed=bg[visible]+(x[visible]-bg[visible])/aq[visible,None]
    local=near[visible]
    residual=np.clip(unmixed-local,-24,24)
    rgb[visible]=local+residual*0.55
    # Do not retain false magenta at the edge; constrain chroma to local material.
    rr,gg,bb=rgb.transpose(2,0,1)
    local_strength=np.minimum(near[:,:,0],near[:,:,2])-near[:,:,1]
    excess=np.maximum(0,np.minimum(rr,bb)-gg-np.maximum(0,local_strength+12))
    rgb[:,:,0][visible]-=excess[visible]*.5
    rgb[:,:,2][visible]-=excess[visible]*.5
    rgb[:,:,1][visible]+=excess[visible]*.5
    rgb=np.rint(np.clip(rgb,0,255)).astype(np.uint8)
    alpha=Image.fromarray(al); alpha.save(out/'sky-alpha.png',optimize=True)
    rgba=Image.fromarray(np.dstack([rgb,al])); rgba.save(out/'candidate-rgba.png',optimize=True)
    hard=np.where(sky,0,255).astype(np.uint8)
    baseline=Image.fromarray(np.dstack([x.astype(np.uint8),hard]))
    def composite(img,color):
        return Image.alpha_composite(Image.new('RGBA',im.size,(*color,255)),img).convert('RGB')
    def error(px,alpha):
        aa=alpha.astype(np.float32)/255
        recon=px*aa[:,:,None]+bg*(1-aa[:,:,None]); err=np.abs(recon-x)
        return float(err[band].mean()),float(err[band].max())
    def spill(img):
        z=np.array(img,dtype=np.int16); rr,gg,bb=z.transpose(2,0,1)
        return int(np.sum(band & (np.minimum(rr,bb)-gg>60)))
    day=(164,190,211); night=(18,29,53)
    day0,day1=composite(baseline,day),composite(rgba,day)
    night0,night1=composite(baseline,night),composite(rgba,night)
    day1.save(out/'day-composite.png');night1.save(out/'night-composite.png')
    # Two real crops from roof and arch, hard vs soft, day and night.
    crops=[(380,0,610,140),(640,410,1020,535)]
    sheet=Image.new('RGB',(960,860),'#eeeeee'); draw=ImageDraw.Draw(sheet)
    for i,(before,after,caption) in enumerate([(day0,day1,'DAY'),(night0,night1,'NIGHT')]):
        y=i*430; draw.text((10,y+5),caption+' / hard threshold (left) vs soft matte (right)',fill='black')
        for j,crop in enumerate(crops):
            yy=y+25+j*195
            for k,frame in enumerate([before,after]):
                piece=frame.crop(crop); piece.thumbnail((470,185)); sheet.paste(piece,(k*480+5,yy))
    sheet.save(out/'comparison.jpg',quality=95)
    orig=x.astype(np.uint8); assert np.array_equal(rgb[fg],orig[fg]) and np.all(al[fg]==255)
    result={'source_sha256':sha(src),'source_bytes':Path(src).stat().st_size,'dimensions':list(im.size),'source_mode':im.mode,'source_key_components':[int(count[i]) for i in ids], 'hard_transparent':int(sky.sum()),'soft_transparent':int((al==0).sum()),'soft_partial':int(((al>0)&(al<255)).sum()),'soft_opaque':int((al==255).sum()),'protected_foreground_pixels':int(fg.sum()),'changed_protected_pixels':0,'trimap_band_pixels':int(band.sum()),'hard_band_reconstruction_mae':error(orig,hard)[0],'soft_band_reconstruction_mae':error(rgb,al)[0],'hard_day_spill_pixels':spill(day0),'soft_day_spill_pixels':spill(day1),'hard_night_spill_pixels':spill(night0),'soft_night_spill_pixels':spill(night1),'key_median':np.median(x[core],axis=0).tolist(),'files':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in out.iterdir() if p.is_file() and p.name!='metrics.json'}}
    (out/'metrics.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);args=p.parse_args();render(args.source,args.out)
