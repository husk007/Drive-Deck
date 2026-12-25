#!/usr/bin/env python3
"""Bielsko-Biala town hall TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: trees behind the hall at both ends, clipped evergreen shrubs of the walled beds, geraniums in the window boxes in summer, fallen leaves.

Layout after the photos listed in vegetation_anchors.json (looked at only): tall trees behind the left end, lower ones beyond the tower, a row of shrubs behind the low red wall, red geraniums on the sills.
Order: BASE back, trunks_back, crowns_<season>_back, BASE main, BASE front, ground_<season>. Shrubs: pixels of our own master. Geraniums: drawn from measured sills, no photo pixels.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import repair_bielsko_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
# (layer, id, zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend), autumn hue
TREES = [(('back', 'left_far', 'behind_hall_left', 'lime', 40, 872, 262, True, .16, 1.0, (28, 190, 4.6, -16)), .3), (('back', 'left_near', 'behind_hall_left', 'ash', -4, 874, 340, False, .08, 1.0, (20, 330, 1.2, 10)), -.05),
         (('back', 'right_1', 'beyond_tower', 'lime', 1482, 867, 196, False, .22, 1.1, (28, 180, 5.2, 16)), .1), (('back', 'right_2', 'beyond_tower', 'ash', 1566, 868, 238, True, .18, 1.0, (22, 330, 1.4, 8)), .4)]
GROUND_SILLS = [(535, 818, 40), (628, 818, 40), (740.5, 819, 38), (846, 817, 32), (1122.5, 818, 25), (1224, 820.5, 27), (1281, 821, 26), (1387, 820, 25), (367, 820.5, 19), (411, 819, 22), (299, 823, 14), (266, 825.5, 13), (237, 828, 12), (209, 830, 11), (174, 832, 9), (153, 834, 8), (118, 834, 7)]


def upper_sills():
    f = lambda p, x: float(np.interp(x, *zip(*p))); return [((a + b) / 2 - (2.5 if k in ('side', 'pavilion_side') else 0), f(q['sill'], (a + b) / 2) + 1, (b - a) * (1.15 if b - a > 15 else 1.9) + 2) for k, q in R.FACETS.items() for a, b in q['win'] if b > 1180 or b < 1160]


def geraniums():
    """Boxes of red geraniums: many small leaves below, trusses of bloom above, own shade."""
    rng = np.random.default_rng(8101); k = 6; im = Image.new('RGBA', (W * k, 330 * k)); d = ImageDraw.Draw(im); y0 = 600; e = lambda x, y, r, c: d.ellipse([(x - r) * k, (y - y0 - r * .8) * k, (x + r) * k, (y - y0 + r * .8) * k], fill=tuple(int(v) for v in c) + (255,))
    for cx, sy, w in upper_sills() + GROUND_SILLS:
        s = max(.5, min(1, w / 34)); hw = w / 2
        for n, (lo, hi, col) in enumerate((( -.5, 5.5, 'leaf'), (-6.5, 3.2, 'bloom'))):
            for _ in range(int((90 if n else 70) * w / 36 + 8)):
                u = np.clip(rng.normal(0, .5), -1, 1); y = sy + s * rng.uniform(lo, hi) * np.sqrt(max(1 - u * u * .8, .05)); x = cx + u * hw; t = rng.random(); lit = 1.12 - .06 * (y - sy) / s - .12 * u
                c = np.array([52 + 40 * t, 84 + 34 * t, 34 + 16 * t]) if col == 'leaf' or rng.random() < .13 else np.array([168 + 62 * t, 26 + 34 * t, 24 + 26 * t]); e(x, y, s * rng.uniform(.8, 1.7), np.clip(c * lit * (.80 + .25 * rng.random()), 0, 245))
    v = np.asarray(im).astype(float); v[..., :3] *= v[..., 3:] / 255.; v = v.reshape(330, k, W, k, 4).mean((1, 3)); v[..., :3] *= 255 / np.maximum(v[..., 3:], 1); o = np.zeros((H, W, 4)); o[y0:y0 + 330] = v; m = np.arange(H)[:, None]; return o


def shrubs(z):
    """Shrubs of the master cut from the plinth: soft edge, leaf colour carried to the rim, contact shade on the soil."""
    m = z['shrubs']; a = np.clip((ndi.gaussian_filter(m.astype(float), .8) - .30) / .5, 0, 1); core = ndi.binary_erosion(m, iterations=2); i = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True); c = z['shrub_rgb'][i[0], i[1]].astype(float); lu = (c @ L)[..., None]; c = lu * .22 + c * .78; c = c * np.array([.86, .93, .95]); return np.dstack([c, a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/bielsko-biala-ratusz'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    main, front = rd('occlusion_main')[..., 3] / 255., rd('occlusion_front')[..., 3] / 255.; hide = (main < 1) & (front < 1); lf = crown(Image.open(a.photo)); anchors = []
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
    tr = np.zeros((H, W, 4)); lay = {m: np.zeros((H, W, 4)) for m in SEASONS[:3]}
    for n, (t, turn) in enumerate(TREES):
        l, i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
        c = dict(id=i, kind='drzewo parkowe', planting_zone=zone, specimen=kind, layer='trunks_back.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
        mx, my = marks['crown_center']; gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z) if z.sum() > 5 else (np.nan, np.nan); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None; anchors.append(c)
        full = tree(lf, one, n, t)
        for m in SEASONS[:3]: v = season(full, m, 610 + 7 * n, turn); v[..., :3] = v[..., :3] * .94 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
    for n, v in [('trunks_back', tr)] + [(f'crowns_{m}_back', v) for m, v in lay.items()]: v[..., 3] *= hide; v[..., 3][v[..., 3] < 4] = 0; save(v, o / f'{n}.png')
    m, own, z = R.build(); ev = shrubs(z); lp, e0 = np.zeros((H, W), np.float32), np.zeros((H, W, 3), np.float32)
    for n, (x, y) in enumerate(R.LAMPS): e0, lp = R.lamp(e0, lp, x, y, 760 + n)
    ev[..., 3] *= 1 - lp; at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(8111); spots = []
    while len(spots) < 300:
        x = rng.uniform(4, W - 14); near = min(abs(x - t[0][4]) / 170 for t in TREES); y = np.interp(x, [0, 344, 345, 836, 1160, 1575, 1671], [884, 890, 901, 893, 888, 881, 876]) + 60 * rng.random() ** 1.4
        if y < H - 8 and rng.random() < np.exp(-near ** 2 / 2) + .10: spots.append((x, y, (2.6 + .07 * (y - 880)) * rng.uniform(.75, 1.25)))
    big = noise((H, W), 9, 8112); mid = noise((H, W), 1.6, 8113); TINT = dict(spring=[1.05, 1.12, .92], summer=[.92, 1.0, .92], autumn=[1.03, .97, .86], winter=[.80, .78, .84]); fall = scatter(lv, sorted(spots, key=lambda q: q[1]), 8114, .45, .4); fl = geraniums()
    for s in SEASONS:
        g = ev.copy(); lu = (g[..., :3] @ L)[..., None]; warmth = np.clip((g[..., 0] / np.maximum(g[..., 1], 1) - .82) / .3, 0, 1)[..., None] * (1 if s != 'autumn' else 0); g[..., :3] = g[..., :3] * (1 - warmth) + lu * np.array([.90, 1.10, .52]) * warmth; g[..., :3] *= TINT[s]; g[..., :3] *= (1 + .05 * np.clip(mid, -2, 2))[..., None]
        if s == 'summer': g = over(g, fl)
        if s == 'autumn': g = over(fall, g)
        g[..., 3][g[..., 3] < 3] = 0; save(g, o / f'ground_{s}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), shrub_pixels=int((ev[..., 3] > 127).sum()), window_boxes=len(upper_sills()) + len(GROUND_SILLS), fallen_leaves=len(spots))))
