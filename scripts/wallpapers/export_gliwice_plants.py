#!/usr/bin/env python3
"""Gliwice radio tower TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: trees behind the clipped hedge of the park, seasonal lawns, fallen leaves.

Layout after photos published by the city of Gliwice (looked at only): loose rows of trees round the open park, none next to the tower.
Order: BASE back, trunks_back, crowns_<season>_back, BASE main, BASE front, ground_<season>. The trees stand behind the hedge, so their layers are already cut out by it.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Turf: our own BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_gliwice_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter'); FOOT = 846.
# id, zone, specimen, foot x, height px, mirrored, haze, stretch, bend, autumn hue
TREES = [(('back', i, z, k, x, FOOT, h, f, hz, sx, b), t) for i, z, k, x, h, f, hz, sx, b, t in [
    ('far_l1', 'park_left', 'lime', 88, 58, True, .30, 1.25, (32, 160, 1.1, 18), .2), ('far_l2', 'park_left', 'ash', 196, 54, False, .30, 1.2, (22, 340, 1.0, 10), .5), ('far_l3', 'park_left', 'lime', 284, 60, False, .30, 1.3, (34, 170, 3.3, 24), -.2), ('far_l4', 'park_left', 'lime', 410, 48, True, .32, 1.3, (30, 150, 5.4, -22), .1), ('far_l5', 'park_left', 'lime', 498, 42, False, .32, 1.3, (28, 190, .5, -18), .35),
    ('far_c1', 'behind_tower', 'ash', 652, 38, False, .34, 1.3, (24, 320, 2.7, -12), .3), ('far_r1', 'park_right', 'lime', 752, 46, False, .32, 1.3, (30, 180, 2.4, 22), .5), ('far_r2', 'park_right', 'lime', 866, 54, True, .30, 1.3, (34, 140, 4.4, -20), -.1), ('far_r3', 'park_right', 'ash', 1030, 56, False, .30, 1.2, (22, 310, 2.2, -10), .4),
    ('left_1', 'park_left', 'lime', 24, 104, True, .16, 1.05, (28, 190, 4.6, -16), .1), ('left_2', 'park_left', 'ash', 150, 88, True, .18, 1.0, (24, 300, 3.6, 12), .45), ('left_3', 'park_left', 'lime', 244, 80, False, .20, 1.1, (30, 170, 2.0, 16), -.25),
    ('mid_1', 'park_right', 'lime', 922, 78, True, .20, 1.1, (32, 150, 1.6, 18), .3), ('behind_building_1', 'behind_building', 'lime', 1070, 92, False, .18, 1.0, (30, 160, 3.0, 22), -.1), ('behind_building_2', 'behind_building', 'ash', 1148, 100, True, .18, 1.0, (22, 330, 1.4, 8), .35), ('behind_building_3', 'behind_building', 'lime', 1246, 96, True, .18, 1.05, (28, 200, 5.2, 20), .15),
    ('right_1', 'park_right', 'lime', 1346, 124, False, .12, 1.0, (26, 210, 1.3, -22), .0), ('right_2', 'park_right', 'ash', 1462, 112, False, .14, 1.0, (20, 330, 1.2, 10), .5), ('right_3', 'park_right', 'lime', 1562, 138, True, .10, 1.0, (32, 180, .7, -20), .2), ('right_4', 'park_right', 'lime', 1656, 156, False, .08, 1.0, (28, 200, 2.9, 18), -.15)]]


def lawn(near, stop, s):
    """All turf of BASE front, recoloured by season."""
    c = near[..., :3]; f = lambda v: ndi.gaussian_filter(v, 1.1); r, g, b = (f(c[..., i]) for i in range(3)); y = np.mgrid[0:H, 0:W][0]; m = (g - b > 20) & (g > r + 2) & (near[..., 3] > 250) & ~stop; m = ndi.binary_closing(np.pad(m, 6, mode='edge'), np.ones((3, 5)))[6:-6, 6:-6] & ~stop & (near[..., 3] > 250); m |= (y > 885) & (np.mgrid[0:H, 0:W][1] < 1150) & ~stop
    lab, _ = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0; m = np.isin(lab, np.flatnonzero(sz > 60)); a = ndi.gaussian_filter(m * 1., .5) * (near[..., 3] > 0) * ~stop; lu = (c @ L)[..., None]; n1, n2 = noise((H * 3, W), 26, 21)[::3], noise((H * 3, W), 7, 22)[::3]
    if s == 'spring': o = c * [.98, 1.09, .92] + [2, 5, 0]
    elif s == 'summer': o = c * [.93, .99, .86]
    elif s == 'autumn': t = ss(-1.2, 2.2, n1 + .5 * n2)[..., None]; o = (c * .75 + lu * .25) * [1.02, .95, .90]; o = o * (1 - .45 * t) + lu / 96 * np.array([122, 104, 60]) * .45 * t
    else: t = (.36 + .24 * ss(-1.4, 1.4, n1 + .6 * n2))[..., None]; o = (c * .60 + lu * .40) * [.86, .85, .88] * (1 - t) + lu / 96 * np.array([108, 98, 74]) * t
    return np.dstack([o.clip(0, 255), a * 255]), m


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/gliwice-radiostacja'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    ex = R.build()[2]; main, front = rd('occlusion_main')[..., 3] / 255., rd('occlusion_front')[..., 3] / 255.; hide = (main < 1) * (front < 1) * (1 - ex['hedge']); lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        l, i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='drzewo parkowe', planting_zone=zone, specimen=kind, layer='trunks_back.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 1200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z) if z.sum() > 1 else (np.nan, np.nan); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None; anchors.append(c)
        full = tree(lf, one, n, t)
        for m in SEASONS[:3]: v = season(full, m, 1210 + 7 * n, turn); v[..., :3] = v[..., :3] * .94 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    for n, v in [('trunks_back', tr)] + [(f'crowns_{m}_back', v) for m, v in lay.items()]: v[..., 3] *= hide; v[..., 3][v[..., 3] < 4] = 0; save(v, o / f'{n}.png')
    near = rd('terrain_near'); lp, e0 = np.zeros((H, W), np.float32), np.zeros((H, W, 3), np.float32)
    for n, v in enumerate(R.LAMPS): e0, lp = R.lamp(e0, lp, *v, 850 + n)
    stop = (lp > .02) | (ex['box'] > .02); at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(8411); spots = []
    while len(spots) < 520:
        x = rng.uniform(4, W - 14); y = 850 + 80 * rng.beta(1, 1.5); keep = .25 + .75 * ss(1000, 1500, x) + .4 * ss(420, 60, x)
        if rng.random() < keep and not stop[int(y), int(x)] and y < H - 8: spots.append((x, y, (1.5 + .062 * (y - 848)) * rng.uniform(.75, 1.25)))
    fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 8412, .45, .4); fall[..., 3] *= ~stop; turf = 0
    for s in SEASONS:
        g, m = lawn(near, stop, s); turf = int(m.sum()); g = over(g, fall) if s == 'autumn' else g; g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), turf_pixels=turf, fallen_leaves=len(spots))))
