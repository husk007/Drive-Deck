#!/usr/bin/env python3
"""Olsztyn castle TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: park trees on both sides of the castle, slender trees between the river wall and the bridge, seasonal grass on the banks, fallen leaves.

Layout after the photo of the same view (looked at only, see vegetation_anchors.json): bare trees left of the castle, a few slim ones before the wall, tall trees on the right.
Order: BASE back, trunks_back, crowns_<season>_back, BASE main, trunks_front, crowns_<season>_front, BASE front, ground_<season>. Front trees are rooted behind the crest of the bank, so BASE front (grass, railing) covers their feet.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_olsztyn_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import on, scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
# (layer, id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend), autumn hue
TREES = [
    (('back', 'far_left', 'park_left', 'lime', 44, 606, 236, True, .24, 1.1, (30, 170, 1.1, 18)), .2),
    (('back', 'far_right_1', 'park_right', 'lime', 1340, 690, 214, False, .28, 1.25, (32, 160, 3.3, 20)), -.1), (('back', 'far_right_2', 'park_right', 'ash', 1418, 700, 262, True, .24, 1.1, (22, 330, 1.0, 10)), .4), (('back', 'far_right_3', 'park_right', 'lime', 1494, 690, 268, True, .22, 1.15, (30, 180, .7, -20)), .1),
    (('back', 'right_mid', 'park_right', 'lime', 1572, 700, 356, False, .12, 1.0, (32, 170, 2.4, 20)), -.2), (('back', 'right_ash', 'park_right', 'ash', 1640, 704, 430, False, .08, 1.0, (22, 330, 1.4, 8)), .4),
    (('front', 'left_ash', 'bank_left', 'ash', 16, 634, 392, False, .04, .96, (20, 330, 1.2, 10)), .35), (('front', 'left_lime', 'bank_left', 'lime', 112, 652, 226, True, .04, .96, (28, 190, 4.6, -16)), .0),
    (('front', 'wall_1', 'river_wall', 'ash', 696, 714, 262, True, .06, .74, (20, 330, 3.6, 10)), .3), (('front', 'wall_2', 'river_wall', 'lime', 874, 715, 196, False, .06, .78, (26, 170, 2.0, 14)), .1), (('front', 'wall_3', 'river_wall', 'ash', 1066, 715, 232, False, .06, .72, (20, 330, .6, 10)), .45), (('front', 'wall_4', 'river_wall', 'lime', 1392, 714, 204, True, .06, .85, (28, 180, 5.2, 16)), -.1),
    (('front', 'right_lime', 'bank_right', 'lime', 1662, 716, 470, True, .02, .92, (26, 210, 1.3, -20)), .1)]
# faces of masonry, steps and the path: no turf there
STONE = [[(533, 722), (690, 724), (742, 740), (742, 815), (640, 815), (600, 780), (533, 734)], [(1300, 738), (1340, 720), (1498, 720), (1502, 733), (1444, 752), (1392, 790), (1366, 815), (1300, 812)], [(164, 652), (214, 652), (296, 731), (244, 739)], [(535, 715), (1000, 711.5), (1499, 715.5), (1500, 724), (535, 726)]]

PATH = [(-2, 785), (60, 776), (150, 762), (236, 742), (300, 732), (540, 720), (540, 731), (470, 735), (400, 745), (300, 766), (200, 784), (110, 797), (0, 812), (-2, 812)]


def turf(near, rgb):
    """Coverage of grass on both banks and under the bridge."""
    c = ndi.gaussian_filter(rgb, (1.1, 1.1, 0)); y, x = np.mgrid[0:H, 0:W]; _, _, z = R.build(); gb, gr = c[..., 1] - c[..., 2], c[..., 1] - c[..., 0]
    near_stone = np.maximum(ss(50, 40, ndi.distance_transform_edt(~z['river'])), R.poly(PATH, 2)); m = np.maximum(ss(20, 32, gb) * ss(-24, -10, gr), ss(11, 21, gb) * ss(-46, -32, gr) * (1 - near_stone))
    m = m * (near > .98) * (1 - np.maximum.reduce([R.poly(p, .4) for p in STONE])) * ~(z['river'] | z['upstream'] | z['weir']) * (1 - z['bars']); m = ndi.gaussian_filter(ndi.grey_closing(m, (5, 5)) * (1 - near_stone) + m * near_stone, .5) * (1 - z['bars']); lab, _ = ndi.label(m > .3); sz = np.bincount(lab.ravel()); sz[0] = 0; return m * np.isin(lab, np.flatnonzero(sz > 90))


def grass(c, m, s):
    lu = (c @ L)[..., None]; n1, n2 = noise((H * 3, W), 34, 21)[::3], noise((H * 3, W), 8, 22)[::3]
    if s == 'spring': o = c * [.97, 1.10, .92] + [2, 7, 2]
    elif s == 'summer': t = ss(-.2, 2.2, n1 + .4 * n2)[..., None]; o = c * [.86, 1.0, .80] * (1 - .35 * t) + lu * np.array([1.12, 1.02, .55]) * .35 * t
    elif s == 'autumn': t = ss(-1.2, 2.2, n1 + .5 * n2)[..., None]; o = (c * .72 + lu * .28) * [1.04, .97, .90]; o = o * (1 - .42 * t) + lu * np.array([1.24, 1.02, .58]) * .42 * t
    else: t = (.42 + .24 * ss(-1.4, 1.4, n1 + .6 * n2))[..., None]; o = (c * .56 + lu * .44) * [.94, .92, .93] * (1 - t) + lu * np.array([1.12, 1.0, .76]) * .97 * t
    return np.dstack([o.clip(0, 255), m * 255])


def flowers(m, seed):
    """Small dandelions and daisies in the spring grass, larger towards the viewer."""
    rng = np.random.default_rng(seed); o = np.zeros((H, W, 4)); ys, xs = np.nonzero(m > .9); ok = (ys > 690) & (xs > 4) & (xs < W - 5) & (ys < H - 5); ys, xs = ys[ok], xs[ok]; patch = noise((H, W), (6, 22), seed + 1)[ys, xs]; p = ss(.0, 1.6, patch) + .02; j = rng.choice(len(ys), 620, replace=False, p=p / p.sum()); q = np.mgrid[-3:4, -3:4].astype(float)
    for i in j:
        v, u = ys[i], xs[i]; r = (.35 + .0062 * (v - 690)) * rng.uniform(.8, 1.2); a = np.clip(r - np.hypot(q[1] + rng.uniform(-.4, .4), (q[0] + rng.uniform(-.4, .4)) * 1.35) + .5, 0, 1); col = np.array([232, 196, 58.]) if rng.random() < .72 else np.array([232, 232, 222.]); w = np.s_[v - 3:v + 4, u - 3:u + 4]; o[w][..., :3] = np.where(a[..., None] > 0, col * rng.uniform(.82, 1.), o[w][..., :3]); o[w][..., 3] = np.maximum(o[w][..., 3], a * 225)
    return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/olsztyn-zamek'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--out', type=Path); ap.add_argument('--ground-only', action='store_true'); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    base = rd('base_reference'); main, front = rd('occlusion_main')[..., 3] / 255., rd('occlusion_front')[..., 3] / 255.; hide = dict(back=(main < 1) & (front < 1), front=front < 1); lf = crown(Image.open(a.photo)); anchors = []
    if not a.ground_only:
        s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
        p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
        tr = {l: np.zeros((H, W, 4)) for l in hide}; lay = {(l, m): np.zeros((H, W, 4)) for l in hide for m in SEASONS[:3]}
        for n, (t, turn) in enumerate(TREES):
            l, i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr[l] = over(tr[l], v)
            c = dict(id=i, kind='wysokie drzewo parkowe' if h > 340 else 'drzewo parkowe', planting_zone=zone, specimen=kind, layer=f'trunks_{l}.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
            mx, my = marks['crown_center']; yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((xx - mx) ** 2 + (yy - my) ** 2) / 200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z) if z.sum() > 20 else (np.nan, np.nan); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None; anchors.append(c)
            full = tree(lf, one, n, t); al = full[..., 3] / 255.; lu = full[..., :3] @ L; rel = (lu - ndi.gaussian_filter(lu * al, 6) / np.maximum(ndi.gaussian_filter(al, 6), .02)) / 26.; airy = ss(-1.75, -.75, rel + .45 * noise((H, W), 1.3, 900 + n) + .40 * noise((H, W), max(3., .05 * h), 930 + n))
            for m in SEASONS[:3]: v = season(full, m, 510 + 7 * n, turn); v[..., 3] *= airy if m == 'summer' and haze < .2 else 1; v[..., :3] = v[..., :3] * .94 * (1 - haze) + HAZE * haze; lay[l, m] = over(lay[l, m], v)
        for (n, l), v in [((f'trunks_{l}', l), v) for l, v in tr.items()] + [((f'crowns_{m}_{l}', l), v) for (l, m), v in lay.items()]: v[..., 3] *= hide[l]; save(v, o / f'{n}.png')
    c = base[..., :3]; m = turf(front, c); at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    path = (abs(c[..., 0] - c[..., 2]) < 26) & (np.mgrid[0:H, 0:W][1] < 560) & (np.mgrid[0:H, 0:W][0] > 722) & (np.mgrid[0:H, 0:W][0] < 812); path = ndi.binary_opening(path, np.ones((3, 5))); free = ndi.binary_erosion((m > .6) | path, np.ones((3, 3))) & (front > .98); rng = np.random.default_rng(9611); spots = []
    while len(spots) < 760:
        x = rng.uniform(4, W - 14); near = min(abs(x - t[0][4]) / (.5 * t[0][6]) for t in TREES if t[0][0] == 'front'); y = 640 + 280 * rng.beta(1.3, 1.6)
        if rng.random() < np.exp(-near ** 2 / 2) + .12 and free[int(y), int(x)]: spots.append((x, y, (2.0 + .024 * (y - 640)) * rng.uniform(.75, 1.25)))
    for s in SEASONS:
        g = grass(c, m, s)
        if s == 'spring': g = on(flowers(m, 9620), g)
        if s == 'autumn': g = on(scatter(lv, sorted(spots, key=lambda q: q[1]), 9612, .45, .4), g)
        save(g, o / f'ground_{s}.png')
    if anchors: (o / 'anchors.tmp').write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), fallen_leaves=len(spots), turf_px=int((m > .5).sum()))))
