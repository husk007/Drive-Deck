import sys, json, zipfile, hashlib, io
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
C={
 'kalisz-ratusz':{'source':'07af6a629b7bdca73b9253cc3af51b6ea4394d1bf0633c1b2827bf5e659d43ed','matte':'e1fa6992328da5ea08165bfd8663aa547484a4056fe0cecddf878760d83cfc53','archive':'QA-20261206-Kalisz-Gorzow-local-despill.zip','entry':'kalisz-ratusz/selected/matte.png','crop':[565,560,865,735],'polys':[
 [[596,630],[635,628],[635,715],[596,718]],[[698,625],[741,623],[741,714],[698,715]],[[808,622],[852,620],[852,711],[808,712]],
 [[597,609],[598,600],[604,591],[614,585],[624,586],[631,593],[635,607]],[[698,604],[700,592],[708,584],[718,580],[728,583],[736,591],[741,603]],[[809,598],[812,586],[821,578],[831,574],[841,577],[849,585],[852,598]]]},
 'elblag-brama-targowa':{'source':'ab62f9357b0e50f385df6fd6934673e3ab08730579c079196f0421c5edca8908','matte':'1a4f9111c1fc9c7ac7f820e56452219aff329c97384cfd22d3d9e268f786f974','archive':'QA-20261206-Sopot-Elblag.zip','entry':'elblag-brama-targowa/matte.png','crop':[755,390,945,660],'polys':[
 [[835,425],[841,422],[851,423],[858,430],[859,440],[854,447],[844,450],[837,446],[833,438]],
 *[[[x,y+8],[x+3,y+3],[x+8,y],[x+13,y+3],[x+15,y+9],[x+15,y+34],[x,y+34]] for y in [477,548,620] for x in [824,856]] ]}}
def sha(b):return hashlib.sha256(b).hexdigest()
def png(a):
 f=io.BytesIO();Image.fromarray(a).save(f,format='PNG',optimize=True);return f.getvalue()
def comp(a,bg):
 im=Image.new('RGBA',(a.shape[1],a.shape[0]),bg+(255,));im.alpha_composite(Image.fromarray(a));return np.asarray(im.convert('RGB'))
def mask(a,c,strict):
 d=Image.new('L',(a.shape[1],a.shape[0]));draw=ImageDraw.Draw(d)
 for p in c['polys']:draw.polygon([tuple(x) for x in p],fill=255)
 r,g,b=a[:,:,:3].astype(np.int16).transpose(2,0,1);l=(3*r+6*g+b)//10
 m=(np.asarray(d)>0)&(a[:,:,3]==255)&(b-r>= (3 if strict else 0))&(b-g>=-2)&(l>= (43 if strict else 30))&(l<155)
 if strict:m=np.asarray(Image.fromarray(m.astype(np.uint8)*255).filter(ImageFilter.MinFilter(3)))>0
 return m

def main(root,out):
 out.mkdir(exist_ok=True,parents=True);reports=[]
 with zipfile.ZipFile(root/'DriveDeck-20261206-four-pending-masters.zip') as mz:
  for item in json.loads(mz.read('manifest.json'))['items']:
   s=item['scene_id'];c=C.get(s)
   if not c:continue
   orig=mz.read(item['file']);assert sha(orig)==c['source']==item['sha256']
   with zipfile.ZipFile(root/c['archive']) as z: prior=z.read(c['entry'])
   assert sha(prior)==c['matte'];a=np.asarray(Image.open(io.BytesIO(prior)).convert('RGBA'));assert a.shape==(941,1672,4)
   d=out/s;d.mkdir(exist_ok=True);records=[]
   for strict in (False,True):
    m=mask(a,c,strict);assert np.array_equal(m,mask(a,c,strict));iso=a.copy();iso[~m]=0;rest=a.copy();rest[m]=0;rec=np.where(m[:,:,None],iso,rest);assert np.array_equal(a,rec)
    assert np.all(a[m,3]==255);assert not ((iso[:,:,3]>0)&(rest[:,:,3]>0)).any()
    suffix='strict' if strict else 'broad';b=png(m.astype(np.uint8)*255);(d/(suffix+'-mask.png')).write_bytes(b)
    # Diagnostic color overlay, NOT an approved emission layer. Pixel-level guard.
    day=comp(a,(135,160,185));night=comp(a,(24,32,55));overlay=day.copy();overlay[m]=np.rint(.3*day[m]+.7*np.array([40,220,150])).astype(np.uint8);assert not ((overlay!=day).any(axis=2)&~m).any()
    x,y,x2,y2=c['crop'];pair=np.concatenate([day[y:y2,x:x2],overlay[y:y2,x:x2]],axis=1);im=Image.fromarray(pair);im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST).save(d/(suffix+'-detail.png'))
    for bg in [(135,160,185),(24,32,55)]:assert np.array_equal(comp(a,bg),comp(rec,bg))
    records.append({'variant':suffix,'pixels':int(m.sum()),'mask_sha256':sha(b),'mask_bytes':len(b),'alpha_changes_on_recompose':0,'rgba_changes_on_recompose':0,'outside_mask_overlay_changes':0})
    if not strict:
     for name,v in [('isolated.png',iso),('rest.png',rest)]: (d/name).write_bytes(png(v))
   reports.append({'scene_id':s,'source_sha256':sha(orig),'matte_sha256':sha(prior),'canvas':[1672,941],'polygons':c['polys'],'variants':records,'decision':'candidate opaque insert core only; no emission or final geometry approval'})
 (out/'report.json').write_text(json.dumps(reports,indent=2)+'\n');print(json.dumps(reports,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
