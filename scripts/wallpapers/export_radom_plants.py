#!/usr/bin/env python3
"""Radom town hall TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: two clipped round trees in the long lawn, seasonal turf of both lawns.

Two clipped trees left and right of the tower are seen in Voytek S's photo of 2006 and in the CIT Radom photo (looked at only, see vegetation_anchors.json). Order: BASE front, trunks_front, crowns_<season>_front, ground_<season>.
Stems and boughs: the project's own vegetation_tree_bare_01.png. Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Turf: BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import export_hiellego_seasons as hs
import repair_radom_base_v2 as R
from export_hiellego_trunks import CX, foot_y, tree, warp
from export_mszczonow_trunks import H, W, L, over, place, save, ss
from export_olsztyn_plants import grass
from export_skierniewice_seasons import scatter
from export_town_seasons import crown, noise, season
from export_town_surface import poly
from export_town_trunks import contact

SEASONS = ('spring', 'summer', 'autumn', 'winter')
# id, foot x, foot y, height, crown width, crown height, mirrored, warp phase, hue shift
TREES = [('tree_left', 213, 826.5, 252, 216, 166, False, 4.4, -.12), ('tree_right', 706, 827, 262, 228, 172, True, 1.6, .18)]


def lawn(base):
    """Turf of BASE front inside the two measured outlines."""
    c = base[..., :3]; m = np.maximum(poly([(x, y - (2 if y < 825 else -2)) for x, y in R.LAWN_L]), poly([(x, y - (2 if y < 815 else -2)) for x, y in R.LAWN_R])); g = ndi.gaussian_filter(c, (.6, .6, 0)); return m * np.clip((g[..., 1] - g[..., 2] - 26) / 18, 0, 1) * np.clip((g[..., 1] - g[..., 0] + 8) / 10, 0, 1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/radom-ratusz'); ap.add_argument('--tree', type=Path, default=C / 'vegetation_tree_bare_01.png'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); y, x = np.mgrid[0:H, 0:W] + .5
    base = np.asarray(Image.open(a.scene / 'base_reference.png').convert('RGBA')).astype(float); sp = tree(Image.open(a.tree)); lf = crown(Image.open(a.photo)); tr = np.zeros((H, W, 4)); anchors = []; crowns = {s: np.zeros((H, W, 4)) for s in SEASONS[:3]}
    for n, (i, fx, fy, h, cw, ch, flip, ph, hue) in enumerate(TREES):
        k = h / (foot_y - 40.); t = place(warp(sp, ph), (CX, foot_y), k, 1.0, (fx, fy), flip); bb = Image.fromarray((t[..., 3] * (y < fy - .35 * h) > 25).astype(np.uint8)).getbbox(); t = place(warp(sp, ph), (CX, foot_y), k, min(1.95, .95 * cw / (bb[2] - bb[0])), (fx, fy), flip); t[..., 3] *= np.clip(fy + .8 - y + .5 * noise((H, W), 1, 9500 + n), 0, 1)
        stem = ss(fy - .42 * h, fy - .30 * h, y); t[..., :3] = t[..., :3] * (.80 + .02 * stem[..., None]) * (1 - .22 * np.clip((x - fx) / 8, -.5, 1) * stem + .06 * noise((H, W), (5, .7), 9510 + n) * stem)[..., None]; tr = over(over(tr, contact(fx, fy, h * .045)), t); cy = fy - h + ch / 2 - 2
        b, z = hs.ball(lf, cw, ch, .31, 9520 + n); full = hs.down(b[:, ::-1] if flip else b, z, fx, cy); u = np.clip((y - cy) / (ch / 2), -1, 1); vol = (1.06 - .20 * u - .10 * np.clip((x - fx) / (cw / 2), -1, 1))[..., None]
        for s in SEASONS[:3]: v = season(full, s, 9530 + 7 * n, hue); v[..., :3] *= vol * dict(spring=.96, summer=1.0, autumn=.98)[s]; crowns[s] = over(crowns[s], v)
        anchors.append(dict(id=i, kind='drzewo liściaste o kuliście strzyżonej koronie', planting_zone='trawnik przed ratuszem', layer='trunks_front.png', trunk_foot_xy=[fx, fy], height_px=h, mirrored=flip, crown_center_xy=[fx, round(cy, 1)], sprite_bbox_xyxy=[int(q) for q in Image.fromarray((t[..., 3] > 25).astype(np.uint8)).getbbox()]))
    tr[..., 3][tr[..., 3] < 4] = 0; save(tr, o / 'trunks_front.png')
    for s in SEASONS[:3]: save(crowns[s], o / f'crowns_{s}_front.png')
    m = lawn(base) * (1 - np.clip(tr[..., 3] / 130., 0, 1) * (abs(x - TREES[0][1]) < 30)) * (1 - np.clip(tr[..., 3] / 130., 0, 1) * (abs(x - TREES[1][1]) < 30)); at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float))
    lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]; rng = np.random.default_rng(9540); spots = []
    while len(spots) < 620:
        _, fx, fy, *_r = TREES[rng.integers(2)]; u, v = fx + rng.normal(0, 85), rng.uniform(808, 848) if rng.random() < .85 else rng.uniform(848, 885)
        if 4 < u < W - 8 and not (abs(u - fx) < 7 and v < fy) and np.hypot((u - 424) / 9, (v - 826) / 10) > 1 and not 832 < v < 842: spots.append((u, v, 1.6 + .04 * (v - 808) + rng.uniform(0, 1.2)))
    for s in SEASONS:
        g = grass(base[..., :3].astype(float), m, s)
        if s == 'spring':
            r = np.random.default_rng(9550); ys, xs = np.nonzero(m > .95); d = np.zeros((H, W, 4))
            for j in r.choice(len(ys), 260, replace=False): d[ys[j], xs[j]:xs[j] + 2] = [*((226, 226, 216) if r.random() < .7 else (224, 194, 72)), r.uniform(130, 220)]
            g = over(g, d)
        if s == 'autumn': g = over(g, scatter(lv, sorted(spots, key=lambda q: q[1]), 9541, .45, .4))
        save(g, o / f'ground_{s}.png')
    print(json.dumps(dict(anchors=anchors, fallen_leaves=len(spots)), ensure_ascii=False))
