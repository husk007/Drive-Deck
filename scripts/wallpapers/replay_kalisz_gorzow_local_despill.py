#!/usr/bin/env python3
"""Reversible, source-pinned RGB-only candidate repair; no production promotion."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image

CONFIG = {
    'kalisz-ratusz': ('d2f29ba462ca29692b7aa98cb92f79b4bd3a0c56bf49cabae4a5778391200d07', 'e1fa6992328da5ea08165bfd8663aa547484a4056fe0cecddf878760d83cfc53', [(1400,580,1540,680),(785,125,950,310)]),
    'gorzow-katedra': ('0ee7d3ec11e91ed78a94c199ad6aa5c977d9dab2806d755ed16a131edd809410', '5bbcdd85970571ecee558410b297bcfa8a2c4d8bb9c54b80702340c16bca926a', [(1240,635,1450,805),(940,85,1040,155),(320,725,380,800)]),
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def replay(scene, source, output):
    expected, expected_output, boxes = CONFIG[scene]
    if sha(source) != expected: raise ValueError('Wrong prior matte')
    a = np.array(Image.open(source).convert('RGBA'))
    assert a.shape == (941,1672,4)
    x = a.astype(np.int16)
    d = np.minimum(x[:,:,0],x[:,:,2])-x[:,:,1]
    roi = np.zeros(d.shape,bool)
    for l,t,r,b in boxes: roi[t:b,l:r] = True
    gate = roi & (x[:,:,3]>0) & (d>8)
    amount = np.where(gate,d,0).astype(np.float32)
    offset = np.rint(.2848*amount).astype(np.int16)
    out = x.copy()
    out[:,:,0] = x[:,:,0]-amount.astype(np.int16)+offset
    out[:,:,1] = x[:,:,1]+offset
    out[:,:,2] = x[:,:,2]-amount.astype(np.int16)+offset
    out = np.clip(out,0,255).astype(np.uint8)
    assert np.array_equal(a[:,:,3],out[:,:,3])
    assert not np.any(np.any(a!=out,axis=2)&~gate)
    Image.fromarray(out).save(output,format='PNG',optimize=True)
    if sha(output) != expected_output: raise ValueError('PNG encoding differs from verified Pillow output')
    print(sha(output))

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene',choices=CONFIG)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    replay(a.scene,a.source,a.output)
