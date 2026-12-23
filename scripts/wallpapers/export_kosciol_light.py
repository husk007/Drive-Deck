#!/usr/bin/env python3
"""Zyrardow church LIGHT: glazing mask, twelve lanterns of the four candelabra, their light on the square and a soft glow, registered to BASE V3.

Only fittings painted in the frozen BASE are used; the facade has no floodlights, so it stays dark apart from its own windows.
The camera model follows from the two pairs of equal lamps: feet at rows 924 and 872, heights 389 and 196 px, lamps taken as 5 m tall.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from export_kosciol_base_depth import CONTACT, OBJECTS

L = np.array([.299, .587, .114]); H, W = 941, 1672; CX = W / 2
HY, EYE, F = 819.2, 1.35, 1000.                         # horizon row, eye height in metres, focal length in px; approximate
Y, X = np.mgrid[0:H, 0:W] + .5
# lancets and rose of the church: id -> (level, x0, x1, top of the arch, springing row, sill row)
LANCETS = {'nave_left': (1., 721.6, 751, 500.5, 522, 634), 'nave_right': (1., 926, 955.4, 500.5, 522, 634), 'aisle_left': (.85, 648.4, 669, 646, 661, 735), 'aisle_right': (.85, 1007.6, 1027.8, 646, 661, 735)}
ROSE = (839.2, 538.6, 41.6, 41.2)
# house windows: id -> (level, x0, x1, arch top, springing, sill, mullion centre or None)
HOUSE = {'house_l1': (.95, 43.6, 68.4, 748.6, 761, 817.5, 57.3), 'house_l2': (.95, 118.4, 143.4, 748.6, 761, 817.5, 131.4), 'house_l3': (0., 220.6, 226.4, 755, 762, 818, None), 'house_l4': (.75, 266.4, 273, 759.5, 767, 818.5, None), 'house_l5': (.75, 294.2, 300.4, 762.5, 769, 818.5, None),
         'house_r1': (.95, 1528.4, 1554, 748.6, 761, 817.5, 1541.6), 'house_r2': (0., 1603.6, 1629, 748.6, 761, 817.5, 1615.6), 'house_r3': (.75, 1446.6, 1451.4, 755, 762, 818, None), 'house_r4': (.75, 1399.2, 1405.2, 759.5, 767, 818.5, None), 'house_r5': (0., 1372, 1378, 762.5, 769, 818.5, None)}
# caps of the fence posts that stand in front of the house windows
CAPS = [[(57, 818.5), (57, 815), (63, 812), (68, 812), (74, 815.5), (74, 818.5)], [(132, 818.5), (132, 814.5), (136, 812.4), (140, 812.4), (144, 815), (144, 818.5)], [(1527, 818.5), (1527, 814), (1532, 812), (1537, 812), (1542, 814.5), (1542, 818.5)], [(1600, 818.5), (1600, 815), (1607, 812.4), (1614, 812.4), (1621, 815.5), (1621, 818.5)]]
# lanterns: id -> glass x0, x1 at the top, top row, x0, x1 at the bottom, bottom row, foot row of the post
LANTERNS = {'front_left_a': (175, 206.5, 599, 181.5, 199.5, 621.5, 924), 'front_left_b': (218.5, 250.5, 560, 225, 242.5, 583.5, 924), 'front_left_c': (261.5, 293.5, 597, 268, 286.5, 620, 924),
            'front_right_a': (1379, 1410.5, 595.5, 1385.5, 1403.5, 618.5, 924), 'front_right_b': (1422, 1455.5, 558, 1429.5, 1447.5, 581.5, 924), 'front_right_c': (1466, 1498, 598, 1473.5, 1491.5, 621, 924),
            'rear_left_a': (465, 479.5, 703.5, 468.5, 476.5, 716.5, 872), 'rear_left_b': (488, 503, 687.5, 491.5, 499.5, 700, 872), 'rear_left_c': (511.2, 526.2, 703.5, 514.8, 522.8, 716.5, 872),
            'rear_right_a': (1144, 1159.5, 700.5, 1147.5, 1156.5, 713, 872), 'rear_right_b': (1168, 1183.5, 683.5, 1172, 1180.5, 696, 872), 'rear_right_c': (1191.5, 1207.5, 700.5, 1195, 1203.5, 713, 872)}


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def poly(pts, k=6):
    im = Image.new('L', (W * k, H * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def arch(x0, x1, top, spring, sill, round_=False):
    u = np.linspace(-1, 1, 25); h = np.sqrt(1 - u ** 2) if round_ else 1 - np.abs(u) ** 1.7; return [((x0 + x1) / 2 + (x1 - x0) / 2 * v, spring - (spring - top) * q) for v, q in zip(u, h)] + [(x1, sill), (x0, sill)]


def windows(c, main, front):
    """Church: glass is neither pale tracery nor a dark lead. Houses: measured openings without mullion, transom and glazing bars."""
    lu = c @ L; rb = c[..., 0] - c[..., 2]; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}; med = ndi.median_filter(lu, 9); g = ss(.50, .74, lu / np.maximum(med, 1)) * (1 - ss(15, 29, rb)) * (1 - ss(112, 136, lu))
    P = {k: (q[0], poly(arch(*q[1:]))) for k, q in LANCETS.items()}; P['rose'] = (1., np.clip((1 - np.hypot((X - ROSE[0]) / ROSE[2], (Y - ROSE[1]) / ROSE[3])) * ROSE[2] + .5, 0, 1))
    Q = {}
    for k, (l, p) in P.items():
        v = ss(.44, .66, lu / np.maximum(med, 1)) * (1 - ss(26, 40, rb)) * (1 - .45 * ss(12, 24, rb)) if k.startswith('aisle') else g; hole, n = ndi.label((v < .5) & (p > .5)); size = np.bincount(hole.ravel())      # single dark pixels are texture, not leads; the red band of the aisle windows passes less light
        Q[k] = l, p * np.where(np.isin(hole, [i for i in range(1, n + 1) if size[i] <= 3]), 1, v)
    caps = np.maximum.reduce([poly(q) for q in CAPS])
    for k, (l, x0, x1, top, sp, sill, mid) in HOUSE.items():
        p = poly(arch(x0, x1, top, sp, sill, True)); bar = lambda d, w: np.clip(np.abs(d) - w / 2 + .5, 0, 1); tr = bar(Y - 768.2, 2.6) * bar(Y - 784, .9) * bar(Y - 801, .9) if mid else bar(Y - 779, 1.2) * bar(Y - 799, .8)
        if mid: tr = tr * np.where(Y < 768, 1, bar(X - mid, 3.4))
        Q[k] = l, p * tr * (1 - caps)
    for k, (l, q) in Q.items():
        q = q * main * (1 - front); lab, n = ndi.label(q > .45); size = np.bincount(lab.ravel()); q = np.where(ndi.binary_dilation(np.isin(lab, [i for i in range(1, n + 1) if size[i] >= 4])), q, 0)
        ys, xs = np.where(q > .02); m = np.maximum(m, q); lit = np.maximum(lit, q * l); per[k] = dict(level=l, bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], mask_pixels=int((q > .5).sum()))
    return m, lit, per


def lamps(c):
    lu = c @ L; return {k: poly([(a, t), (b, t), (e, u), (d, u)]) * ss(62, 92, lu) for k, (a, b, t, d, e, u, _) in LANTERNS.items()}


def sources():
    o = {}
    for k, (a, b, t, d, e, u, foot) in LANTERNS.items(): s = (foot - HY) / EYE; o[k] = np.array([((a + b) / 2 - CX) / s, EYE - ((t + u) / 2 - HY) / s, F / s])        # x, height, depth in metres
    return o


def field(px, py, pz, n):
    """Irradiance from all lanterns on points with normal n; the metal roof of a lantern cuts light above it."""
    o = 0
    for P in sources().values(): d = [P[0] - px, P[1] - py, P[2] - pz]; r = np.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2); o = o + np.clip((n[0] * d[0] + n[1] * d[1] + n[2] * d[2]) / r, 0, 1) / r ** 2 * (1 - ss(.25, .75, -d[1] / r))
    return o


def surfaces(base, pl, lamp, win):
    at = lambda foot: (lambda s: ((X - CX) / s, EYE - (Y - HY) / s, F / s + 0 * X))((foot - HY) / EYE + 0. * X); sg = np.maximum((Y - HY) / EYE, .5); ground = field((X - CX) / sg, 0, F / sg, (0, 1, 0)); up = (0, 0, -1)
    cy = np.interp(X[0], *zip(*CONTACT)); G = field(*at(836.), up)                         # church plane
    ho = np.where(X < 200, field(*at(853.), up), np.where(X < 344, field(*at(np.interp(X, [200, 337], [853, 842.5])), (1, 0, 0)), G)); ho = np.where(X > 1472, field(*at(853.), up), np.where(X > 1332, field(*at(np.interp(X, [1336, 1472], [843, 853])), (-1, 0, 0)), ho))
    house = (X < 344) | (X > 1332); roof = np.where(X < CX, np.interp(X, [0, 190, 343], [706, 706, 738]), np.interp(X, [1328, 1490, 1672], [738, 706, 706])); mn = np.where(house, ho * ss(-4, 3, Y - roof), G); mn = np.where((Y > 802) & (X > 604) & (X < 1078), np.maximum(ground * (Y > 822), G) * .8, mn)
    obj = {k: poly(OBJECTS[k], 2) for k in OBJECTS}; fr = ground * .92
    f = obj['fountain']; u = np.clip((X - 838) / np.where(Y > 861, 236, np.where(Y > 835, 40, np.where(Y > 800, 76, 36))), -1, 1); nz = np.sqrt(1 - u ** 2); cyl = field((X - CX) / ((892 - HY) / EYE), np.maximum(EYE - (Y - HY) / ((892 - HY) / EYE), 0), F / ((892 - HY) / EYE) - 1.8 * nz, (.95 * u, .3, -.95 * nz)); fr = fr * (1 - f) + np.maximum(cyl, .55 * ground * (Y > 860)) * f * 1.25
    for k, foot in dict(lamp_left=905, lamp_right=905, lamp_steps_left=865, lamp_steps_right=865).items(): fr = fr * (1 - obj[k]) + obj[k] * np.where(Y > foot - 14, field(*at(foot), (0, .5, -.6)) * .5, 0) * (Y > 800)
    for k, foot in dict(bollard_left=915, bollard_right=915, bollard_steps_left=860, bollard_steps_right=860).items(): s = 1 if 'left' in k else -1; fr = fr * (1 - obj[k]) + obj[k] * np.minimum(.6 * field(*at(foot), (.75 * s, .25, -.6)), .85 * field((X - CX) / ((foot - 27 * (foot > 900) - 8 - HY) / EYE), 0, F / ((foot - 27 * (foot > 900) - 8 - HY) / EYE), (0, 1, 0)))
    b, m, r = pl['back'], pl['main'], pl['front']; e = G * b * (1 - m) * (1 - r) + mn * m * (1 - r) + fr * r; peak = np.percentile(ground[(Y > 865) & (r > .5)], 99.5)
    e = .84 * (1 - np.exp(-1.7 * (e / peak) ** .78)) * (1 - lamp) * (1 - win) * (base[..., 3] / 255.); e = np.where(e < .010, 0, e); warm = (base[..., :3] * [1.10, .91, .66] + [8, 4, 0]).clip(0, 255); return np.dstack([warm, e * 255])


def glow(lit, lm):
    g = ndi.gaussian_filter; lp = 0
    for k, z in lm.items(): r = (LANTERNS[k][1] - LANTERNS[k][0]) / 2; lp = lp + .50 * g(z, .30 * r) + .85 * g(z, 1.1 * r) + 1.5 * g(z, 3.2 * r)
    wn = .15 * g(lit, 3) + .12 * g(lit, 10) + .08 * g(lit, 30); a = 1 - (1 - .72 * (1 - np.exp(-lp / .72))) * (1 - wn); a = np.where(a < .006, 0, a); t = (lp / np.maximum(lp + wn, 1e-6))[..., None]; return np.dstack([t * [255, 200, 120] + (1 - t) * [255, 208, 142], a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    base = np.array(Image.open(a.scene / 'base_reference.png').convert('RGBA')).astype(float); pl = {k: np.array(Image.open(a.scene / f'occlusion_{k}.png'))[..., 3] / 255. for k in ('back', 'main', 'front')}
    w, lit, per = windows(base[..., :3], pl['main'], pl['front']); lm = lamps(base[..., :3]); l = np.maximum.reduce(list(lm.values())); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255]); sf = surfaces(base, pl, l, w)
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=glow(lit, lm)).items():
        v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {k: dict(xy=[round((q[0] + q[1]) / 2, 1), round((q[2] + q[5]) / 2, 1)], xyz_m=[round(float(x), 2) for x in sources()[k]], mask_pixels=int((lm[k] > .5).sum())) for k, q in LANTERNS.items()}, 'surface_alpha_max': int(sf[..., 3].max())}))
