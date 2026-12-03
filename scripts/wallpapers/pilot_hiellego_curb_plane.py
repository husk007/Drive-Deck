#!/usr/bin/env python3
"""Local geometric repair of the interrupted curb in the exact prior Hiellego candidate.
Uses a projectively scaled intact pavement/curb strip from the same existing artwork.
Candidate only; no new generative art, no production BASE or runtime change.
"""
import argparse, hashlib, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

EXPECTED='ca0cd46d4a150be3678ba764c1e3002137cd144e372bc33a9b2e86d4f6a07022'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def smooth(a):
    z=np.clip(a,0,1); return z*z*(3-2*z)
def composite(a, bg):
    return Image.alpha_composite(Image.new('RGBA',(1672,941),bg+(255,)),Image.fromarray(a)).convert('RGB')
def run(src, out):
    assert sha(src)==EXPECTED
    out.mkdir(parents=True,exist_ok=True)
    a=np.array(Image.open(src).convert('RGBA')); assert a.shape==(941,1672,4)
    yy,xx=np.indices(a.shape[:2],dtype=np.float32)
    # Measured intact upper/lower curb: x approximately 1176-y, horizon near y=655.
    # Homothety about the curb/horizon intersection preserves its projected straight line.
    line=1176-yy; dx=xx-line
    wt=smooth((yy-820)/17)*smooth((902-yy)/19)*smooth((dx+49)/18)*smooth((34-dx)/13)
    wt*=a[:,:,3]==255
    mask=(wt>0)
    Image.fromarray(np.rint(wt*255).astype(np.uint8)).save(out/'repair-mask.png')
    results=[]
    for i,ratio in enumerate((0.68,0.61),1):
        sy=655+(yy-655)*ratio
        sx=521+(xx-521)*ratio
        assert sy[mask].min()>740 and sy[mask].max()<834
        # All donor pixels come from an opaque source patch in the same scene.
        alpha=cv2.remap(a[:,:,3],sx,sy,cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT)
        assert np.all(alpha[mask]==255)
        warped=cv2.remap(a[:,:,:3],sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        b=a.copy(); b[:,:,:3]=np.rint(a[:,:,:3]*(1-wt[:,:,None])+warped*wt[:,:,None]).astype(np.uint8)
        assert np.array_equal(a[:,:,3],b[:,:,3]); assert np.array_equal(a[~mask],b[~mask])
        p=out/f'trial-{i}.png'; Image.fromarray(b).save(p)
        assert np.array_equal(np.array(Image.open(p)),b)
        Image.fromarray(b).save(out/'repeat.png'); assert sha(p)==sha(out/'repeat.png'); (out/'repeat.png').unlink()
        for name,bg in [('day',(160,185,208)),('night',(16,27,42))]:
            v=Image.new('RGB',(620,220)); v.paste(composite(a,bg).crop((180,720,490,940)),(0,0)); v.paste(composite(b,bg).crop((180,720,490,940)),(310,0)); v.resize((1240,440)).save(out/f'{name}-trial-{i}.png')
        changed=np.any(a!=b,axis=2)
        results.append({'trial':i,'ratio':ratio,'source_y_range':[float(sy[mask].min()),float(sy[mask].max())],'changed_pixels':int(changed.sum()),'outside_mask_changes':int(np.count_nonzero(changed&~mask)),'alpha_changes':int(np.count_nonzero(a[:,:,3]!=b[:,:,3])),'sha256':sha(p),'bytes':p.stat().st_size,'full_decode':True,'repeatability':True})
    data={'source_sha256':sha(src),'mask_pixels':int(mask.sum()),'mask_sha256':sha(out/'repair-mask.png'),'mask_bytes':(out/'repair-mask.png').stat().st_size,'method':'Same-scene geometric homothety of intact curb and pavement texture, local bounded blend; preserve all other scene pixels.','trials':results}
    (out/'metrics.json').write_text(json.dumps(data,indent=2)); print(json.dumps(data,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.source,a.out)
