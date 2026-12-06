#!/usr/bin/env python3
"""Preliminary source-pinned RGB chroma matte, not production BASE or new handoff."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image
SOURCES={
 'sopot-molo':'cee3d1249fe53fdd80acd92b0e85082ef0387ffca83e053ea7c6593f842d70d0',
 'elblag-brama-targowa':'ab62f9357b0e50f385df6fd6934673e3ab08730579c079196f0421c5edca8908',
}
def digest(data): return hashlib.sha256(data).hexdigest()
def png(a):
 b=io.BytesIO(); Image.fromarray(a).save(b,format='PNG',optimize=True); return b.getvalue()
def matte(rgb):
 a=rgb.astype(np.float32); d=np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]
 strong=d>=240; key=np.median(a[strong],axis=0); near=distance_transform_edt(~strong)<=5
 # Only source-specific magenta-dominant pixels are adjusted, including isolated pockets.
 # 240 is lower than the measured median sky dominance (about 249).
 opacity=np.ones(d.shape,dtype=np.float32)
 domain=d>20
 opacity[domain]=np.clip((240-d[domain])/220,0,1)
 alpha=np.rint(255*opacity).astype(np.uint8)
 opacity=alpha.astype(np.float32)/255
 out=a.copy(); mixed=(alpha>0)&(alpha<255)
 out[mixed]=(a[mixed]-(1-opacity[mixed,None])*key)/opacity[mixed,None]
 out[alpha==0]=0
 out=np.clip(np.rint(out),0,255).astype(np.uint8)
 return np.dstack((out,alpha)),key,domain

def comp(rgba,bg):
 im=Image.fromarray(rgba,'RGBA'); base=Image.new('RGBA',im.size,(*bg,255)); base.alpha_composite(im); return base.convert('RGB')
def run(archive,out):
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None
  item=json.loads(z.read('manifest.json'))['items'][0]; b=z.read(item['file']); scene=item['scene_id']; assert digest(b)==item['sha256']==SOURCES[scene] and len(b)==item['bytes']
 im=Image.open(io.BytesIO(b)); im.load(); assert im.mode=='RGB' and im.size==(1672,941); a=np.array(im)
 rgba,key,domain=matte(a); assert np.array_equal(rgba,matte(a)[0]); alpha=rgba[:,:,3]; assert np.array_equal(a[~domain],rgba[:,:,:3][~domain]) and np.all(alpha[~domain]==255)
 d=np.minimum(a[:,:,0].astype(int),a[:,:,2].astype(int))-a[:,:,1].astype(int); hard=np.dstack((a,np.where(d>=230,0,255).astype(np.uint8))); hard[hard[:,:,3]==0,:3]=0
 out=out/scene; out.mkdir(parents=True,exist_ok=True)
 results={}
 for name,data in [('matte.png',png(rgba)),('alpha.png',png(alpha))]:
  (out/name).write_bytes(data); raw=(out/name).read_bytes(); assert raw==data; Image.open(io.BytesIO(raw)).load(); results[name]={'bytes':len(raw),'sha256':digest(raw)}
 # Compose actual decoded source pixels over two diagnostic neutral sky colors.
 # These are not shared sky asset previews or final scene composition.
 for name,bg in [('day',(160,192,218)),('night',(18,28,48))]:
  left=comp(hard,bg); right=comp(rgba,bg); pair=Image.new('RGB',(1672*2,941)); pair.paste(left,(0,0)); pair.paste(right,(1672,0)); pair.thumbnail((1672,941)); pair.save(out/f'{name}-comparison.png'); right.save(out/f'{name}-full.png')
  boxes={'sopot-molo':(245,385,800,550),'elblag-brama-targowa':(500,680,710,825)}; box=boxes[scene]; crops=[x.crop(box) for x in (left,right)]; w,h=crops[0].size; detail=Image.new('RGB',(2*w,h)); detail.paste(crops[0],(0,0)); detail.paste(crops[1],(w,0)); detail.resize((2*w*2,h*2),Image.Resampling.NEAREST).save(out/f'{name}-detail.png')
 report={'scene_id':scene,'handoff_id':item['handoff_id'],'source_sha256':digest(b),'source_bytes':len(b),'key_rgb':key.tolist(),'canvas':[1672,941],'transparent_pixels':int((alpha==0).sum()),'partial_alpha_pixels':int(((alpha>0)&(alpha<255)).sum()),'opaque_pixels':int((alpha==255).sum()),'protected_opaque_pixels':int((~domain).sum()),'outside_domain_rgb_changes':0,'outside_domain_alpha_changes':0,'hard_key_opaque_to_partial':int(((hard[:,:,3]==255)&(alpha>0)&(alpha<255)).sum()),'hard_key_erased_to_partial':int(((hard[:,:,3]==0)&(alpha>0)&(alpha<255)).sum()),'output':results,'repeatability':'2/2 arrays identical','residual_visible_magenta_pixels':int(((np.minimum(rgba[:,:,0].astype(int),rgba[:,:,2].astype(int))-rgba[:,:,1].astype(int)>25)&(alpha>0)).sum()),'production_ready':False}
 (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); return report
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('archives',nargs='+',type=Path); p.add_argument('--out',required=True,type=Path); args=p.parse_args(); print(json.dumps([run(x,args.out) for x in args.archives],indent=2))
