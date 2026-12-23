#!/usr/bin/env python3
"""Gdynia Dar Pomorza TRUNKS, SPRING, SUMMER, AUTUMN: low shrubs in the two concrete planters on the quay, registered to BASE V2. WINTER keeps the bare twigs.

Twigs: crown of the project's own generated vegetation_tree_bare_01.png. Leaves: photographed lime foliage (ImreKiss, "Tilia cordata, Lipa2009.jpg",
Wikimedia Commons, CC BY 3.0), cut into small clumps. The planters stand behind the ship, so everything goes to the back plane; the near rim hides the soil.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from export_hiellego_seasons import ball, down
from export_lodz_trunks import shrub
from export_mszczonow_trunks import H, W, over, save, ss
from export_town_seasons import crown, noise, season

# planter id: rim row y and shrubs behind it as (x, crown width, height, mirrored, part of the bare crown used)
PLANTERS = {'planter_1': (774.2, [(53, 27, 22, 0, .56), (77, 25, 19, 1, .54), (65, 31, 27, 0, .60)]), 'planter_2': (774.2, [(1589, 25, 19, 1, .54), (1612, 26, 21, 0, .56), (1600, 30, 26, 1, .60)])}


def cast(sp, y):
    out = np.zeros((H, W, 4)); box = {}
    for n, (rim, plants) in PLANTERS.items():
        v = np.zeros((H, W, 4))
        for cx, w, h, f, z in plants:
            for dx, hh, fl, sq in ((.06, .88, 1 - f, .88), (0, 1., f, 1.)): v = over(v, shrub(sp, cx + dx * w, rim + 1, w, h * hh, fl, z, sq))
        v[..., :3] *= (.50 + .36 * ss(rim, rim - 25, y))[..., None] * np.array([1.0, .90, .84]); v[..., 3] *= np.clip(rim - y + .5, 0, 1); out = over(out, v); box[n] = [int(b) for b in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()]
    out[..., 3][out[..., 3] < 5] = 0; return out, box


def foliage(ph, x, y):
    full = np.zeros((H, W, 4)); shade = np.ones((H, W)); k = 0
    for rim, plants in PLANTERS.values():
        for cx, w, h, flip, _ in plants:
            for dx, dy, q in ((-.23, .34, .60), (.24, .36, .58), (.01, .54, .74)):
                b, z = ball(ph, w * q, h * q * 1.15, .10 + .0009 * w, 3100 + k); k += 1; full = over(full, down(b[:, ::-1] if flip else b, z, cx + dx * w, rim - h * dy))
        x0, x1 = min(p[0] - p[1] for p in plants), max(p[0] + p[1] for p in plants); top = max(p[2] for p in plants); near = (x > x0) & (x < x1); shade = np.where(near, 1 - .40 * ss(rim - .55 * top, rim, y), shade); full[..., 3] *= np.where(near, np.clip(rim - y + .5, 0, 1), 1)
    full[..., :3] *= shade[..., None]; return full


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--tree', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); y, x = np.mgrid[0:H, 0:W] + .5
    t, box = cast(Image.open(a.tree).convert('RGBA'), y); save(t, o / 'trunks_back.png'); full = foliage(crown(Image.open(a.photo)), x, y); air = noise((H, W), 1.1, 3121) + .5 * noise((H, W), 2.6, 3122); res = {'trunks': box}
    for i, s in enumerate(('spring', 'summer', 'autumn')):
        v = season(full, s, 3130 + i, (.1, .1, .25)[i]); v[..., :3] *= dict(spring=1.02, summer=.98, autumn=.96)[s]; v[..., 3] *= ss(*dict(spring=(-.8, .2), summer=(-2.2, -1.2), autumn=(-1.1, -.1))[s], air); save(v, o / f'crowns_{s}_back.png'); res[s] = Image.open(o / f'crowns_{s}_back.png').getbbox()
    print(json.dumps(res))
