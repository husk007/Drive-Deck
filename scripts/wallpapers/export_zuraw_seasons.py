#!/usr/bin/env python3
"""Gdansk Crane SPRING, SUMMER, AUTUMN: foliage of the three planters on the quay, the only plants in the frame.

Leaves: photographed lime foliage (ImreKiss, "Tilia cordata, Lipa2009.jpg", Wikimedia Commons, CC BY 3.0), cut into small clumps as in export_hiellego_seasons.py.
The bare twigs belong to BASE and stay visible through and above the leaves; they are also the winter state, so WINTER needs no layer.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_seasons import ball, down
from export_mszczonow_trunks import H, W, L, over, save, ss
from export_town_seasons import crown, noise, season

RIM = 703.2                                                                # top edge of the timber boxes
SHRUBS = [(171.5, 21, 27, 0), (190.5, 22, 22, 1), (283.5, 20, 25, 1), (301.5, 22, 27, 0), (570, 20, 25, 0), (586, 20, 29, 1)]     # centre x, width, height above the rim, mirrored
BOX = [(162, 201), (274.5, 312), (562, 595)]

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    sp = crown(Image.open(a.photo)); y, x = np.mgrid[0:H, 0:W] + .5; full = np.zeros((H, W, 4))
    for n, (cx, w, h, flip) in enumerate(SHRUBS): b, z = ball(sp, w, h * 1.12, .15, 900 + n); full = over(full, down(b[:, ::-1] if flip else b, z, cx, RIM - h * .47))
    spill = np.zeros((H, W))                                               # a few leaves hang over the edge, above the railing bar
    for x0, x1 in BOX: spill = np.maximum(spill, ((x > x0) & (x < x1)) * (1.2 + 1.3 * noise((H, W), (1, 2.2), 910).clip(-1, 1)))
    full[..., 3] *= ss(.6, -.6, y - RIM - spill); q = ndi.gaussian_filter(full[..., 3], 1.2) / 255.; full[..., :3] *= (1 - .30 * ss(RIM - 9, RIM + 1, y))[..., None]; box = {}
    air = noise((H, W), 1.4, 921) + .5 * noise((H, W), 3.5, 922)
    for i, s in enumerate(('spring', 'summer', 'autumn')):
        v = season(full, s, 930 + i, (.1, .1, .25)[i]); v[..., :3] *= dict(spring=1.04, summer=1.08, autumn=1.0)[s]; v[..., 3] *= ss(*dict(spring=(-.75, .25), summer=(-2.2, -1.2), autumn=(-1.1, -.1))[s], air); save(v, o / f'ground_{s}.png'); box[s] = Image.open(o / f'ground_{s}.png').getbbox()
    print(json.dumps(box))
