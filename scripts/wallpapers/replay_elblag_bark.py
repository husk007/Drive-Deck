import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SOURCE_SHA='1a4f9111c1fc9c7ac7f820e56452219aff329c97384cfd22d3d9e268f786f974'
# Explicit restricted silhouette domains; lamp and buildings are excluded.
POLYGONS=[[(534,684),(580,684),(600,709),(608,736),(637,722),(644,746),(644,782),(534,782)],[(661,727),(688,727),(688,779),(661,779)]]
SAMPLE=(548,766,565,790)
W=np.array([.2126,.7152,.0722])
def sha(b): return hashlib.sha256(b).hexdigest()
def png(a):
 f=io.BytesIO(); Image.fromarray(a).save(f,format='PNG',optimize=True); return f.getvalue()
def composite(a,c):
 bg=Image.new('RGBA',(a.shape[1],a.shape[0]),(*c,255)); bg.alpha_composite(Image.fromarray(a)); return np.asarray(bg.convert('RGB'))
def run(raw,strength):
 assert sha(raw)==SOURCE_SHA
 a=np.array(Image.open(io.BytesIO(raw)).convert('RGBA')); rgb=a[:,:,:3].astype(float); alpha=a[:,:,3]
 x,y,X,Y=SAMPLE; sample=a[y:Y,x:X]; s=sample[:,:,:3].astype(float); valid=(sample[:,:,3]>=245)&(s[:,:,0]>=s[:,:,1])&(s[:,:,1]>=s[:,:,2])&(s[:,:,0]-s[:,:,1]<50)&(s[:,:,1]-s[:,:,2]<40)
 assert valid.sum()>30
 colors=s[valid]; lum=colors@W; offsets=np.median(colors-lum[:,None],axis=0); offsets-=offsets@W
 mask=Image.new('L',(a.shape[1],a.shape[0])); d=ImageDraw.Draw(mask)
 for p in POLYGONS:d.polygon(p,fill=255)
 domain=np.asarray(mask)>0
 # Only colors with blue excess relative to green, not clean bark, and no fully transparent samples.
 excess=rgb[:,:,2]-rgb[:,:,1]; gate=domain&(alpha>0)&(excess>5)
 l=rgb@W; target=np.clip(l[:,:,None]+offsets,0,255)
 # Preserve luminance; interpolate more strongly where blue surplus is high.
 weight=strength*np.clip((excess-5)/18,0,1)
 out=a.copy(); out[:,:,:3][gate]=np.rint(rgb[gate]*(1-weight[gate,None])+target[gate]*weight[gate,None]).astype(np.uint8)
 changed=np.any(out!=a,axis=2); assert not (changed&~gate).any(); assert np.array_equal(a[:,:,3],out[:,:,3]); assert not (changed&(alpha==0)).any()
 after=out[:,:,:3].astype(float); excess2=after[:,:,2]-after[:,:,1]
 return a,out,changed,{'strength':strength,'sample_pixels':int(valid.sum()),'bark_chroma_offsets':offsets.tolist(),'domain_pixels':int(domain.sum()),'changed_pixels':int(changed.sum()),'blue_excess_gt15_before':int((domain&(alpha>0)&(excess>15)).sum()),'blue_excess_gt15_after':int((domain&(alpha>0)&(excess2>15)).sum()),'mean_positive_blue_excess_before':float(np.maximum(excess[gate],0).mean()),'mean_positive_blue_excess_after':float(np.maximum(excess2[gate],0).mean()),'max_luma_delta':float(np.abs((after-rgb)@W).max()),'alpha_changes':int((a[:,:,3]!=out[:,:,3]).sum()),'outside_gate_changes':int((changed&~gate).sum())}

def main():
 p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('out');args=p.parse_args();raw=Path(args.input).read_bytes();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
 reports=[]
 for name,k in [('gentle',.65),('strong',1.)]:
  a,b,m,r=run(raw,k); data=png(b); assert data==png(run(raw,k)[1]); (out/(name+'.png')).write_bytes(data); (out/(name+'-mask.png')).write_bytes(png(m.astype(np.uint8)*255)); r['sha256']=sha(data);r['bytes']=len(data);reports.append(r)
  for label,c in [('light',(188,205,222)),('dark',(26,38,64))]:
   first,second=composite(a,c),composite(b,c); assert not np.any(first[~m]!=second[~m]); crop=(528,675,692,820); canv=Image.new('RGB',(1312,580));canv.paste(Image.fromarray(first).crop(crop).resize((656,580)),(0,0));canv.paste(Image.fromarray(second).crop(crop).resize((656,580)),(656,0));canv.save(out/(name+'-'+label+'.png'))
 (out/'metrics.json').write_text(json.dumps(reports,indent=2)); print(json.dumps(reports,indent=2))
if __name__=='__main__':main()
