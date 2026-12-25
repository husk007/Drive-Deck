#!/usr/bin/env python3
"""Rzeszow town hall TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: one young tree in the guarded pit beside the lamp.

Agawa288's photo of the same square (looked at only, see vegetation_anchors.json) shows a single young tree with an upright oval crown there. Order: BASE front, trunks_front, crowns_<season>_front, ground_<season>.
The front hoops of the guard are part of trunks_front, copied from BASE next to the stem; ground_<season> is cut out behind the guard and the stem.
Bare tree: Horst Bechtel (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import on, scatter
from export_town_seasons import crown, noise, season
from export_town_surface import poly
from export_town_trunks import LIME_MARKS

SEASONS = ('spring', 'summer', 'autumn', 'winter')
# layer, id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend
TREE = ('front', 'tree_front', 'guarded_pit', 'lime', 724.8, 899.5, 560, False, 0., .60, (20, 210, 1.1, 6))
HOOPS = [(809.6, 813.2), (872.6, 877.0)]                                    # rows of the front hoops, measured on a 5x crop
SOIL = [(604, 896.5), (686, 888.5), (836, 895.5), (756, 906.8)]             # earth inside the curb
FACE = [(573, 898), (757, 909), (859, 897), (859, 906), (757, 921), (573, 908)]      # upright face of the curb


def guard(rd):
    """Bars and hoops of the tree guard as they are in BASE."""
    n = rd('terrain_near'); y, x = np.mgrid[0:H, 0:W] + .5; m = n[..., 3] / 255. * ss(96, 66, n[..., :3] @ L) * (x > 690) * (x < 756) * (y > 783) * (y < 897)
    lab, _ = ndi.label(m > .4, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; return m * ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz > 60)), np.ones((3, 3)))


def hoops(base):
    """Front hoops over the stem: columns of BASE left of it, mirrored to the right half."""
    o = np.zeros((H, W, 4)); x0, x1 = 717, 734
    for a, b in HOOPS:
        ya, yb = int(a) - 1, int(b) + 2; src = base[ya:yb, 708:712, :3].mean(1); q = np.clip(np.minimum(np.arange(ya, yb) + 1 - a, b - np.arange(ya, yb)), 0, 1); col = np.array([33., 34., 36.]); shine = 1 + .35 * np.exp(-((np.arange(ya, yb) + .5 - a - .9) / .7) ** 2)
        o[ya:yb, x0:x1, :3] = (col * shine[:, None])[:, None]; o[ya:yb, x0:x1, 3] = 255 * q[:, None]
    return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/rzeszow-ratusz'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); y, x = np.mgrid[0:H, 0:W] + .5
    rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); base = rd('base_reference'); _, i, zone, _, fx, fy, h, flip, _, sx, b = TREE
    sp = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); put = lambda v: place(bend(v, *b), (593, 1334), h / 1236., sx, (fx, fy), flip); t = put(sp); t[..., 3] *= np.clip(fy + .6 - y + .5 * noise((H, W), 1, 9100), 0, 1)
    t[..., :3] = (t[..., :3] - 40) * 1.12 + [52, 46, 38]; stem = ss(640, 700, y); t[..., :3] *= (1 - .10 * stem - .15 * np.clip((x - fx - 1) / 7, -.8, 1) * stem + (.075 * noise((H, W), (6, .7), 9101) + .05 * noise((H, W), (1.2, 1.6), 9102)) * stem)[..., None]; one = t[..., 3] / 255.
    d = np.exp(-(((x - fx - 3) / 13) ** 2 + ((y - fy + .5) / 2.4) ** 2)); tr = np.dstack([np.full((H, W, 3), (24., 18., 13.)), 150 * d]); tr = over(tr, t); hp = hoops(base); hp[..., 3] *= np.clip(one * 1.4, 0, 1) * (x > 719) * (x < 731.5); tr = over(tr, hp); tr[..., 3][tr[..., 3] < 5] = 0; save(tr, o / 'trunks_front.png')
    c = dict(id=i, kind='młode drzewo liściaste', planting_zone=zone, layer='trunks_front.png', trunk_foot_xy=[fx, fy], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(v) for v in Image.fromarray((t[..., 3] > 25).astype(np.uint8)).getbbox()])
    for m, (mx, my) in LIME_MARKS.items():
        yy, xx = np.mgrid[0:sp.shape[0], 0:sp.shape[1]]; e = np.zeros(sp.shape); e[..., 3] = 255 * np.exp(-((xx - mx - 120) ** 2 + (yy - my - 90) ** 2) / 72.); cy, cx = ndi.center_of_mass(put(e)[..., 3]); c[m + '_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]
    full = tree(crown(Image.open(a.photo)), one, 0, TREE); al = full[..., 3] / 255.; lu = full[..., :3] @ L; rel = (lu - ndi.gaussian_filter(lu * al, 6) / np.maximum(ndi.gaussian_filter(al, 6), .02)) / 26.; airy = ss(-1.75, -.75, rel + .45 * noise((H, W), 1.3, 9200) + .40 * noise((H, W), 22, 9210)); side = 1 + .10 * np.clip((fx - x) / 130, -1, 1)
    for s in SEASONS[:3]: v = season(full, s, 9220, .05); v[..., 3] *= airy if s == 'summer' else 1; v[..., :3] *= side[..., None]; save(v, o / f'crowns_{s}_front.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float))
    lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]; rng = np.random.default_rng(9400); spots = []; soil, face = poly(SOIL), poly(FACE)
    while len(spots) < 330:
        u, v = (fx + rng.normal(0, 62), rng.uniform(889, 907)) if rng.random() < .55 else (fx + 25 + rng.normal(0, 165), 898 + rng.normal(0, 17))
        if 500 < u < 1100 and 858 < v < 936 and face[int(v), int(u)] < .1 and face[min(int(v) + 3, H - 1), int(u)] < .1: spots.append((u, v, 2.0 + .045 * (v - 850) + rng.uniform(0, 1.4)))
    hide = np.maximum(guard(rd), np.clip((np.maximum(one, hp[..., 3] / 255.) - .35) / .4, 0, 1) * (y > 780)); near = rd('terrain_near'); lamp = near[..., 3] / 255. * ss(100, 75, near[..., :3] @ L) * (x > 430) * (x < 495)
    for s in SEASONS:
        q = 1 + .16 * noise((H, W), (.6, 1.3), 9103) + .08 * noise((H, W), (1.6, 6), 9106); wet = dict(spring=.92, summer=1.05, autumn=.90, winter=.82)[s]; g = np.dstack([np.array([92, 74, 58.]) * wet * q[..., None], soil * 235])
        if s in ('spring', 'summer'):                                         # sparse low weeds on the bark mulch
            n = noise((H, W), (.75, 1.1), 9105 + (s == 'summer')); clump = ss(-.1, 1.1, noise((H, W), (2.2, 9), 9107)); m = soil * ss(.15, .8, n) * clump * .85; col = np.array([92, 116, 50.]) if s == 'spring' else np.array([82, 98, 48.]); g = on(np.dstack([col * (1 + .22 * noise((H, W), .6, 9108))[..., None], m * 255]), g)
        if s == 'autumn': g = on(scatter(lv, sorted(spots, key=lambda q: q[1]), 9401, .45, .4), g)
        g[..., 3] *= (1 - hide) * (1 - lamp); save(g, o / f'ground_{s}.png')
    print(json.dumps(dict(anchors=[c], fallen_leaves=len(spots))))
