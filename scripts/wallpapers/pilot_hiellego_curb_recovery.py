"""Candidate-only Hiellego curb pilot. Supply exact normalized PNG, mask and lossless 520x620 prior detail.
No final BASE approval, no GitHub transfer, no runtime. Optional --trial2 reproduces alternate.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(source, mask, detail, out, trial2=False):
    out.mkdir(parents=True, exist_ok=True)
    assert sha(source)=='4005ce96bb3076c4a4f64189e658ed945148d060b1ac41d1e12ed8fe5a257033'
    assert sha(mask)=='9ceadf4af4674b26df6f5bcd410b805147f2607eb0370a32040f2e62523a52d7'
    assert sha(detail)=='01ada392c4241c4dfa2b5efbf444e707b9ec9ef71e9c5323155ae8378e92cd6e'
    a=np.array(Image.open(source).convert('RGBA')); m=np.array(Image.open(mask).convert('L')); d=np.array(Image.open(detail).convert('RGB'))
    b=a.copy(); v=b[631:,:520]; p=(m[631:,:520]>0)&(v[:,:,3]==255)
    assert np.array_equal(v[:,:,:3][v[:,:,3]==255],d[:310][v[:,:,3]==255])
    assert np.array_equal(v[:,:,:3][(v[:,:,3]==255)&~p],d[310:][(v[:,:,3]==255)&~p])
    v[:,:,:3][p]=d[310:][p]
    y,x=np.indices((310,520),dtype=np.float32)
    curb=np.interp(y[:,0],[0,44,110,180,245,309],[488,477,426,372,321,268])[:,None]
    road_distance=x-curb
    weight=np.clip((road_distance-7)/14,0,1)*np.clip((y-70)/25,0,1)*(m[631:,:520].astype(np.float32)/255)
    weight*=p
    shift=85+(y-70)*.19
    sx=x+shift; sy=y+631
    valid=cv2.remap((m==0).astype(np.uint8),sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_NEAREST)>0
    weight*=valid
    road=cv2.remap(a[:,:,:3],sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR)
    if trial2:
        orig_bound=np.interp(y[:,0],[0,45,75,105,110,200,203,210,310],[500,480,455,443,431,431,309,309,309])[:,None]
        orig_weight=np.clip((x-orig_bound-3)/12,0,1)
        road=np.rint(road*(1-orig_weight[:,:,None])+a[631:,:520,:3]*orig_weight[:,:,None]).astype(np.uint8)
    c=b.copy(); cv=c[631:,:520,:3]; cv[:]=np.rint(cv*(1-weight[:,:,None])+road*weight[:,:,None]).astype(np.uint8)
    assert np.array_equal(c[m==0],a[m==0]);assert np.array_equal(a[:,:,3],c[:,:,3]);assert np.array_equal(c[631:,:520][road_distance<7],b[631:,:520][road_distance<7])
    Image.fromarray(b).save(out/'recovered-opaque.png');Image.fromarray(c).save(out/'candidate.png')
    for label,sky in [('day',(160,185,208)),('night',(16,27,42))]:
        def comp(z):
            bg=Image.new('RGBA',(1672,941),sky+(255,));return Image.alpha_composite(bg,Image.fromarray(z)).convert('RGB')
        q=Image.new('RGB',(1040,310));q.paste(comp(b).crop((0,631,520,941)),(0,0));q.paste(comp(c).crop((0,631,520,941)),(520,0));q.save(out/f'{label}-curb-before-after.png')
        comp(c).resize((1000,563)).save(out/f'{label}-full.jpg',quality=95)
    metrics={'source_sha256':sha(source),'mask_sha256':sha(mask),'detail_sha256':sha(detail),'recovered_opaque_pixels':int(p.sum()),'unrecovered_partial_pixels':int(((m[631:,:520]>0)&~p).sum()),'changed_road_pixels':int(np.count_nonzero(np.any(c!=b,axis=2))),'changed_outside_mask':int(np.count_nonzero(np.any(c[m==0]!=a[m==0],axis=1))),'alpha_changes':int(np.count_nonzero(c[:,:,3]!=a[:,:,3])),'candidate_sha256':sha(out/'candidate.png'),'candidate_bytes':(out/'candidate.png').stat().st_size}
    assert np.array_equal(np.array(Image.open(out/'candidate.png')),c)
    print(json.dumps(metrics));(out/'metrics.json').write_text(json.dumps(metrics,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('source','mask','detail','out'):
        p.add_argument(key,type=Path)
    p.add_argument('--trial2',action='store_true')
    a=p.parse_args()
    run(a.source,a.mask,a.detail,a.out,a.trial2)
