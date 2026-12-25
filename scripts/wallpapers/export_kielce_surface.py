#!/usr/bin/env python3
"""Kielce palace SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front (paving, lawns), ground_<season>, snow_cover_front. The loggia, the arcades and the panes stay dry and free of snow. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_kielce_base_v2 as R
from export_hiellego_surface import ledge
from export_kielce_light import ARCHES, D
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim

G = Ground(816., 1.7, 1400.)
dn = lambda p: [(x, y + D) for x, y in p]
FOOT = np.interp(X, R.FOOT[0], np.array(R.FOOT[1]) + D)
# ledges on the untouched master: tower cornices, string courses, loggia entablature, wall crests, plinth of the portal
COURSES = [([(191, 538), (221, 524.5), (325, 524.5), (392, 539.5)], 2.2), ([(1217, 507), (1284, 487.5), (1404, 484), (1453, 498.5)], 2.6), ([(636, R.SLAB(636) - 5), (997, R.SLAB(997) - 5)], 2.4), ([(389, 597), (460, 597)], 2.4), ([(1194, 583), (1222, 583)], 2.2),
           ([(414, 589.4), (434, 589.4)], 1.4), ([(390, 648), (460, 649.5)], 1.6), ([(1194, 642.5), (1221, 642)], 1.6), ([(398.5, 748.6), (450.5, 748.6)], 1.3)]
SILLS = [(674, 742, 645), (779, 852, 643.5), (887, 963, 641.5), (253, 294, 639.8), (344, 370, 646), (253, 294, 774), (345, 371, 775.5), (256, 292, 500.5), (1319, 1366, 625), (1319, 1366, 778.5), (1321, 1365, 459)]
PATHS = [([(818, 852), (822, 900), (840, 960)], 1.5), ([(424, 853), (560, 872), (800, 905)], .8), ([(1400, 866), (1180, 872), (840, 890)], .9)]


DORMERS = [(655, 0), (818, -6), (983, -11)]                                                     # axis, row shift against the first one
ROOFS = [[(449, 545), (651, 391), (680, 388), (1022, 368), (1046, 385), (1206, 520)], [(-2, 600), (197, 637), (235, 692), (-2, 664)], [(1448, 603), (1674, 458), (1674, 527), (1590, 572), (1386, 674)]]


def copper(c, om):
    """Sheet copper: roof planes by outline, helmets by colour."""
    g = lambda v: ndi.gaussian_filter(v, .8); d = g(c[..., 1] - c[..., 0]); helm = ((X > 186) & (X < 398) & (Y < 462)) | ((X > 1208) & (X < 1464) & (Y < 402)); m = (d > 1) & (om > .5) & helm; m = ndi.binary_opening(ndi.binary_closing(np.pad(m, 9), np.ones((7, 7)))[9:-9, 9:-9], np.ones((3, 3))); lab, _ = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0
    roof = np.maximum.reduce([poly(p) for p in ROOFS]); lu = g(c @ L); wall = (g(c[..., 0] - c[..., 2]) > 24) & (lu > 128); wall = ndi.binary_dilation(ndi.binary_opening(wall, np.ones((4, 4))), np.ones((5, 5))); gutter = ndi.binary_opening(lu < 40, np.ones((2, 14))); roof = roof * (1 - ndi.gaussian_filter((wall | gutter) * 1., .5))
    for x, k in DORMERS: roof = roof * (1 - poly([(x + u, v + k) for u, v in ((-29, 529), (-28, 472), (-34, 466), (-20, 446), (0, 428), (20, 446), (39, 468), (31, 474), (31, 529))]))
    gable = ndi.gaussian_filter(ndi.binary_opening((d > 4) & (Y > 420) & (Y < 470) & (abs(((X - 655 + 81) % 164) - 81) < 38) & (X > 610) & (X < 1025), np.ones((2, 2))) * 1., .5); roof = np.maximum(roof, gable)
    return np.maximum(ndi.gaussian_filter(np.isin(lab, np.flatnonzero(sz > 260)) * 1., .5), roof) * om


def lantern(): y = Y - D; return ((abs(X - 290) < 64) & (y < 374)) | ((abs(X - 1330) < 78) & (y < 301))


def dry_area(): return np.maximum.reduce([poly(p) for p in ARCHES])


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; hp = lu - ndi.gaussian_filter(lu, (3, 3)); wind = noise((H, W), (10, 20), 8801) + .5 * noise((H, W), (4, 7), 8802); la = lantern()
    cu = copper(c, om); flare = cu * (((X < 392) & (X > 190) & (Y < 432 + D)) | ((X > 1212) & (X < 1460) & (Y < 380 + D))) * (1 - la); main = cu * (1 - la) * (1 - (flare > 0)); seam = ss(-4, -16, hp)
    A = merge(A, main * np.clip(.95 - .30 * seam - .26 * ss(.9, 2.2, wind), 0, 1), .94 + .004 * np.clip(hp, -18, 8) + .018 * wind); A = merge(A, flare * np.clip(.80 - .30 * seam - .5 * ss(.1, 1.7, wind), 0, 1), .93 + .004 * np.clip(hp, -18, 8))
    steep = (cu * la + (ob > 0) * ob) * np.clip(.62 * ss(6, 26, hp + 10 * wind) + .0, 0, 1); A = merge(A, steep * .8, .94 * one)
    for m, k in ((ob, .92), (om, .95)): r = ndi.grey_opening(rim(m, 3, 1), (1, 3)) * (Y < 700); A = merge(A, np.clip(1.3 * ndi.gaussian_filter(r, .4), 0, 1) * m * k, .97 * one)
    # heads of dormers, crowns of the lantern cornices: dark lines under lit metal are left alone; ledges are measured
    peds = list(R.HOODS); n = 0
    for key, cx in R.NEW: (a, b, y0, _), (fa, fb), _ = R.OLD[key]; half = (b - a) / 2 * R.NARROW - .5; dy = (-.012 if key[0] == 'L' else -.022 if key[0] == 'R' else 0) * (cx - (fa + fb) / 2); peds.append((cx - half, y0 + 2.2 + dy, cx + half, y0 + 1.2 + dy, 6.2))
    lip = ndi.grey_dilation(np.maximum(om, ob), (5, 1))
    for xa, ya, xb, yb, h in peds:
        at = lambda t, v: (xa + (xb - xa) * t, ya + (yb - ya) * t - v)
        for p in ([at(-.02, -.4), at(.43, h - .2)], [at(.57, h - .2), at(1.02, -.4)], [at(.20, 1.0), at(.80, 1.0)]): n += 1; a, s = ledge(dn(p), 1.5 if h < 8 else 2.0, .6, 8810 + n); A = merge(A, a * lip * .94, s)
    for p, t in COURSES + [([(a, y), (b, y - .5)], 1.7) for a, b, y in SILLS]: n += 1; a, s = ledge(dn(p), t, .6, 8810 + n); A = merge(A, a * lip * .95, s)
    for i, (x, _) in enumerate(((656, 0), (761, 0), (869, 0), (980, 0))): a, s = ledge(dn([(x - 3, R.SLAB(x) - 8.5), (x + 3, R.SLAB(x) - 8.5)]), 1.2, .4, 8900 + i); A = merge(A, a * .9, s)
    return A[0] * (1 - np.minimum(1.5 * glass, 1)) * (1 - of) * (1 - dry_area()), A[1]


def flat(rd):
    near = rd('terrain_near')[..., 3] / 255.; turf = rd('ground_winter'); c = rd('base_reference')[..., :3]; from_base = ndi.gaussian_filter(c, (1, 1, 0)); g = np.clip((from_base[..., 1] - from_base[..., 2] - 30) / 14, 0, 1) * np.clip((from_base[..., 1] - from_base[..., 0] + 18) / 10, 0, 1) * near * (Y > 866); lab, _ = ndi.label(g > .4); sz = np.bincount(lab.ravel()); sz[0] = 0; lawn = g * ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz > 3000)), iterations=2)
    plants = turf[..., 3] / 255. * (Y < np.where(X < 640, 874.5, np.where(X < 1165, 860, np.where(X < 1455, 885, 0)))) * (turf[..., 3] > 120); d = ndi.distance_transform_edt(lawn < .5); kerb = near * (d > .5) * (d < 17) * (Y > 872) * (c @ L < 400); return near, lawn, np.clip(plants, 0, 1), kerb


def front(rd):
    near, lawn, plants, _ = flat(rd); lu = rd('base_reference')[..., :3] @ L; hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); depth = ss(848, 900, Y); rel = G.relief(8850, ((3.6, .055), (1.4, .035), (.6, .020))); A = np.zeros((H, W)), np.ones((H, W)); lawn1 = ndi.binary_fill_holes(lawn > .5)
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.85, .6, .6))]) * (1 - lawn); prints = ss(-.2, 1., G.field(.7, 8853) + .5 * G.field(1.4, 8854)); thin = ss(.7, 2.1, G.field(5., 8855) + .7 * G.field(1.7, 8856)) * (1 - lawn); joint = ss(-3, -15, hp) * depth * (1 - lawn)
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint; tips = ss(1.35, 2.2, noise((H, W), (.9, 1.0), 8857) + .4 * noise((H, W), (3, 9), 8858)); cover = cover - lawn * .20 * tips; edge = ss(-.5, 3, Y - FOOT + 1.0 * noise((H, W), (1, 9), 8859))
    A = merge(A, near * (.62 + .38 * edge) * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) * (1 - lawn) - .03 * thin)
    # shaded riser of the kerb under the raised lawn
    lo = np.zeros((H, W)); lo[5:] = lawn[:-5]; riser = np.clip(ndi.gaussian_filter(np.clip(ndi.shift(lawn, (9, 0), order=0) - ndi.shift(lawn, (3, 0), order=0), 0, 1) * near, .6), 0, 1); A = A[0] * (1 - .55 * riser), A[1]
    gw = rd('ground_winter'); body = plants; A = A[0] * (1 - np.clip(1.2 * body, 0, 1)), A[1]; v = gw.copy(); v[..., 3] = body * 255; a, s = clumps(v, -.25, .9, 2.2); up = ndi.gaussian_filter(np.clip(body - ndi.shift(body, (4, 0), order=1), 0, 1), .6); A = merge(A, np.clip(.80 * a + 1.15 * up, 0, 1) * body * .96, s); return A


TYPES = {'paving': ((0, 120, 255), .85), 'grass': ((60, 170, 60), .55), 'stone': ((90, 160, 220), .60), 'plaster': ((220, 205, 150), .55), 'roof_sheet': ((90, 90, 110), .80)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); near, lawn, _, kerb = flat(rd); dry = np.maximum(rd('windows_mask')[..., 3] / 255., dry_area() * om); cu = np.maximum(copper(c, om), ob); g = ndi.gaussian_filter
    stone = om * np.maximum(ss(46, 60, g(c[..., 0] - c[..., 2], 1)) * (1 - cu), np.maximum((Y > FOOT - 14) * 1., poly(dn([(636, 670), (997, 667), (997, 826), (636, 826)])))); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('plaster', np.maximum(om, ob)), ('stone', stone), ('roof_sheet', cu), ('paving', near), ('stone', kerb), ('grass', lawn)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/kielce-palac-biskupow')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); g = rd('windows_mask')[..., 3] > 127; al = np.maximum(rd('base_reference')[..., 3], rd('ground_winter')[..., 3]); up = ndi.maximum_filter(al, (11, 5))
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_in_arcades_px': int(((sb[..., 3] > 25) & (dry_area() > .9)).sum()), 'snow_over_5px_above_base_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}))
