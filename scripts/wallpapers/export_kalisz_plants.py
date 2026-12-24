#!/usr/bin/env python3
"""Kalisz Town Hall TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: young trees in both planters and beside the town hall, shrubs of the planters, geraniums on the sills, fallen leaves.

Young trees stand in the planters in the photo of 2024, small ones at the left corner and along the right side of the town hall in the photo of 2018.
Order: BASE main, trunks_front, crowns_<season>_front, BASE front, ground_<season>: planters, benches and lamps stand before the trees.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Geraniums: Pezot (CC BY-SA 4.0). Shrubs: our own BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_kalisz_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
X, Y = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))
# id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend, autumn hue
TREES = [(('hall_left', 'hall_left', 'lime', 461, 847, 92, False, .12, .95, (30, 180, .7, -20)), .3), (('side_1', 'hall_right', 'lime', 1168, 847, 100, True, .12, .95, (28, 190, 4.6, -16)), .1), (('side_2', 'hall_right', 'ash', 1206, 849, 118, False, .10, .95, (20, 330, 1.2, 10)), .45), (('side_3', 'hall_right', 'lime', 1246, 850, 104, False, .12, .95, (26, 210, 1.3, -22)), -.1),
         (('planter_left', 'planter_left', 'lime', 92, 872, 262, False, .0, .80, (30, 190, 2.9, 18)), .15), (('planter_right', 'planter_right', 'lime', 1572, 880, 268, True, .0, .80, (24, 210, 1.9, -14)), .35)]
TINT = {'spring': ([.86, 1.10, .50], .70, 1.16), 'summer': ([.74, 1.06, .46], .85, 1.04), 'autumn': ([1.34, .90, .50], .62, 1.06), 'winter': ([1.06, .97, .84], .55, .92)}


def flowers():
    """Geraniums of the three front windows, cut out of the photo by colour."""
    p = np.asarray(Image.open(R.PHOTO).convert('RGB')).astype(np.float32); z = np.zeros((R.N, R.N), np.float32)
    for x0, y0, x1, y1 in ((374, 1112, 494, 1172), (648, 1086, 776, 1154), (946, 1062, 1094, 1132)): z = np.maximum(z, R.pp([R.A(x0, y0), R.A(x1, y0), R.A(x1, y1), R.A(x0, y1)], 2))
    m = ((p[..., 0] - np.maximum(p[..., 1], p[..., 2]) > 30) | ((p[..., 1] - p[..., 2] > 36) & (p[..., 1] > 70))) & (z > .5); m = ndi.binary_closing(m, iterations=2); f, a = R.to_frame(p, m.astype(np.float32)); return np.dstack([f * .92, a * 255])


def shrubs(base, m, s):
    t, k, g = TINT[s]; c = base[..., :3]; lu = (c @ L)[..., None]; q = ((c * (1 - k) + lu * np.array(t) * k) * g).clip(0, 235)
    if s != 'winter': leaf = ss(.1, 1.2, noise((H, W), 1.3, 9601) + .4 * noise((H, W), 3.5, 9602) + {'spring': -.1, 'summer': .7, 'autumn': .1}[s]) * ss(26, 80, lu[..., 0]); q = q * (1 + (.22 if s != 'autumn' else .10) * leaf[..., None])
    return np.dstack([q.clip(0, 235), ndi.gaussian_filter(m * 1., .5) * m * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/kalisz-ratusz'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    ex = R.build()[2]; base = rd('base_reference'); front = rd('occlusion_front')[..., 3] / 255.; lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='młode drzewo', planting_zone=zone, specimen=kind, layer='trunks_front.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 1200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)]; anchors.append(c)
        full = tree(lf, one, n, ('front',) + t)
        for m in SEASONS[:3]: v = season(full, m, 1610 + 7 * n, turn); v[..., :3] = v[..., :3] * .96 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    for n, v in [('trunks_front', tr)] + [(f'crowns_{m}_front', lay[m]) for m in SEASONS[:3]]: v[..., 3][v[..., 3] < 4] = 0; v[..., 3][front >= 1] = 0; save(v, o / f'{n}.png')
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(9611); spots = []; st = ex['street']
    while len(spots) < 330:
        x = rng.uniform(4, W - 8); y = 852 + 84 * rng.random() ** 1.1; near = np.exp(-min(abs(x - 120), abs(x - 1560)) / 210.) if y > 895 else 0; keep = .10 + .8 * near + (.5 if (y < 862 and (430 < x < 500 or 1140 < x < 1290)) else 0)
        if st[int(y), int(x)] and rng.random() < keep: spots.append((x, y, (1.4 + .06 * (y - 848)) * rng.uniform(.75, 1.25)))
    fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 9612, .45, .4); fall[..., 3] *= st; gera = flowers()
    for s in SEASONS:
        g = shrubs(base, ex['shrub'], s)
        if s == 'autumn': g = over(g, fall)
        if s == 'summer': g = over(g, gera)
        g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), fallen_leaves=len(spots))))
