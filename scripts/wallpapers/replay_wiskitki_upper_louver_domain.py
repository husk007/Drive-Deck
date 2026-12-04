#!/usr/bin/env python3
"""Candidate-only core mask, not BASE or LIGHT approval."""
import hashlib, sys
from pathlib import Path
import numpy as np
from PIL import Image
SOURCE = 'a2b81b9fe15e96a4ffb71d234981b2e699fa474d75f11213a831ffa63478fd7e'
PIXELS = '348f5d6c63cb5e148a5e4fc5114ad6632af41767d984ddc459f00adedfed07bb'
BOXES = [(895,217,917,288),(1325,232,1350,307)]
def largest4(eligible):
    h,w=eligible.shape
    seen=np.zeros((h,w),bool)
    best=[]
    for y in range(h):
        for x in range(w):
            if seen[y,x] or not eligible[y,x]:
                continue
            q=[(y,x)]
            seen[y,x]=True
            for yy,xx in q:
                for Y,X in ((yy,xx-1),(yy,xx+1),(yy-1,xx),(yy+1,xx)):
                    if 0<=Y<h and 0<=X<w and eligible[Y,X] and not seen[Y,X]:
                        seen[Y,X]=True
                        q.append((Y,X))
            if len(q)>len(best):
                best=q
    out=np.zeros((h,w),np.uint8)
    for y,x in best:
        out[y,x]=255
    return out
def main(src,out):
    assert hashlib.sha256(Path(src).read_bytes()).hexdigest()==SOURCE
    with Image.open(src) as im:
        im.load()
        assert im.size==(1672,941) and im.mode=='RGB'
        rgb=np.array(im,dtype=np.int32)
    mask=np.zeros((941,1672),np.uint8)
    for (x,y,X,Y),expected in zip(BOXES,[557,696]):
        r,g,b=rgb[y:Y,x:X].transpose(2,0,1)
        core=largest4(((54*r+183*g+19*b)//256<115)&(np.minimum(r,b)<=g+35))
        assert np.count_nonzero(core)==expected
        assert not (core[0].any() or core[-1].any() or core[:,0].any() or core[:,-1].any())
        mask[y:Y,x:X]=core
    assert hashlib.sha256(mask.tobytes()).hexdigest()==PIXELS
    with Path(out).open('xb') as f:
        Image.fromarray(mask).convert('1').save(f,format='PNG',optimize=True)
    with Image.open(out) as im:
        assert np.array_equal(np.array(im.convert('L')),mask)
    print(hashlib.sha256(Path(out).read_bytes()).hexdigest())
if __name__=='__main__':
    main(*sys.argv[1:])
