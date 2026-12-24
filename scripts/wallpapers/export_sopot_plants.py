#!/usr/bin/env python3
"""Sopot pier TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: park trees of the seafront and spa square, shrubs along the promenade fence, fallen leaves on the sand.

Trees stand on the feet of the trees taken out of the master and on the small bare trees between the villas; none stands on the beach or the pier.
Order: BASE back, trunks_back, crowns_<season>_back, BASE main, trunks_front, crowns_<season>_front, BASE front, ground_<season>.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0). Shrubs: our own BASE.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_sopot_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
# id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend, autumn hue
def T(i, z, k, x, y, h, f, hz, sx, b, t, l='back'): return (l, i, z, k, x, y, h, f, hz, sx, b), t


TREES = [T('hotel_1', 'spa_square', 'lime', 1236, 545, 124, False, .17, 1.1, (30, 170, 2.0, 16), .2), T('hotel_2', 'spa_square', 'ash', 1534, 566, 172, False, .14, 1.0, (22, 320, 1.4, 8), .45), T('hotel_3', 'spa_square', 'lime', 1588, 566, 158, True, .14, 1.0, (28, 190, 4.6, -16), .0), T('behind_pavilion', 'spa_square', 'lime', 982, 560, 150, True, .16, 1.0, (30, 160, 5.4, -22), .3), T('behind_tower', 'spa_square', 'ash', 800, 560, 118, True, .20, 1.0, (22, 310, 2.2, -10), .4),
         T('small_1', 'park', 'lime', 26, 590, 126, False, .14, 1.1, (32, 160, 1.1, 18), .2), T('small_2', 'park', 'lime', 74, 590, 108, True, .15, 1.1, (26, 200, 2.7, 20), -.2), T('small_3', 'park', 'ash', 116, 590, 98, False, .16, 1.1, (22, 340, 1.0, 10), .4), T('small_4', 'park', 'lime', 158, 590, 98, True, .16, 1.1, (34, 140, 4.4, -20), .1), T('small_5', 'park', 'lime', 224, 590, 118, False, .13, 1.1, (30, 180, 2.4, 22), .35), T('small_6', 'park', 'lime', 286, 590, 100, True, .15, 1.1, (34, 170, 3.3, 24), -.1),
         T('small_7', 'park', 'ash', 398, 590, 104, True, .16, 1.0, (24, 300, 3.6, 12), .5), T('small_8', 'park', 'lime', 584, 590, 96, False, .16, 1.1, (28, 150, 5.4, -22), .15), T('small_9', 'park', 'lime', 622, 590, 122, True, .14, 1.0, (32, 150, 1.6, 18), .3), T('small_10', 'park', 'lime', 662, 590, 110, False, .14, 1.1, (30, 170, 4.0, 16), -.25),
         T('large_1', 'park', 'lime', 332, 593, 168, True, .09, 1.0, (32, 180, .7, -20), .1), T('large_2', 'park', 'ash', 462, 592, 184, False, .10, 1.0, (20, 330, 1.2, 10), .45), T('large_3', 'park', 'lime', 516, 593, 178, False, .09, 1.0, (26, 210, 1.3, -22), -.1), T('front_1', 'park', 'lime', 699, 594, 178, True, .07, 1.0, (30, 190, 2.9, 18), .25, 'front')]
TINT = {'spring': ([.86, 1.10, .50], .82, 1.22), 'summer': ([.72, 1.04, .46], .88, 1.05), 'autumn': ([1.38, .94, .40], .55, 1.04), 'winter': ([1.10, .98, .82], .62, .84)}


def shrubs(base, m, s):
    """Seasonal colour of the shrub rows cut from our own BASE."""
    t, k, g = TINT[s]; c = base[..., :3]; lu = (c @ L)[..., None]; v = (0.12 * noise((H, W), 5, 1320))[..., None]; a = np.clip(ndi.gaussian_filter(m * 1., .6) * 1.25, 0, 1) * ndi.binary_dilation(m) * ss(150, 118, lu[..., 0]); return np.dstack([((c * (1 - k) + lu * np.array(t) * k) * g * (1 + v)).clip(0, 235), a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/sopot-molo'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    ex = R.build()[2]; base = rd('base_reference'); main, front = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front')); hide = {'back': (main < 1) * (front < 1) * 1., 'front': (front < 1) * 1.}; lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = {l: np.zeros((H, W, 4)) for l in hide}; lay = {(m, l): np.zeros((H, W, 4)) for m in SEASONS[:3] for l in hide}
    for n, (t, turn) in enumerate(TREES):
        l, i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr[l] = over(tr[l], v)
        c = dict(id=i, kind='drzewo parkowe', planting_zone=zone, specimen=kind, layer=f'trunks_{l}.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 1200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z) if z.sum() > 1 else (np.nan, np.nan); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None; anchors.append(c)
        full = tree(lf, one, n, t)
        for m in SEASONS[:3]: v = season(full, m, 1310 + 7 * n, turn); v[..., :3] = v[..., :3] * .94 * (1 - haze) + HAZE * haze; lay[m, l] = over(lay[m, l], v)
    for l in hide:
        for n, v in [(f'trunks_{l}', tr[l])] + [(f'crowns_{m}_{l}', lay[m, l]) for m in SEASONS[:3]]: v[..., 3] *= hide[l]; v[..., 3][v[..., 3] < 4] = 0; save(v, o / f'{n}.png')
    m = ex['bush']; at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(8511); spots = []; stop = m | ex['pier'] | ex['sea']
    while len(spots) < 330:
        x = rng.uniform(4, 1400); y = 607 + 46 * rng.beta(1, 2.6); keep = .30 + .70 * ss(760, 660, x)
        if rng.random() < keep and not stop[int(y), int(x)]: spots.append((x, y, (1.7 + .035 * (y - 606)) * rng.uniform(.8, 1.25)))
    fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 8512, .45, .4); fall[..., 3] *= ~stop
    lp = np.zeros((H, W), np.float32)
    for n, v in enumerate(R.LAMPS): lp = np.maximum(lp, R.lamp(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), *v, 61 + n)[1])
    for s in SEASONS:
        g = shrubs(base, m, s); g = over(g, fall) if s == 'autumn' else g; g[..., 3] *= 1 - np.clip(1.2 * lp, 0, 1); g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), shrub_pixels=int(m.sum()), fallen_leaves=len(spots))))
