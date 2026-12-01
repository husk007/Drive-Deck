"""Candidate-only ground exclusion test, NOT production BASE or invented terrain art."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SOURCE_SHA = 'cafc3129344524ebbf7400c26e89fc557a991d9e6c8105eefcab17ed5fd49d2f'
# Native pixel coordinates. Ground behind the fence is known from photographs,
# but its exact projected horizon and planting positions are NOT approved.
# Only lower parts of side bays are classified as required ground; the band
# above is uncertain and must not be automatically assigned to sky.
BAYS = [(180, 766, 489, 862), (1195, 766, 1532, 862)]
GROUND_Y = 812

def digest(b): return hashlib.sha256(b).hexdigest()
def save(im, p): im.save(p, optimize=True)
def main():
    p=argparse.ArgumentParser(); p.add_argument('source',type=Path); p.add_argument('out',type=Path); p.add_argument('--zip',type=Path,required=True); a=p.parse_args()
    b=a.source.read_bytes(); assert digest(b)==SOURCE_SHA
    with zipfile.ZipFile(a.zip) as z:
        m=json.loads(z.read('manifest.json')); item=m['items'][0]; assert z.testzip() is None and len(m['items'])==1 and item['sha256']==SOURCE_SHA and item['bytes']==len(b) and z.read(item['file'])==b
    im=Image.open(io.BytesIO(b)); assert im.size==(1672,941) and im.mode=='RGB'
    rgb=np.asarray(im).astype(np.int16); h,w=rgb.shape[:2]; r,g,bl=rgb.transpose(2,0,1)
    # Flat magenta, not dark window glass or neutral metal. Soft score used
    # ONLY for the diagnostic, not a production alpha solution.
    score=np.minimum(r-g,bl-g); key=(score>=65)&(r>=100)&(bl>=100)
    bays=np.zeros((h,w),bool)
    for x0,y0,x1,y1 in BAYS: bays[y0:y1,x0:x1]=True
    yy=np.arange(h)[:,None]; required=key&bays&(yy>=GROUND_Y); uncertain=key&bays&(yy<GROUND_Y); protected=required|uncertain
    # Export an actual native registered exclusion mask. It encodes holes
    # that MUST NOT be classified as sky yet; not a fake opaque ground layer.
    out=a.out; out.mkdir(parents=True,exist_ok=True)
    save(Image.fromarray(protected.astype('uint8')*255),out/'sky-exclusion.png')
    save(Image.fromarray(required.astype('uint8')*255),out/'ground-reconstruction-mask.png')
    save(Image.fromarray(uncertain.astype('uint8')*255),out/'uncertain-horizon-mask.png')
    # Prove the effect of sky-only segmentation vs separated ownership. Flat
    # diagnostic ground color, not an artistic surface, roots, or final horizon.
    before=np.asarray(im).copy(); after=before.copy(); before[key]=(110,158,203); after[key&~protected]=(110,158,203); after[required]=(116,123,88); after[uncertain]=(190,153,92)
    assert np.array_equal(after[~key],np.asarray(im)[~key]); assert not np.any(required&uncertain)
    save(Image.fromarray(before),out/'naive-sky-composite.png'); save(Image.fromarray(after),out/'ownership-composite.png')
    # Compare same crop, without changing original or pretending the mask is a scene layer.
    panels=[im,Image.fromarray(before),Image.fromarray(after)]; labels=['ORIGINAL RGB','NAIVE: sky leaks behind fence','OWNERSHIP: ground / unknown horizon (QA colors)']; crop=(0,735,w,890); sheet=Image.new('RGB',(w,3*(155+28)),(25,28,33)); d=ImageDraw.Draw(sheet)
    for i,(p,label) in enumerate(zip(panels,labels)):
        y=i*183; d.text((12,y+7),label,fill='white'); sheet.paste(p.crop(crop),(0,y+28))
    save(sheet,out/'comparison.png')
    m={'source_sha256':SOURCE_SHA,'source_bytes':len(b),'dimensions':[w,h],'source_mode':im.mode,'source_matches_zip':True,'bays_xyxy':BAYS,'conservative_ground_y':GROUND_Y,'key_pixels':int(key.sum()),'required_ground_pixels':int(required.sum()),'uncertain_horizon_pixels':int(uncertain.sum()),'sky_exclusion_pixels':int(protected.sum()),'wrongly_sky_before_in_protected_roi':int(protected.sum()),'wrongly_sky_after_in_protected_roi':int((key&~protected&protected).sum()),'nonkey_pixels_unchanged':int((~key).sum()),'original_unchanged':digest(a.source.read_bytes())==SOURCE_SHA,'artistic_ground_restored':False,'production_ready':False,'outputs':{p.name:{'bytes':p.stat().st_size,'sha256':digest(p.read_bytes())} for p in sorted(out.glob('*.png'))}}
    (out/'metrics.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m,indent=2))
if __name__=='__main__':main()
