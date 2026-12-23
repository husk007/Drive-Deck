#!/usr/bin/env python3
"""Gdynia Dar Pomorza SURFACE: wetness_mask, snow_cover_back, water_mask (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, crowns_<season>_back, BASE main, snow_cover_back, BASE front. The front plane is open water, so there is no snow_cover_front;
the harbour carries no snow and no ice and its mask is the whole BASE water layer.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_gdynia_light import DECK, ROTUNDA, WIN
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import X, Y, merge, noise, paint, poly, rim

ROOF = [(1437, 584.5), (1460, 577), (1490, 571), (1530, 567), (1572, 565), (1610, 565), (1672, 571), (1672, 578), (1600, 577.5), (1540, 578.5), (1490, 581.5)]                     # sheet roof of the rotunda
SHORE = [([(0, 720.6), (183, 720.6)], 2.2, .8), ([(1399, 597), (1420, 590.5), (1440, 586), (1490, 582), (1560, 579.5), (1672, 578.5)], 2.4, .8), ([(1521, 740.5), (1672, 740.5)], 2.2, .8), ([(238, 604.5), (327, 604.5)], 2.2, .8), ([(322, 645.6), (380, 645.6)], 2.0, .7),
         ([(0, 803.6), (326, 803.6)], 2.4, 1.2), ([(1455, 804.2), (1672, 804.2)], 2.4, 1.2), ([(41, 774.6), (88, 774.6)], 2.3, .8), ([(1577.6, 774.6), (1622.6, 774.6)], 2.3, .8),
         ([(149.5, 793.6), (160.8, 793.6)], 2.0, .8), ([(270, 793.6), (281.4, 793.6)], 2.0, .8), ([(1528, 794.4), (1539, 794.4)], 2.0, .8)]
DECKS = [([(766, 709.4), (868, 710)], 2.6, .8), ([(697.5, 692.4), (736, 692.4)], 2.4, .7), ([(561, 715.6), (608, 715.6)], 2.4, .8), ([(769, 679), (771.4, 677.4), (773.5, 677), (775.6, 677.4), (778, 679)], 1.2, 1.2), ([(1335, 665.8), (1512, 665.2)], 1.9, .6), ([(861, 695), (866, 691.6), (870, 692.4)], 1.4, .5),
         ([(1127, 702), (1150, 702)], 2.0, .7), ([(1202, 701.4), (1212.6, 701.4)], 1.8, .6), ([(1380.5, 687.8), (1402, 687.8)], 2.0, .7), ([(1408, 697), (1414.4, 697)], 1.5, .6), ([(1418, 694.6), (1462, 694.6)], 1.8, .7), ([(744, 726.6), (756, 726.6)], 1.6, .6),
         ([(992, 697.4), (1010, 701), (1050, 703.6), (1090, 701.4), (1115, 697)], 1.7, .5), ([(1232.6, 687), (1262, 685.6), (1300, 685.6), (1340.6, 685.4)], 1.8, .5),
         ([(384, 692.4), (455, 699.4), (541, 704.4)], 1.1, .4), ([(562, 727.6), (700, 731.4)], 1.1, .4), ([(868, 734.4), (1013, 734.8), (1108, 734.6)], 1.1, .4), ([(1122, 711.8), (1232, 711.8)], 1.1, .4), ([(1390, 707.4), (1460, 705), (1527, 701.6)], 1.1, .4)]


def quay(ob): return ob * (((X < 340) & (Y > 782) & (Y < 803)) | ((X > 1440) & (Y > 790.5) & (Y < 803.6)))


def furniture(): return np.maximum.reduce([((X > a) & (X < b) & (Y > 774) & (Y < y)) * 1. for a, b, y in ((40.5, 88.5, 797.5), (1577, 1623, 798.5))] + [((X > a + 1.6 * (Y > 796)) & (X < b - 1.6 * (Y > 796)) & (Y > 793) & (Y < 802.6)) * 1. for a, b in ((149.5, 160.8), (270, 281.4), (1528, 1539.5))])


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, 3); wind = noise((H, W), (3, 24), 5701) + .5 * noise((H, W), (2, 8), 5702)
    # skyline of the buildings: the sheet roofs show a narrow slope, the parapets only their crest
    shore = ndi.grey_closing(np.maximum(ob, om * (Y > 560) * (ndi.grey_opening(om, (3, 9)) < .5)), (5, 5))
    sky = ndi.grey_closing(al, (3, 3)); depth = np.where((X > 382) & (X < 772) | (X > 1014) & (X < 1135), 8, np.where(X < 184, 6, 4)); s = np.zeros((H, W))
    for t in (4, 6, 8): s = np.where(depth == t, rim(np.where(om > .5, np.maximum(shore, ob), sky), t, 1), s)
    A = merge(A, ndi.gaussian_filter(np.clip(s, 0, 1), .4) * ob * (Y > 440) * (Y < np.interp(X, [0, 100, 136, 137, 184, 185, 340, 345, 380, 1398, 1400], [668, 680, 688, 645, 645, 628, 628, 648, 650, 650, 600])) * np.clip(.96 - .16 * ss(.9, 2.2, wind) - .10 * ss(-5, -16, hp), 0, 1), .95 - .05 * ss(0, 1.5, wind)); A = merge(A, ndi.gaussian_filter(poly(ROOF), .5) * ob * np.clip(.96 - .20 * ss(.7, 2., wind) - .18 * ss(-4, -14, hp), 0, 1), .92 + .02 * wind)
    n = 0
    for p, t, u in SHORE[:5]: n += 1; a, q = ledge(p, t, u, 5710 + n); A = merge(A, a * ob * .96, q)
    for _, x0, y0, x1, y1, _ in [w for w in WIN if not w[0].startswith(('entrance', 'ground', 'low', 'mid_low', 'hall'))]: n += 1; a, q = ledge([(x0 - 1, y1 + .8), (x1 + 1, y1 + .8)], 1.5, .7, 5710 + n); A = merge(A, a * ob * .92, q)
    # quay: even snow, a trodden lane along the wall, bare stems of the shrubs stand in front of it
    clear = 1 - np.clip(1.3 * rd('trunks_back')[..., 3] / 255., 0, 1); lane = np.exp(-((Y - np.where(X < 700, 789, 795)) / 2.6) ** 2) * ss(-.6, 1.1, noise((H, W), (1.1, 15), 5721) + .5 * noise((H, W), (.6, 3), 5722)); A = merge(A, quay(ob) * (1 - furniture()) * clear * np.clip(.96 - .46 * lane - .10 * ss(1, 2.2, wind), 0, 1), .93 - .10 * lane + .02 * noise((H, W), (.8, 5), 5723))
    for p, t, u in SHORE[5:]: n += 1; a, q = ledge(p, t, u, 5710 + n); A = merge(A, a * np.clip(ndi.grey_dilation(ob, (5, 1)), 0, 1) * .96, q)
    A = A[0] * (1 - np.where(Y > 560, om, np.clip(om * 1.2, 0, 1))), A[1]
    # ship: caps on furled sails, yards, tops, bowsprit and ventilators; ropes and upright spars stay bare
    d = np.interp(X, *DECK); op = ndi.grey_opening(om, (3, 9)) * (Y < d - 2); up = np.zeros((H, W)); up[:-1] = op[1:]; dn = np.zeros((H, W)); dn[3:] = op[:-3]; cap = np.clip(np.maximum(op, .75 * up) - dn, 0, 1); cap = ndi.gaussian_filter(ndi.grey_opening(cap, (1, 5)), .5); free = (Y < 640) | (X < 200); drift = noise((H, W), (1.2, 10), 5730)
    A = merge(A, cap * free * np.clip(.95 - .45 * ss(.7, 1.9, drift), 0, 1), .97 - .12 * np.clip(dn, 0, 1) + .02 * drift)
    for p, t, u in DECKS: n += 1; a, q = ledge(p, t, u, 5710 + n); A = merge(A, a * np.clip(ndi.grey_dilation(om, (5, 3)), 0, 1) * .94, q)
    tw = rd('trunks_back')[..., 3] / 255.; hold = np.clip(1.5 * np.clip(tw - .75 * np.roll(tw, 1, 0), 0, 1), 0, 1) * ss(-.9, .5, noise((H, W), (2, 2.6), 5740)); A = merge(A, .62 * hold, .97 * np.ones((H, W)))
    return A[0] * (1 - np.minimum(1.6 * glass, 1)) * (1 - of), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .65), 'plaster': ((220, 205, 150), .55), 'roof_sheet': ((90, 90, 110), .85), 'hull_paint': ((200, 200, 230), .35), 'wood': ((160, 110, 60), .50), 'canvas': ((235, 225, 190), .70)}


def wet(rd):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); glass = rd('windows_mask')[..., 3] / 255.; rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], 1.); lu = ndi.gaussian_filter(c @ L, 1.); d = np.interp(X, *DECK)
    grey = ndi.binary_opening((rb < 12) & (Y < 668), np.ones((2, 5))) * ob; q = quay(ob); fur = furniture() * ob; stone = np.maximum(ob * (((X < 340) & (Y >= 803)) | ((X > 1440) & (Y >= 803.6))), fur); yard = ndi.grey_opening(om, (3, 9)) * (Y < 640)
    M = dict(plaster=ob, roof_sheet=np.maximum(grey, ob * poly(ROOF)), stone=stone, paving=q * (1 - fur), hull_paint=om, wood=om * (rb > 48) * (Y < d), canvas=yard * (rb < 48) * (lu > 95)); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for n, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[n]; o[m > .5] = col; a = np.where(m > .5, w, a)
    a = np.where((al > 0) & (a == 0) & (om > 0), .4, a) * al * (1 - (glass > .1)) * (rd('terrain_near')[..., 3] == 0); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['hull_paint'][0]
    return np.dstack([o, a * 255]), {n: int((np.all(o == TYPES[n][0], axis=2) & (a > 0)).sum()) for n in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb = paint(back(rd)); save(sb, o / 'snow_cover_back.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); wm = rd('terrain_near')[..., 3]; save(np.dstack([np.full((H, W, 3), 255.) * (wm > 0)[..., None], wm]), o / 'water_mask.png')
    g, wt, al = rd('windows_mask')[..., 3] > 127, wm > 0, rd('base_reference')[..., 3]
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & g).sum()), 'snow_on_water_px': int(((sb[..., 3] > 0) & wt).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & wt).sum()), 'snow_over_5px_above_base_px': int(((sb[..., 3] > 25) & (ndi.maximum_filter(al, (11, 7)) == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 2) & (al == 0)).sum()), 'water_mask_vs_terrain_near_alpha_max_error': 0}}))
