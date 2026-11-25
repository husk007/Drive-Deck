#!/usr/bin/env python3
"""Candidate-only rain texture replay; never writes runtime assets."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
from optimize_png_idat import optimize

MASTER_SHA = '19e0988f9bc2dade8f415789b72e7228c95b0f615b88ecfcc0ac8647d4493c9c'
EXPECTED = {
    'fine': 'd794deeed150ced091839a05ee5112e6842f3c8368732f3dfced77e75a0031ff',
    'heavy': '937199d674b6a4d316c3eb7caee6b1e7cb6d535176c59db748f43feb3fffb272',
}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('master', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    if sha(args.master.read_bytes()) != MASTER_SHA:
        raise ValueError('Unexpected artistic master bytes')
    src = np.asarray(Image.open(args.master).convert('L'))
    H, W = src.shape
    assert (W, H) == (1672, 941)
    labels, _ = ndi.label(src > 5, np.ones((3, 3)))
    sprites = []
    for i, b in enumerate(ndi.find_objects(labels), 1):
        y, x = b
        h, w = y.stop-y.start, x.stop-x.start
        mask = labels[b] == i
        if min(x.start, y.start, W-x.stop, H-y.stop) < 1 or not (15 <= h <= 110 and 2 <= w <= 50 and mask.sum() >= 30 and 1.7 <= h/w <= 5):
            continue
        data = np.where(mask, src[b]-5, 0).astype(np.uint8)
        if data.max() >= 13:
            sprites.append(data)
    assert len(sprites) == 66
    args.output.mkdir(parents=True, exist_ok=True)
    for name, seed, count, lo, hi, scale in [('fine', 641, 560, 15, 50, 1.0), ('heavy', 642, 780, 22, 90, .95)]:
        pool = [s for s in sprites if lo <= s.shape[0] <= hi]
        rng = np.random.default_rng(seed)
        a = np.zeros((H, W), np.uint8)
        for _ in range(count):
            s = pool[int(rng.integers(len(pool)))]
            data = np.clip(np.rint(s.astype(float)*scale*rng.uniform(.55, 1)), 0, 255).astype(np.uint8)
            h, w = data.shape
            x, y = int(rng.integers(W)), int(rng.integers(H))
            idx = np.ix_((np.arange(h)+y)%H, (np.arange(w)+x)%W)
            a[idx] = np.maximum(a[idx], data)
        arr = np.zeros((H, W, 4), np.uint8)
        arr[:, :, :3] = [209, 222, 236]
        arr[a == 0, :3] = 0
        arr[:, :, 3] = a
        out = args.output / f'rain-{name}-fixture.png'
        Image.fromarray(arr, 'RGBA').save(out, compress_level=6)
        raw, _ = optimize(out.read_bytes())
        out.write_bytes(raw)
        if sha(raw) != EXPECTED[name]:
            raise ValueError(f'{name} byte hash differs; inspect Pillow/zlib version and source before use')
        print(name, sha(raw))

if __name__ == '__main__':
    main()
