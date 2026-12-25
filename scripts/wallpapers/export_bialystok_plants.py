#!/usr/bin/env python3
"""Bialystok, Branicki Palace TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: tall park trees behind the hedge wall, seasonal lawn round the basin, flower borders in the parterre, fallen leaves.

Layout after the city trail photo of the garden front (looked at only, see vegetation_anchors.json): dense trees left of the palace that get lower towards it, taller trees on the right, borders of flowers inside the clipped box.
Order: BASE back (hedge wall), trunks_back, crowns_<season>_back, BASE main, BASE front, ground_<season>. The trees stand behind the hedge wall, so their layers are already cut out by it.
Bare trees: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves of trees and borders: ImreKiss (CC BY 3.0). Fallen leaves: shared atlas, Dmitry Makeev (CC BY-SA 4.0).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_skierniewice_seasons import on, scatter
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
FOOT = 586.                                                                # hidden behind the hedge wall; the far row stands lower, so that its crowns close the view between the near stems
# layer, id, planting zone, specimen, foot x, foot y, height px, mirrored, haze, stretch, bend; autumn hue
TREES = [(('back', i, z, k, x, FOOT + (.30 * h if i.startswith('far') else 0), h, f, hz, sx, b), t) for i, z, k, x, h, f, hz, sx, b, t in [
    ('far_l1', 'park_left', 'lime', 66, 196, True, .26, 1.25, (32, 160, 1.1, 18), .2), ('far_l2', 'park_left', 'ash', 172, 178, False, .28, 1.2, (22, 340, 1.0, 10), .4), ('far_l3', 'park_left', 'lime', 258, 164, False, .28, 1.3, (34, 170, 3.3, 24), -.2),
    ('far_l4', 'park_left', 'lime', 338, 150, True, .28, 1.3, (30, 150, 5.4, -22), .1), ('far_l5', 'park_left', 'lime', 414, 150, False, .28, 1.3, (28, 190, .5, -18), -.1), ('far_l6', 'park_left', 'ash', 492, 142, True, .30, 1.2, (24, 320, 2.7, -12), .3),
    ('far_r1', 'park_right', 'lime', 1226, 142, False, .30, 1.3, (30, 180, 2.4, 22), .1), ('far_r2', 'park_right', 'lime', 1306, 156, True, .28, 1.3, (34, 140, 4.4, -20), -.2), ('far_r3', 'park_right', 'ash', 1386, 170, False, .28, 1.2, (22, 310, 2.2, -10), .4), ('far_r4', 'park_right', 'lime', 1474, 190, True, .26, 1.3, (32, 180, .7, -20), .0), ('far_r5', 'park_right', 'lime', 1572, 206, False, .26, 1.25, (34, 160, 4.0, -18), .25),
    ('ash_left_mid', 'park_left', 'ash', 382, 204, True, .14, 1.05, (24, 300, 3.6, 12), .35), ('lime_left_mid', 'park_left', 'lime', 296, 252, False, .12, 1.0, (30, 170, 2.0, 16), -.2), ('lime_left', 'park_left', 'lime', 196, 306, True, .08, 1.0, (28, 190, 4.6, -18), .15), ('ash_left_near', 'park_left', 'ash', 104, 352, False, .05, .98, (20, 330, 1.2, 10), .4), ('lime_left_near', 'park_left', 'lime', 10, 408, True, .03, .96, (28, 200, 5.2, 20), -.05),
    ('lime_right_mid', 'park_right', 'lime', 1366, 236, True, .12, 1.0, (32, 150, 1.6, 18), .2), ('ash_right', 'park_right', 'ash', 1442, 322, False, .08, .96, (22, 330, 1.4, 8), .45), ('lime_right', 'park_right', 'lime', 1534, 420, False, .04, .96, (30, 160, 3.0, 22), -.15), ('lime_right_near', 'park_right', 'lime', 1650, 486, True, .02, .96, (26, 210, 1.3, -22), .1)]]
BASIN = [(884, 652), (888, 640), (950, 632), (1012, 629.5), (1396, 629.5), (1458, 632), (1520, 640), (1524, 652), (1524, 660), (1480, 694), (1448, 695), (1444, 698), (1326, 708), (1082, 708), (964, 698), (960, 695), (928, 694), (884, 660)]


def mulch(near):
    """Bare earth of the parterre beds: brown and darker than the gravel, inside the box borders."""
    c = near[..., :3]; g = lambda v: ndi.gaussian_filter(v, 2.2); r, gr, b = (g(c[..., i]) for i in range(3)); lu = g(c @ L); y = np.mgrid[0:H, 0:W][0]
    m = (r - gr > 9) & (lu > 48) & (lu < 128) & (y > 668) & (near[..., 3] > 250) & ~((np.mgrid[0:H, 0:W][1] > 760) & (y < 745)); m = ndi.binary_opening(ndi.binary_closing(m, np.ones((3, 5)), 2), np.ones((3, 5)), 2); lab, _ = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0; m = np.isin(lab, np.flatnonzero(sz > 700)); m[742:778, 368:540] = 0; m[770:825, 1330:1432] = 0; m[-8:] = m[-9]; return m      # faded box tops and the path are not beds


def lawn(near, s):
    """Turf round the basin, recoloured by season; the stone rim stays out."""
    import repair_bialystok_base_v2 as V
    c = near[..., :3]; r, g, b = (ndi.gaussian_filter(c[..., i], .8) for i in range(3)); m = V.lawn_mask(.6, .8) * (1 - ndi.gaussian_filter(ndi.binary_dilation(V.poly(BASIN, 0) > .5, iterations=1) * 1., .5)) * ss(4, 14, g - b) * (near[..., 3] > 0); m = m * (1 - V.poly(V.STAT_R, .4))
    lu = (c @ L)[..., None]; n1, n2 = noise((H * 3, W), 26, 21)[::3], noise((H * 3, W), 7, 22)[::3]
    if s == 'spring': o = c * [1.0, 1.10, .90] + [3, 7, 0]
    elif s == 'summer': o = c * [.90, 1.04, .84]
    elif s == 'autumn': t = ss(-1.2, 2.2, n1 + .5 * n2)[..., None]; o = (c * .75 + lu * .25) * [1.04, .97, .92]; o = o * (1 - .45 * t) + lu / 96 * np.array([128, 108, 62]) * .45 * t
    else: t = (.36 + .24 * ss(-1.4, 1.4, n1 + .6 * n2))[..., None]; o = (c * .62 + lu * .38) * [.94, .92, .95] * (1 - t) + lu / 96 * np.array([122, 110, 82]) * t
    return np.dstack([o.clip(0, 255), m * 255]), m


PAL = dict(spring=[(226, 178, 40), (196, 36, 34), (236, 214, 112), (226, 178, 40)], summer=[(206, 52, 46), (232, 226, 214), (214, 112, 132), (206, 52, 46)], autumn=[(196, 128, 44), (150, 66, 58), (206, 164, 78), (142, 84, 116)])


def border(sp, bed, s, seed):
    """Low planting along the box inside the beds: photographed leaves at the size of the row, small blooms, earth left open in the middle."""
    y, x = np.mgrid[0:H, 0:W].astype(float); k = np.clip((y - 600) / 300, .1, 1.2); pad = np.pad(bed, 40, mode='edge'); d = ndi.distance_transform_edt(pad, sampling=(2.2, 1))[40:-40, 40:-40]
    n = noise((H, W), (5, 11), seed); a = ss(1.2, 3.2, d / k + 1.1 * noise((H, W), 1.8, seed + 1)) * ss(40, 34, d / k + 5 * n + 2.5 * noise((H, W), 2, seed + 2)) * ndi.gaussian_filter(bed * 1., .6); tex = np.zeros((H, W, 3)); src = sp[260:640, 380:780, :3]; lu = src @ L; src = src / np.maximum(ndi.gaussian_filter(lu, 24), 30)[..., None] * 60; g = (src @ L)[..., None]; src = g + (src - g) * .62; src = np.where(g > 88, src * (88 + (g - 88) * .35) / np.maximum(g, 1), src)
    for lo, hi, z in ((600, 740, .16), (740, 820, .24), (820, 942, .34)):         # three depth bands, leaves grow towards the viewer
        t = np.asarray(Image.fromarray(src.clip(0, 255).astype(np.uint8)).resize((round(400 * z * 1.5), round(380 * z)), Image.BOX)).astype(float); t = np.block([[[t], [t[:, ::-1]]], [[t[::-1]], [t[::-1, ::-1]]]]) if t.ndim == 2 else np.concatenate([np.concatenate([t, t[:, ::-1]], 1), np.concatenate([t[::-1], t[::-1, ::-1]], 1)], 0)
        w = (ss(lo - 14, lo + 14, y) * ss(hi + 14, hi - 14, y))[..., None]; yy = (y + 9 * noise((H, W), 60, seed + 5)).astype(int) % t.shape[0]; xx = (x + 14 * noise((H, W), 60, seed + 6)).astype(int) % t.shape[1]; tex += t[yy, xx] * w; 
    ws = sum((ss(lo - 14, lo + 14, y) * ss(hi + 14, hi - 14, y)) for lo, hi in ((600, 740), (740, 820), (820, 942))); tex /= np.maximum(ws, .05)[..., None]
    tex *= dict(spring=np.array([1.02, 1.12, .80]), summer=np.array([.86, 1.0, .74]), autumn=np.array([1.04, .96, .70]))[s]; tex *= (1 + .14 * n)[..., None]; dens = dict(spring=1., summer=1., autumn=.8)[s]; a = a * ss(-1.9 + 1.0 * (1 - dens), -1.1 + 1.0 * (1 - dens), noise((H, W), 1.2, seed + 3) + .4 * n)
    low = np.clip(np.roll(a, -3, 0) - a, 0, 1); o = np.dstack([np.full((H, W, 3), (30., 24., 18.)), 120 * ndi.gaussian_filter(low, 1.2)]); o = on(np.dstack([tex.clip(0, 255), a * 250]), o)
    rng = np.random.default_rng(seed + 9); ys, xs = np.nonzero((a > .7) & (y < H - 6) & (x > 5) & (x < W - 6)); patch = noise((H, W), (9, 26), seed + 4); p = 1 / k[ys, xs] ** 2; j = rng.choice(len(ys), dict(spring=1700, summer=1700, autumn=900)[s], replace=False, p=p / p.sum()); j = j[np.argsort(ys[j])]; fl = np.zeros((H, W, 4)); q = np.mgrid[-5:6, -5:6].astype(float)
    for i in j:
        v, u = ys[i], xs[i]; r = (.65 + 1.75 * k[v, u]) * rng.uniform(.75, 1.1); idx = int(np.clip((patch[v, u] + 1.6) / 3.2 * 4, 0, 3.99)); col = np.array(PAL[s][idx if rng.random() < .8 else rng.integers(4)], float) * rng.uniform(.80, 1.06); e = np.hypot(q[1] + rng.uniform(-.4, .4), (q[0] + rng.uniform(-.4, .4)) * (.85 if s == 'spring' else 1.25)); m = np.clip(r - e + .5, 0, 1); sh = 1 - .34 * np.clip(q[0] / max(r, 1) * .6 + q[1] / max(r, 1) * .35 + .15, -.3, 1)
        w = np.s_[v - 5:v + 6, u - 5:u + 6]; f = fl[w]; f[..., :3] = np.where(m[..., None] > 0, f[..., :3] * (1 - m[..., None]) + col * sh[..., None] * m[..., None], f[..., :3]); f[..., 3] = 235 * (m + f[..., 3] / 235 * (1 - m))
    al = fl[..., 3:] / 235.; fl[..., :3] = np.where(al > .01, fl[..., :3] / np.maximum(al, .01), 0); return on(fl.clip(0, 255), o)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/bialystok-palac-branickich'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, required=True); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--leaves', type=Path, default=D / 'shared/leaf_particles.png'); ap.add_argument('--out', type=Path); ap.add_argument('--ground-only', action='store_true'); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    behind = 1 - np.maximum(rd('terrain_far')[..., 3], rd('terrain_near')[..., 3] * (np.mgrid[0:H, 0:W][0] > 560)) / 255.; lf = crown(Image.open(a.photo)); anchors = []
    if not a.ground_only:
        s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
        p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334), {m: (x + 120, y + 90) for m, (x, y) in LIME_MARKS.items()}), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0)), {m: ((x * K + 160) * k, y * K * k + max(pad, 0)) for m, (x, y) in ASH_MARKS.items()}))
        tr = np.zeros((H, W, 4)); lay = {n: np.zeros((H, W, 4)) for n in SEASONS[:3]}
        for n, (t, turn) in enumerate(TREES):
            _, i, zone, kind, x, y, h, flip, haze, sx, b = t; src, foot, marks = SP[kind]; put = lambda v: place(bend(v, *b), foot, h / 1236., sx, (x, y), flip); v = put(src); one = v[..., 3] / 255.; v[..., :3] = v[..., :3] * (1 - haze) + BARK_HAZE * haze; tr = over(tr, v)
            c = dict(id=i, kind='wysokie drzewo parkowe', planting_zone=zone, specimen=kind, layer='trunks_back.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip, sprite_bbox_xyxy=[int(z) for z in Image.fromarray((v[..., 3] > 25).astype(np.uint8)).getbbox()])
            mx, my = marks['crown_center']; yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]]; e = np.zeros(src.shape); e[..., 3] = 255 * np.exp(-((xx - mx) ** 2 + (yy - my) ** 2) / 200.); z = put(e)[..., 3]; cy, cx = ndi.center_of_mass(z) if z.sum() > 20 else (np.nan, np.nan); c['crown_center_xy'] = [round(cx + .5, 1), round(cy + .5, 1)] if np.isfinite(cx) and 4 < cx < W - 5 else None; anchors.append(c)
            full = tree(lf, one, n, t); al = full[..., 3] / 255.; lu = full[..., :3] @ L; rel = (lu - ndi.gaussian_filter(lu * al, 6) / np.maximum(ndi.gaussian_filter(al, 6), .02)) / 26.; airy = ss(-1.75, -.75, rel + .45 * noise((H, W), 1.3, 900 + n) + .40 * noise((H, W), max(3., .05 * h), 930 + n))
            for m in SEASONS[:3]: v = season(full, m, 510 + 7 * n, turn); v[..., 3] *= airy if m == 'summer' and haze < .2 else 1; v[..., :3] = v[..., :3] * .94 * (1 - haze) + HAZE * haze; lay[m] = over(lay[m], v)
        for n, v in [('trunks_back', tr)] + [(f'crowns_{m}_back', v) for m, v in lay.items()]: v[..., 3] *= behind; save(v, o / f'{n}.png')
    near = rd('terrain_near'); bed = mulch(near); at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float)); lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    c = near[..., :3]; green = ndi.gaussian_filter(c[..., 1] - c[..., 0], 2) > 2; _, turf = lawn(near, 'autumn'); from repair_bialystok_base_v2 import poly, STAT_L, STAT_R, CONE_L, CONE_R; stop = np.maximum.reduce([poly(q, 0) for q in (BASIN, STAT_L, STAT_R, CONE_L, CONE_R)]); stop = ndi.binary_dilation(stop > .2, iterations=3); free = (~green | (turf > .5)) & ~stop & (near[..., 3] > 250); free = ndi.binary_erosion(free, np.ones((3, 3))); rng = np.random.default_rng(9600); spots = []
    while len(spots) < 900:
        x = rng.uniform(4, W - 14) if rng.random() < .5 else (rng.normal(0, 260) if rng.random() < .5 else W - abs(rng.normal(0, 280))); y = 604 + 330 * rng.beta(1, 1.5)
        if 4 < x < W - 14 and y < H - 8 and free[int(y), int(x)]: spots.append((x, y, (1.5 + .024 * (y - 600)) * rng.uniform(.75, 1.25)))
    for s in SEASONS:
        g = lawn(near, s)[0]
        if s != 'winter': g = on(border(lf, bed, s, 9700), g)
        if s == 'autumn': g = on(scatter(lv, sorted(spots, key=lambda q: q[1]), 9601, .45, .4), g)
        save(g, o / f'ground_{s}.png')
    print(json.dumps(dict(anchors=anchors, fallen_leaves=len(spots), bed_px=int(bed.sum())), ensure_ascii=False))
