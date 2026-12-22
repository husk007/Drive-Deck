#!/usr/bin/env python3
"""Grodzisk: removes a stray slab of the generated master that floated above the right slope of the gable (x 805-841, y 297-327).
The clean sheet edge 45 rows lower on the same slope is cloned over it, in every layer that contained the slab or snow on it."""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROWS, DY = (296, 332), 45


def edge(alpha):
    """Half-alpha crossing of the clean slope below the slab, as x = p[0] * y + p[1]."""
    y = np.arange(340, 400); x = [np.nonzero(alpha[r, 800:940] > 127)[0].max() + 800.5 for r in y]; return np.polyfit(y, x, 1), float(np.std(np.polyval(np.polyfit(y, x, 1), y) - x))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path, required=True); a = ap.parse_args(); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')); rep = {}
    b = rd('base_reference'); p, dev = edge(b[..., 3]); H, W = b.shape[:2]; y, x = np.mgrid[0:H, 0:W]; d = x + .5 - (p[0] * y + p[1])    # columns right of the clean edge
    zone = (y >= ROWS[0]) & (y < ROWS[1]) & (x > 803) & (x < 850) & (d > -5.5); sy, sx = y + DY, x + p[0] * DY; col = b[..., :3].astype(float)
    def clone(v, order):   # premultiplied, so transparent neighbours do not tint the edge
        f = v.astype(float); f[..., :3] *= f[..., 3:] / 255; q = np.dstack([ndi.map_coordinates(f[..., i], [sy, sx], order=order, mode='nearest') for i in range(4)]); q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-6); r = v.copy(); r[zone] = q.round().clip(0, 255).astype(np.uint8)[zone]; r[r[..., 3] == 0] = 0; return r
    out = {n: clone(rd(n), 1 if n != 'wetness_mask' else 0) for n in ('base_reference', 'architecture', 'occlusion_main', 'snow_cover_back', 'wetness_mask')}
    for n, v in out.items(): o = rd(n); c = (o != v).any(2); rep[n] = {'changed_px': int(c.sum()), 'bbox': [int(np.nonzero(c.any(0))[0].min()), int(np.nonzero(c.any(1))[0].min()), int(np.nonzero(c.any(0))[0].max()), int(np.nonzero(c.any(1))[0].max())]}; Image.fromarray(v).save(a.out / f'{n}.png', optimize=True)
    print(json.dumps({'edge': [round(float(t), 4) for t in p], 'edge_std_px': round(dev, 3), **rep}))
