#!/usr/bin/env python3
"""Opole SPRING, SUMMER, AUTUMN, WINTER: low planting of the two stone planters beside the monument. No trees stand in the frame (see qa of opole-ratusz:TRUNKS), so there are no trunks and crowns.

Leaves are the planting painted in our own master, taken out of BASE and recoloured by season; blooms are drawn in drifts over it. No photo pixels.
Order: BASE back, main, front, ground_<season>. Benches, bins and the plinth in front of the beds are left out of the layer.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_opole_base_v2 as R
from repair_bialystok_base_v2 import H, W, X, Y, LUM, matte, noise, poly

SEASONS = ('spring', 'summer', 'autumn', 'winter')
LEAF = dict(spring=(1.00, 1.16, .62), summer=(.86, 1.06, .56), autumn=(1.08, .98, .62), winter=(1.06, .98, .80))
GAIN = dict(spring=1.12, summer=1.0, autumn=.98, winter=.86)
PAL = dict(spring=[(232, 190, 52), (238, 232, 214), (120, 92, 158), (232, 190, 52)], summer=[(198, 44, 44), (226, 104, 124), (236, 228, 214), (198, 44, 44)], autumn=[(140, 84, 122), (198, 132, 52), (168, 104, 140), (150, 62, 54)])
COUNT, RISE = dict(spring=620, summer=760, autumn=520, winter=0), dict(spring=4.5, summer=6., autumn=5., winter=2.)


def build(c, bed, s):
    """bed: soil weight of BASE. The foliage rises a few pixels over the far rim of the stone and never covers what stands in front."""
    stop = np.maximum.reduce([poly(p, 0) for p in R.FURN + [R.PLINTH]]); stop = ndi.gaussian_filter(np.where(bed > .5, 0, stop), .4); rise = RISE[s]; top = 0; n = noise(1.6, 81)
    for k in range(int(np.ceil(rise + 2)) + 1): top = np.maximum(top, np.roll(bed, -k, 0) * np.clip(rise + 1.4 * n - k + .5, 0, 1))
    a = np.clip(top, 0, 1) * (1 - np.clip(stop * 1.4, 0, 1)); a *= np.clip(1.25 - .5 * (noise(1.1, 82) > (1.5 if s != 'winter' else .75)), 0, 1)
    i = ndi.distance_transform_edt(~(bed > .85), return_distances=False, return_indices=True); src = c[i[0], i[1]]; up = ndi.shift(src, (-rise * .6, 0, 0), order=1, mode='nearest'); l = (up @ LUM); l = 74 + (l - ndi.gaussian_filter(l, 14)) * 1.5
    col = np.clip(l * GAIN[s] * (1 + .10 * noise(7, 83)), 16, 170)[..., None] * np.array(LEAF[s]); below = np.clip(np.roll(a, -4, 0) - a, 0, 1); col *= (1 - .35 * np.clip(ndi.gaussian_filter(1 - np.roll(a, -3, 0), 1), 0, 1) * (a > 0))[..., None]
    o = np.dstack([col.clip(0, 255), a * 255]); rng = np.random.default_rng(8400); ys, xs = np.nonzero(a > .75)
    if COUNT[s]:
        drift = noise(16, 85); j = rng.choice(len(ys), COUNT[s], replace=False); j = j[np.argsort(ys[j])]; q = np.mgrid[-4:5, -4:5].astype(float)
        for i in j:
            v, u = ys[i], xs[i]
            if not (5 < v < H - 5 and 5 < u < W - 5): continue
            r = (1.15 + .030 * (v - 862)) * rng.uniform(.75, 1.2); idx = int(np.clip((drift[v, u] + 1.4) / 2.8 * 4, 0, 3.99)); f = np.array(PAL[s][idx if rng.random() < .85 else rng.integers(4)], float) * rng.uniform(.80, 1.05); e = np.hypot(q[1] + rng.uniform(-.4, .4), (q[0] + rng.uniform(-.4, .4)) * 1.2); m = np.clip(r - e + .5, 0, 1) * .94; sh = 1 - .32 * np.clip(q[0] / r * .6 + q[1] / r * .3 + .1, -.3, 1)
            w = np.s_[v - 4:v + 5, u - 4:u + 5]; k = o[w]; k[..., :3] = k[..., :3] * (1 - m[..., None]) + f * sh[..., None] * m[..., None]; k[..., 3] = np.maximum(k[..., 3], 255 * m * (1 - np.clip(stop[w] * 1.4, 0, 1)) * (ndi.maximum_filter(a[w], 3) > .1))
    o[o[..., 3] < 3] = 0; return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/opole-ratusz')); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    c, _ = matte(np.array(Image.open(R.SRC).convert('RGB')).astype(np.float32)); bed = R.build()[2]['bed']; r = {}
    for s in SEASONS: v = build(c, bed, s).round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(a.out / f'ground_{s}.png', optimize=True); r[s] = dict(pixels=int((v[..., 3] > 0).sum()), bbox=Image.fromarray(v[..., 3]).getbbox(), blooms=COUNT[s])
    print(json.dumps(r))
