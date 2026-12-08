#!/usr/bin/env python3
"""Replay V2 candidate skyline correction from registered layer export; no runtime writes.
First run replay_kaszuby_registered_layers.py to a separate directory; pass it as --input.
"""
import argparse, hashlib, io, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
from optimize_png_idat import optimize
from audit_assets import check_file

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();root=args.root.resolve();src=args.input.resolve();out=args.output.resolve()
    assert src!=out and not out.is_relative_to(root/'assets') and not out.is_relative_to(root/'overlay')
    layers=[]
    for name,digest in [('terrain_far','7259c93fcb0d59335a71e3991bba30e0f0bf120f53ebbdbfcd3ac86b70f0d5a4'),('terrain_near','a7ec1f2b3b2d906a2606e26c1e54547359b9c9c033cd9c39932d1985ea3454ca'),('water','085e26c46e424ecee3af6496ed642720faa72c329332b951e004f5d90624f560')]:
        a=np.array(Image.open(src/(name+'.png')).convert('RGBA'));assert a.shape==(941,1672,4) and sha(a.tobytes())==digest,name;layers.append(a)
    far,near,water=layers;alpha=far[:,:,3];y=np.indices(alpha.shape)[0];first=np.argmax(alpha>0,axis=0)
    assert np.all((first>=267)&(first<=326))
    r,g,b=far[:,:,:3].astype(np.int16).transpose(2,0,1);excess=np.minimum(r,b)-g
    domain=(alpha>0)&(y>=first)&(y<=first+3);mask=domain&(excess>5);assert mask.sum()==2094
    corrected=far.copy()
    for yy,xx in zip(*np.where(mask)):
        start=int(first[xx])+3
        valid=[j for j in range(max(start,yy+1),int(first[xx])+10) if alpha[j,xx]==255 and excess[j,xx]<=0]
        assert len(valid)>=3
        corrected[yy,xx,:3]=np.median(far[valid[:3],xx,:3],axis=0).astype(np.uint8)
    assert sha(corrected.tobytes())=='ac0cc68621a02e809a776aa22fb62089f2bcd1c69da0ccd29a5363bfa962c071'
    assert np.array_equal(corrected[:,:,3],alpha) and np.array_equal(corrected[~mask],far[~mask])
    assert np.max(sum((a[:,:,3]>0).astype('int16') for a in [corrected,near,water]))==1
    out.mkdir(parents=True,exist_ok=False)
    buf=io.BytesIO();Image.fromarray(corrected,'RGBA').save(buf,format='PNG',optimize=True)
    data,receipt=optimize(buf.getvalue());target=out/'terrain_far.png';target.write_bytes(data)
    record={'bytes':len(data),'sha256':sha(data),'width':1672,'height':941,'alpha_min':0,'alpha_max':255}
    check=check_file(out,target.name,record,(1672,941),False);assert not check['errors'],check
    for name,digest in {'day':'a18f1948e4c86e4b3d1f5a43b364070632c9e81b33bc7452597ee0f60a172020','night':'f6d255a7a4ae6fce076c6efee168c10a106e9e307618c6c6bbf29a9335995b6c'}.items():
        raw=(root/('assets/wallpapers/shared/sky_'+name+'.png')).read_bytes();assert sha(raw)==digest
        c=ImageOps.fit(Image.open(io.BytesIO(raw)).convert('RGBA'),(1672,941),Image.Resampling.LANCZOS)
        for a in [corrected,near,water]:c=Image.alpha_composite(c,Image.fromarray(a,'RGBA'))
        c.save(out/(name+'-registered.png'),optimize=True)
    (out/'receipt.json').write_text(json.dumps({'optimizer':receipt,'audit_check_file':check,'production_ready':False},indent=2)+'\n')
    print('Candidate-only skyline replay PASS; no production readiness claimed.')
if __name__=='__main__':main()
