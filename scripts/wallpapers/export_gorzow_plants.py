#!/usr/bin/env python3
"""Gorzow Cathedral TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: young trees in the planters and beside the aisle, large trees on the square, shrubs, plants of the planters, fallen leaves.

Places after the photo of 2022: trees in the white planters, small trimmed trees along the aisle, large trees to the right of the tower. Species of the sprites are generic.
Order: BASE main, BASE front, trunks_front, crowns_<season>_front, ground_<season>: trees stand on the paving, cut out behind poles, signal mast, planters and shrubs.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Shrubs: our own BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_gorzow_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
X, Y = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))
# id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend, autumn hue
TREES = [(('aisle_1', 'aisle', 'lime', 513, 857, 98, False, .10, 1.0, (26, 180, .7, -14)), .3), (('aisle_2', 'aisle', 'lime', 662, 858.5, 74, True, .06, 1.0, (24, 190, 4.6, -10)), .1), (('aisle_3', 'aisle', 'lime', 693, 859, 70, False, .06, 1.0, (24, 210, 2.2, 12)), -.1),
         (('square_1', 'square', 'lime', 1082, 866, 214, True, .04, .95, (28, 190, 2.9, 18)), .15), (('square_2', 'square', 'ash', 1296, 868, 232, False, .05, .90, (22, 330, 1.2, 10)), .45), (('square_3', 'square', 'lime', 1462, 871, 252, False, .04, .92, (26, 210, 1.3, -22)), -.15), (('square_4', 'square', 'ash', 1634, 872, 226, True, .05, .92, (22, 300, 3.4, 12)), .35),
         (('planter_1', 'planters', 'lime', 735, 849, 80, False, .0, .85, (24, 200, 1.9, 8)), .2), (('planter_2', 'planters', 'lime', 833, 849, 84, True, .0, .85, (26, 180, 3.7, -10)), .5), (('planter_3', 'planters', 'lime', 901, 849, 78, False, .0, .85, (24, 220, .4, 10)), .0), (('planter_4', 'planters', 'lime', 1138.5, 850, 84, True, .0, .85, (24, 190, 5.1, -8)), .3)]
TINT = {'spring': ([.86, 1.10, .50], .70, 1.16), 'summer': ([.74, 1.06, .46], .85, 1.04), 'autumn': ([1.34, .90, .50], .62, 1.06), 'winter': ([1.06, .97, .84], .55, .92)}


def planters(base, s):
    """Low plants of the four planters: leafy texture of our own shrubs, uneven top."""
    c, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for n, (x0, y0, x1, y1) in enumerate(R.PLANTERS):
        sx, sy = 575 + (X - x0) * .9 + 4 * n, 842 + (Y - y0 + 7) * .9; t = np.dstack([ndi.map_coordinates(base[..., i], [sy, sx], order=1) for i in range(3)]); u = (X + .5 - x0) / (x1 - x0); top = y0 - (6.5 if s != 'winter' else 4) * np.clip(np.sin(np.pi * u.clip(0, 1)), 0, 1) ** .5 + 1.5 * noise((H, W), 1.3, 9650 + n); m = np.clip(Y - top, 0, 1) * np.clip(y0 + 2.2 - Y, 0, 1) * (X > x0 + 1) * (X < x1 - 1); c = np.where((m > 0)[..., None], t, c); a = np.maximum(a, m)
    v = shrubs(np.dstack([c, a * 255]), a > 0, s); v[..., 3] = a * 255; return v


def shrubs(base, m, s):
    t, k, g = TINT[s]; c = base[..., :3]; lu = (c @ L)[..., None]; q = ((c * (1 - k) + lu * np.array(t) * k) * g).clip(0, 235)
    if s != 'winter': leaf = ss(.1, 1.2, noise((H, W), 1.3, 9601) + .4 * noise((H, W), 3.5, 9602) + {'spring': -.1, 'summer': .7, 'autumn': .1}[s]) * ss(26, 80, lu[..., 0]); q = q * (1 + (.22 if s != 'autumn' else .10) * leaf[..., None])
    return np.dstack([q.clip(0, 235), ndi.gaussian_filter(m * 1., .5) * m * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/gorzow-katedra'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    ex = R.build()[2]; base = rd('base_reference'); before = np.maximum(ex['iron'], np.maximum(ex['planter'], ex['shrub'] & (X > 400)) * 1.); lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='młode drzewo', planting_zone=zone, specimen=kind, layer='trunks_front.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 1200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]; anchors.append(c)
        full = tree(lf, one, n, ('front',) + t)
        for m in SEASONS[:3]: v = season(full, m, 1610 + 7 * n, turn); v[..., :3] = v[..., :3] * .96 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    for m in SEASONS[:3]: lab, _ = ndi.label(np.maximum(lay[m][..., 3], tr[..., 3]) > 40, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 9999; lay[m][..., 3][ndi.binary_dilation(sz[lab] < 700, iterations=2) & (tr[..., 3] < 40)] = 0      # leaf clumps that hang on no twig
    for n, v in [('trunks_front', tr)] + [(f'crowns_{m}_front', lay[m]) for m in SEASONS[:3]]: v[..., 3][v[..., 3] < 4] = 0; v[..., 3] *= 1 - before; save(v, o / f'{n}.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(9611); spots = []; st = ex['street']
    roots = np.array([(t[3], t[5]) for t, _ in TREES])
    while len(spots) < 420:
        x = rng.uniform(4, W - 8); y = 852 + 84 * rng.random() ** 1.3; near = np.exp(-(np.abs(x - roots[:, 0]) / (.55 * roots[:, 1]) + max(y - 872, 0) / 22.)).max(); keep = .05 + .95 * near
        if ex['street'][int(y), int(x)] and rng.random() < keep: spots.append((x, y, (1.5 + .06 * (y - 848)) * rng.uniform(.75, 1.25)))
    fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 9612, .45, .4); fall[..., 3] *= ex['street']
    for s in SEASONS:
        g = over(shrubs(base, ex['shrub'], s), planters(base, s))
        if s == 'autumn': g = over(g, fall)
        g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), fallen_leaves=len(spots))))
