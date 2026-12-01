"""Mszczonow: isolate existing fence pixels in registered bays, for later ground art.
Candidate QA only. No ground or horizon reconstruction; donor texture is a test plate.
"""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw

SOURCE_SHA = 'cafc3129344524ebbf7400c26e89fc557a991d9e6c8105eefcab17ed5fd49d2f'
BAYS = [(180, 766, 489, 862), (1195, 766, 1532, 862)]
GROUND_Y=812

def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('out',type=Path); p.add_argument('--zip',type=Path,required=True); a=p.parse_args()
 raw=a.source.read_bytes(); assert sha(raw)==SOURCE_SHA
 with zipfile.ZipFile(a.zip) as z:
  m=json.loads(z.read('manifest.json')); it=m['items'][0]; assert z.testzip() is None and len(m['items'])==1 and it['sha256']==SOURCE_SHA and z.read(it['file'])==raw
 im=Image.open(io.BytesIO(raw)); assert im.size==(1672,941) and im.mode=='RGB'
 p0=np.asarray(im).copy(); rgb=p0.astype(np.float32); h,w=rgb.shape[:2]; r,g,b=rgb.transpose(2,0,1)
 score=np.minimum(r-g,b-g); sky=(score>=65)&(r>=100)&(b>=100)
 key=np.median(rgb[:100][sky[:100]],axis=0); roi=np.zeros((h,w),bool)
 for x0,y0,x1,y1 in BAYS: roi[y0:y1,x0:x1]=True
 # Use samples of the *existing* neutral/dark solid bars nearest chroma edges.
 # Only pixels close to chroma are considered. No changes to protected solid material.
 core=(score>=210)&(r>=220)&(b>=220)&(g<=40)
 near=(ndi.binary_dilation(core,iterations=3)|(score>25))&roi
 opaque=(score<=12)&~core
 _,idx=ndi.distance_transform_edt(~opaque,return_indices=True)
 F=rgb[idx[0],idx[1]]; delta=F-key
 alpha_est=np.clip(np.sum((rgb-key)*delta,axis=2)/np.maximum(np.sum(delta*delta,axis=2),1),0,1)
 transition=near&~core&~opaque
 # Core is near-pure key; preserve other image content exactly, even uncertain horizon.
 alpha=np.ones((h,w),np.float32); alpha[core&roi]=0; alpha[transition]=alpha_est[transition]
 # Near-pure saturated magenta may vary in illumination; clamp clearly keyed holes.
 alpha[roi&(score>=185)&(g<45)&(r>180)&(b>180)]=0
 alpha8=np.round(alpha*255).astype(np.uint8)
 A=alpha8.astype(np.float32)/255
 fg=rgb.copy(); partial=roi&(alpha8>0)&(alpha8<255)
 fg[partial]=np.clip((rgb[partial]-(1-A[partial,None])*key)/A[partial,None],0,255)
 fg[roi&(alpha8==0)]=0
 # Remove only residual key bias on non-solid edge samples, without altering the alpha.
 spill=np.minimum(fg[...,0],fg[...,2])-fg[...,1]
 correction=roi&(alpha8>0)&~opaque&(spill>20)
 # Limit both magenta channels to the green channel plus a small neutral-metal tolerance.
 fg[...,0][correction]=np.minimum(fg[...,0][correction],fg[...,1][correction]+20)
 fg[...,2][correction]=np.minimum(fg[...,2][correction],fg[...,1][correction]+20)
 fg8=np.round(fg).astype(np.uint8)
 assert np.array_equal(fg8[~roi],p0[~roi]); assert np.all(alpha8[~roi]==255)
 # This is a local extraction (outside the two bays transparent), NOT a final scene layer.
 local_alpha=np.where(roi,alpha8,0).astype(np.uint8)
 local_rgb=np.where(local_alpha[...,None]>0,fg8,0)
 out=a.out;out.mkdir(parents=True,exist_ok=True)
 def save(arr,name): Image.fromarray(arr).save(out/name,optimize=True)
 save(np.dstack((local_rgb,local_alpha)),'fence-bays-rgba.png'); save(local_alpha,'fence-bays-alpha.png')
 # Render on two neutral diagnostic backgrounds and an actual paving sample from this art.
 # Texture is a comparison plate, not an assertion of the real churchyard material.
 plate=np.asarray(im.crop((0,908,85,941)).resize((w,h),Image.Resampling.BILINEAR))
 hard=np.where(sky&roi,0,255).astype(np.uint8)
 def compose(color, soft):
  bg=np.broadcast_to(np.asarray(color,dtype=np.float32),rgb.shape)
  aa=(alpha8 if soft else hard).astype(np.float32)[...,None]/255
  src=fg8 if soft else p0
  return np.round(src*aa+bg*(1-aa)).astype(np.uint8)
 hard_day=compose((165,177,150),False); day=compose((165,177,150),True); dark=compose((48,57,51),True); tex=compose(plate,True)
 save(day,'light-test.png');save(dark,'dark-test.png');save(tex,'texture-test.png')
 # Compare two crops at 2x so fence anti-aliasing is visible.
 crop=(175,762,490,865); crop2=(1190,762,1537,865); scale=2; panels=[('ORIGINAL RGB',p0),('HARD KEY',hard_day),('SOFT MATTE / LIGHT',day),('SOFT MATTE / DARK',dark)]
 widths=[(q[2]-q[0])*scale for q in (crop,crop2)]; ph=(crop[3]-crop[1])*scale
 sheet=Image.new('RGB',(sum(widths),len(panels)*(ph+22)),(26,29,34)); d=ImageDraw.Draw(sheet)
 for i,(label,arr) in enumerate(panels):
  y=i*(ph+22);d.text((8,y+5),label,fill='white');s=Image.fromarray(arr);x=0
  for q,ww in zip((crop,crop2),widths):sheet.paste(s.crop(q).resize((ww,ph),Image.Resampling.NEAREST),(x,y+22));x+=ww
 sheet.save(out/'comparison.png',optimize=True)
 # Recompose on original key as a check of the alpha/unmix algebra, not semantic QA.
 recon=np.round(fg8.astype(np.float32)*A[...,None]+key*(1-A[...,None])); err=np.abs(recon-rgb)
 strong=(np.minimum(fg8[...,0].astype(int),fg8[...,2].astype(int))-fg8[...,1].astype(int)>65)&roi&(alpha8>0)
 hard_visible=(sky&roi)&(hard>0)
 # count pixels hard key removes but soft retains partially; and hard retains but soft softens.
 m={'source_sha256':SOURCE_SHA,'source_bytes':len(raw),'dimensions':[w,h],'key_rgb':key.tolist(),'bays_xyxy':BAYS,'roi_pixels':int(roi.sum()),'roi_transparent_pixels':int((roi&(alpha8==0)).sum()),'roi_partial_alpha_pixels':int(partial.sum()),'roi_opaque_pixels':int((roi&(alpha8==255)).sum()),'hard_removed_soft_partial':int(((hard==0)&partial).sum()),'hard_retained_soft_partial':int(((hard==255)&partial).sum()),'outside_roi_pixels_unchanged':int((~roi).sum()),'outside_roi_rgb_changes':int(np.any(fg8[~roi]!=p0[~roi],axis=1).sum()),'partial_key_reconstruction_mae':float(err[partial].mean()),'partial_key_reconstruction_max':float(err[partial].max()),'strong_magenta_visible_inside_roi':int(strong.sum()),'residual_despill_pixels':int(correction.sum()),'ground_reconstruction_complete':False,'production_ready':False,'outputs':{f.name:{'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())} for f in sorted(out.glob('*.png'))}}
 (out/'metrics.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m,indent=2))
if __name__=='__main__':main()
