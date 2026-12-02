"""Candidate-only soft chroma matte, exact Hiellego v2 corrective ZIP source."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
EXPECTED='f4b48368635ce42c99b80fd30751824e7812ebd5ba981782d944cbe56db596f6'
def digest(b): return hashlib.sha256(b).hexdigest()
def render(src,out):
    out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(src) as z:
        item=json.loads(z.read('manifest.json'))['items'][0]; raw=z.read(item['file']); assert z.testzip() is None
    assert digest(raw)==EXPECTED==item['sha256'] and len(raw)==item['bytes']
    im=Image.open(io.BytesIO(raw)); im.load(); assert im.mode=='RGB' and im.size==(1672,941)
    x=np.asarray(im,dtype=np.float32); r,g,b=x.transpose(2,0,1)
    seed=(np.minimum(r,b)-g>120)&(r>140)&(b>140)
    lab,n=ndi.label(seed); count=np.bincount(lab.ravel());count[0]=0
    ids=np.flatnonzero(count>1000); assert len(ids)==2
    sky=np.isin(lab,ids); core=ndi.binary_erosion(sky,iterations=3,border_value=1); protected=~ndi.binary_dilation(sky,iterations=3); band=~(core|protected)
    _,bi=ndi.distance_transform_edt(~core,return_indices=True); _,fi=ndi.distance_transform_edt(~protected,return_indices=True)
    bg=x[bi[0],bi[1]]; near=x[fi[0],fi[1]]; v=near-bg
    a=np.clip(np.sum((x-bg)*v,axis=2)/np.maximum(np.sum(v*v,axis=2),1),0,1)
    a[core]=0;a[protected]=1;a[band]=np.clip((a[band]-.025)/.975,0,1)
    al=np.rint(a*255).astype(np.uint8); aq=al.astype(np.float32)/255
    rgb=np.zeros_like(x);rgb[protected]=x[protected]
    visible=band&(al>0); unmixed=bg[visible]+(x[visible]-bg[visible])/aq[visible,None]; local=near[visible]
    rgb[visible]=local+np.clip(unmixed-local,-24,24)*.55
    rr,gg,bb=rgb.transpose(2,0,1); localstrength=np.minimum(near[:,:,0],near[:,:,2])-near[:,:,1]
    excess=np.maximum(0,np.minimum(rr,bb)-gg-np.maximum(0,localstrength+12));rr[visible]-=excess[visible]*.5;bb[visible]-=excess[visible]*.5;gg[visible]+=excess[visible]*.5
    rgb=np.rint(np.clip(rgb,0,255)).astype(np.uint8); orig=x.astype(np.uint8)
    assert np.array_equal(rgb[protected],orig[protected]) and np.all(al[protected]==255)
    # Remaining pink contaminant is confined to the observed distant foliage ROI.
    # Keep alpha and all other RGB untouched. Nearest non-pink local material.
    initial_rgb=rgb.copy(); rr,gg,bb=rgb.astype(np.int16).transpose(2,0,1); chroma=np.minimum(rr,bb)-gg
    roi=np.zeros(al.shape,bool);roi[545:595,830:885]=True
    local_spill=roi&(al>0)&(chroma>25)
    valid=roi&(al>=200)&(chroma<=12)
    _,ni=ndi.distance_transform_edt(~valid,return_indices=True)
    rgb[local_spill]=rgb[ni[0][local_spill],ni[1][local_spill]]
    assert np.array_equal(rgb[~local_spill],initial_rgb[~local_spill])
    hard=np.where(sky,0,255).astype(np.uint8); baseline=Image.fromarray(np.dstack([orig,hard])); rgba=Image.fromarray(np.dstack([rgb,al]))
    rgba.save(out/'foreground-pilot.png',optimize=True);Image.fromarray(al).save(out/'sky-alpha.png',optimize=True)
    def composite(img,color):return Image.alpha_composite(Image.new('RGBA',im.size,(*color,255)),img).convert('RGB')
    def spill(img):
        z=np.array(img,dtype=np.int16); rr,gg,bb=z.transpose(2,0,1); return int(np.sum(band&(np.minimum(rr,bb)-gg>60)))
    def error(px,alpha):
        aa=alpha.astype(np.float32)/255;return float(np.abs(px*aa[:,:,None]+bg*(1-aa[:,:,None])-x)[band].mean())
    day0,day1=[composite(i,(164,190,211)) for i in [baseline,rgba]];night0,night1=[composite(i,(18,29,53)) for i in [baseline,rgba]]
    day1.save(out/'day-composite.png');night1.save(out/'night-composite.png')
    sheet=Image.new('RGB',(960,760),'white');d=ImageDraw.Draw(sheet)
    for i,(before,after,cap) in enumerate([(day0,day1,'DAY'),(night0,night1,'NIGHT')]):
        d.text((10,i*380+4),cap+' : hard threshold (left) vs soft matte (right)',fill='black')
        for j,crop in enumerate([(440,0,700,275),(790,490,1030,660)]):
            for k,frame in enumerate([before,after]):
                piece=frame.crop(crop);piece.thumbnail((465,160));sheet.paste(piece,(k*480+5,i*380+20+j*175))
    sheet.save(out/'comparison.png',optimize=True)
    result={'source_sha256':EXPECTED,'source_bytes':len(raw),'dimensions':list(im.size),'source_mode':im.mode,'source_key_components':[int(count[i]) for i in ids],'hard_transparent':int(sky.sum()),'soft_transparent':int((al==0).sum()),'soft_partial':int(((al>0)&(al<255)).sum()),'soft_opaque':int((al==255).sum()),'protected_foreground_pixels':int(protected.sum()),'changed_protected_pixels':int(np.sum(protected & np.any(rgb!=orig,axis=2))),'local_foliage_despill_pixels':int(local_spill.sum()),'local_foliage_spill_after':int(np.sum(roi&(al>0)&((np.minimum(rgb[:,:,0].astype(np.int16),rgb[:,:,2].astype(np.int16))-rgb[:,:,1].astype(np.int16))>25))),'trimap_band_pixels':int(band.sum()),'hard_band_reconstruction_mae':error(orig,hard),'soft_band_reconstruction_mae':error(rgb,al),'hard_day_spill_pixels':spill(day0),'soft_day_spill_pixels':spill(day1),'hard_night_spill_pixels':spill(night0),'soft_night_spill_pixels':spill(night1),'files':{p.name:{'bytes':p.stat().st_size,'sha256':digest(p.read_bytes())} for p in out.glob('*.png')}}
    (out/'metrics.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);args=p.parse_args();render(args.source,args.out)
