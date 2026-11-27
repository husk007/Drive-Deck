#!/usr/bin/env python3
"""P0 diagnostic: compare straight vs premultiplied bilinear sprite filtering.
Inputs are the exact archived, registered PNGs; BASE fixtures remain REWORK.
No rendering or animation claim; no production material is modified.
Run in folder with snapshot/, audit_assets_excerpt.py and optimize_png_idat.py.
"""
import argparse, hashlib, io, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, PngImagePlugin
try:
    from audit_assets import check_file
except ImportError:
    from audit_assets_excerpt import check_file
from optimize_png_idat import optimize

W,H=1672,941
SIZE=(W,H)
CLOUD='assets/wallpapers/shared/cloud_cumulus.png'
PREFIX='assets/wallpapers/candidates/field-batch-v1/'
SCENES=('zyrardow-kosciol','warszawa-pkin')
ROLES=('terrain_far','terrain_near','architecture')
HASHES={CLOUD:'0b994611f553b51266f6d8a74bd95ce6f17cc3c50d9a6356fb416fa2c7a5e983',
 PREFIX+SCENES[0]+'/terrain_far.png':'66054a24842b1209a836454be38647919b1038f0528d0d13dfa465aee31628a0',
 PREFIX+SCENES[0]+'/terrain_near.png':'36ec6e0de67feb46e6f80049d95c7098212a70267fb5fbb614de8739b9685f82',
 PREFIX+SCENES[0]+'/architecture.png':'83f48c2d04b0cf4b14f91b0cc39bcce2da9d2c96edf2b6ea87c1eaef00ccab99',
 PREFIX+SCENES[1]+'/terrain_far.png':'ac11b107329b5aec4244c516cb27776f30da215783f444c76c054c6ad27f6f2a',
 PREFIX+SCENES[1]+'/terrain_near.png':'56b6b55377d5af3e1dc7a6422fa87005dbbae6406d9216b16851c0b1f35a6026',
 PREFIX+SCENES[1]+'/architecture.png':'5bf0cabf396fad498313f673b64dcb1e15e07ea1a92286dfcff902b1132d6081'}
BACKGROUNDS={'day':(136,184,225),'night':(22,29,47)}
OFFSETS={'center_half':(0.5,-200.25),'left_half':(-836.5,-200.25)}

def digest(raw): return hashlib.sha256(raw).hexdigest()
def q8(a): return np.clip(np.floor(a*255+0.5),0,255).astype('uint8')
def shift_integer(a,dx,dy):
    out=np.zeros_like(a); x0=max(0,dx); x1=min(W,W+dx); y0=max(0,dy); y1=min(H,H+dy)
    if x1>x0 and y1>y0: out[y0:y1,x0:x1]=a[y0-dy:y1-dy,x0-dx:x1-dx]
    return out

def taps(dx,dy):
    ix,iy=math.floor(dx),math.floor(dy); fx,fy=dx-ix,dy-iy
    return [(ix,iy,(1-fx)*(1-fy)),(ix+1,iy,fx*(1-fy)),(ix,iy+1,(1-fx)*fy),(ix+1,iy+1,fx*fy)]

def filtered(a,dx,dy):
    out=np.zeros_like(a,dtype=np.float32)
    for x,y,k in taps(dx,dy): out+=shift_integer(a,x,y)*k
    return out

def rgba(rgb):
    return Image.fromarray(np.concatenate([q8(rgb),np.full((H,W,1),255,dtype=np.uint8)],axis=2),'RGBA')

def overlay_scene(bg,base):
    return Image.alpha_composite(bg,base)

def execute(root,out):
    out.mkdir(parents=True,exist_ok=True); checks=[]; records=[]; savings=0
    def save(img,name,canvas=SIZE):
        nonlocal savings
        path=out/name; buf=io.BytesIO(); info=PngImagePlugin.PngInfo(); info.add(b'sRGB',b'\0')
        img.save(buf,format='PNG',pnginfo=info,compress_level=3 if 'mask' not in name else 6)
        raw=buf.getvalue(); final=raw
        if 'mask' in name: final,_=optimize(raw)
        savings+=len(raw)-len(final); path.write_bytes(final)
        r=check_file(out.resolve(),name,None,canvas,False); assert not r['errors'],r
        checks.append(r); records.append({'path':name,**r['observed']}); return path
    src={}; source_checks=[]
    for p,h in HASHES.items():
        raw=(root/p).read_bytes(); assert digest(raw)==h,p
        r=check_file(root.resolve(),p,{'bytes':len(raw),'sha256':h},SIZE,False); assert not r['errors'],r
        source_checks.append(r); src[p]=Image.open(io.BytesIO(raw)).convert('RGBA')
    cloud=np.asarray(src[CLOUD],dtype=np.float32)/255
    alpha=cloud[:,:,3:4]; rgb=cloud[:,:,:3]; pm=rgb*alpha
    base={}
    for s in SCENES:
        b=Image.new('RGBA',SIZE)
        for role in ROLES: b=Image.alpha_composite(b,src[PREFIX+s+'/'+role+'.png'])
        base[s]=b
    metrics=[]; mask_best=None; max_metric=-1; rows=[]; clip_alpha={}; oracle_max=0
    for name,(dx,dy) in OFFSETS.items():
        a=filtered(alpha,dx,dy); p=filtered(pm,dx,dy); s=filtered(rgb,dx,dy)
        # Source has zero outside canvas; no wrap. The reference uses four
        # separately composited taps, independently accumulating weighted colors.
        assert np.all((a>=0)&(a<=1.000001)); assert np.all(p<=a+1e-6)
        clip_alpha[name]={'source_support':int(np.count_nonzero(alpha)), 'filtered_support':int(np.count_nonzero(a)), 'alpha_sum':float(a.sum())}
        for time,col in BACKGROUNDS.items():
            bg=np.array(col,dtype=np.float32)/255
            right=p+bg*(1-a); wrong=s*a+bg*(1-a)
            # Equivalent oracle: blend each integer-position sample over an
            # opaque background first, then weight the four resulting RGBs.
            oracle=np.zeros_like(right)
            for x,y,k in taps(dx,dy):
                aa=shift_integer(alpha,x,y); rr=shift_integer(rgb,x,y)
                oracle+=(rr*aa+bg*(1-aa))*k
            err=int(np.abs(q8(oracle).astype(np.int16)-q8(right).astype(np.int16)).max()); oracle_max=max(oracle_max,err); assert err<=1
            for scene in SCENES:
                base_img=base[scene]; opaque=np.asarray(base_img)[:,:,3]==255
                label=f'{scene}-{time}-{name}'
                baseline=overlay_scene(Image.new('RGBA',SIZE,col+(255,)),base_img)
                # Save each baseline once per scene/time.
                if name=='center_half': save(baseline,f'{scene}-{time}-baseline.png')
                correct=overlay_scene(rgba(right),base_img); naive=overlay_scene(rgba(wrong),base_img)
                save(correct,label+'-premul.png'); save(naive,label+'-straight.png')
                c=np.asarray(correct)[:,:,:3].astype(np.int16); n=np.asarray(naive)[:,:,:3].astype(np.int16); b=np.asarray(baseline)[:,:,:3].astype(np.int16)
                d=np.abs(c-n).max(2); effect=np.abs(c-b).max(2); wrong_effect=np.abs(n-b).max(2)
                leaks=int(np.count_nonzero((d>0)&opaque)); visible_under_opaque=int(np.count_nonzero((effect>0)&opaque)); assert leaks==0 and visible_under_opaque==0
                m={'case':label,'offset_px':[dx,dy],'delta_ge1':int(np.count_nonzero(d>=1)),'delta_ge3':int(np.count_nonzero(d>=3)),'delta_ge8':int(np.count_nonzero(d>=8)),'max_channel_delta':int(d.max()),'correct_visible_ge3':int(np.count_nonzero(effect>=3)),'straight_visible_ge3':int(np.count_nonzero(wrong_effect>=3)),'correct_only_ge3':int(np.count_nonzero((effect>=3)&(wrong_effect<3))),'straight_only_ge3':int(np.count_nonzero((wrong_effect>=3)&(effect<3))),'opaque_support_occurrences':int(np.count_nonzero(opaque & (a[:,:,0]>0))),'opaque_leaks':leaks,'opaque_effect_leaks':visible_under_opaque,'oracle_max_delta':err}
                metrics.append(m)
                if m['delta_ge3']>max_metric:
                    max_metric=m['delta_ge3']; mask_best=(label,d.copy())
                rows.append((label,correct,naive))
    # Complete native diagnostic mask, not a runtime layer. Threshold 3 means
    # a pixel differs by >=3 in any RGB channel between the two pipelines.
    label,d=mask_best; mask=np.zeros((H,W,4),np.uint8); bad=d>=3; mask[bad]=[255,64,32,255]
    save(Image.fromarray(mask,'RGBA'),'native-delta-ge3-mask.png')
    tw,th=418,235; canvas=Image.new('RGB',(tw*2,(th+30)*len(rows)+28),'#151515'); draw=ImageDraw.Draw(canvas); draw.text((10,7),'P0 FIXTURES ONLY | premultiplied filtering (left) vs straight RGB (right)',fill='white')
    for i,(label,c,n) in enumerate(rows):
        y=28+i*(th+30); draw.text((6,y+5),label,fill='white'); canvas.paste(c.convert('RGB').resize((tw,th),Image.Resampling.BOX),(0,y+30)); canvas.paste(n.convert('RGB').resize((tw,th),Image.Resampling.BOX),(tw,y+30))
    canvas.save(out/'contact.jpg',quality=92)
    report={'kind':'fractional_cumulus_texture_filter_fixture','production_ready':False,'candidate_only':True,'native_canvas':[W,H],'source_checks':source_checks,'source_alpha_zero':int(np.count_nonzero(alpha==0)),'source_hidden_rgb_at_zero_alpha':int(np.count_nonzero((alpha[:,:,0]==0)&(rgb.max(2)>0))),'method':'four bilinear taps with zero outside sprite; compare premultiplied RGBA texture filtering vs separate straight RGB and alpha filtering followed by source-over in diagnostic sRGB code space; actual rejected BASE composed over cloud, not semantic DEPTH','backgrounds':BACKGROUNDS,'offsets':OFFSETS,'clip_alpha':clip_alpha,'cases':metrics,'oracle_max_delta':oracle_max,'mask_case':mask_best[0],'outputs':records,'output_check_file_pass':len(checks),'idat_saved_bytes':savings,'source_hash_matches':len(source_checks),'new_native_composites':20,'new_native_diagnostic_masks':1,'generations_used':0,'generations_rejected':0,'new_done':0,'full_repo_audit':False,'app_integration':False,'animation_tested':False}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps({k:v for k,v in report.items() if k not in ('source_checks','outputs')},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path('snapshot'));p.add_argument('--out',type=Path,default=Path('outputs'));a=p.parse_args();execute(a.root,a.out)
