#!/usr/bin/env python3
"""Katowice Spodek TRUNKS, SPRING, SUMMER, AUTUMN: low shrubs in the three concrete planters, registered to BASE V2. WINTER keeps the bare twigs.

Twigs: crown of the project's own generated vegetation_tree_bare_01.png. Leaves: photographed lime foliage (ImreKiss, "Tilia cordata, Lipa2009.jpg",
Wikimedia Commons, CC BY 3.0), cut into small clumps. The shrubs are rooted in the soil seen inside the rim, so they are drawn after BASE front.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from export_hiellego_seasons import ball, down
from export_lodz_trunks import shrub
from export_mszczonow_trunks import H, W, over, save, ss
from export_town_seasons import crown, noise, season

# planter id: soil line y and shrubs in it as (x, crown width, height, mirrored, part of the bare crown used)
PLANTERS = {'planter_1': (717.6, [(250, 58, 43, 0, .66), (303, 52, 38, 1, .62), (277, 62, 50, 0, .70)]), 'planter_2': (711.6, [(1421, 36, 27, 1, .60), (1453, 33, 24, 0, .56), (1437, 38, 31, 0, .62)]), 'planter_3': (706.9, [(1611, 30, 22, 0, .56), (1639, 28, 20, 1, .54), (1625, 32, 26, 1, .60)])}


def cast(sp, y):
    out = np.zeros((H, W, 4)); box = {}
    for n, (soil, plants) in PLANTERS.items():
        v = np.zeros((H, W, 4))
        for i, (cx, w, h, f, z) in enumerate(plants):
            s = soil + (0, 0, .5)[i]
            for dx, hh, fl, sq in ((.06, .88, 1 - f, .88), (0, 1., f, 1.)): v = over(v, shrub(sp, cx + dx * w, s, w, h * hh, fl, z, sq))
        v[..., :3] *= (.50 + .36 * ss(soil, soil - 45, y))[..., None] * np.array([1.0, .90, .84]); out = over(out, v); box[n] = [int(b) for b in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()]
    out[..., 3][out[..., 3] < 5] = 0; return out, box


def foliage(ph, x, y):
    full = np.zeros((H, W, 4)); shade = np.ones((H, W)); k = 0
    for soil, plants in PLANTERS.values():
        for i, (cx, w, h, flip, _) in enumerate(plants):
            s = soil + (0, 0, .5)[i]
            for dx, dy, q in ((-.23, .40, .60), (.24, .42, .58), (.01, .56, .74)):
                b, z = ball(ph, w * q, h * q * 1.15, .10 + .0009 * w, 2100 + k); k += 1; full = over(full, down(b[:, ::-1] if flip else b, z, cx + dx * w, s - h * dy))
        x0, x1 = min(p[0] - p[1] for p in plants), max(p[0] + p[1] for p in plants); top = max(p[2] for p in plants); near = (x > x0) & (x < x1); shade = np.where(near, 1 - .40 * ss(soil - .55 * top, soil, y), shade); full[..., 3] *= np.where(near, 1 - ss(soil - .16 * top, soil + 1, y + .10 * top * noise((H, W), (1.5, 2.5), 2190 + k)), 1)
    full[..., :3] *= shade[..., None]; return full


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--tree', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); y, x = np.mgrid[0:H, 0:W] + .5
    t, box = cast(Image.open(a.tree).convert('RGBA'), y); save(t, o / 'trunks_front.png'); full = foliage(crown(Image.open(a.photo)), x, y); air = noise((H, W), 1.3, 2121) + .5 * noise((H, W), 3.2, 2122); res = {'trunks': box}
    for i, s in enumerate(('spring', 'summer', 'autumn')):
        v = season(full, s, 2130 + i, (.1, .1, .25)[i]); v[..., :3] *= dict(spring=1.02, summer=.98, autumn=.96)[s]; v[..., 3] *= ss(*dict(spring=(-.8, .2), summer=(-2.2, -1.2), autumn=(-1.1, -.1))[s], air); save(v, o / f'crowns_{s}_front.png'); res[s] = Image.open(o / f'crowns_{s}_front.png').getbbox()
    print(json.dumps(res))
