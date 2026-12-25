#!/usr/bin/env python3
"""Sopot pier SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, crowns_<season>_back, BASE main, snow_cover_back, trunks_front, BASE front, ground_<season>, snow_cover_front.
Snow lies on roofs, ledges, fence, shrubs, dry sand, rails, stairs and deck of the pier. It thins out towards the swash line; the sea has no snow and no ice.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_sopot_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_sopot_light import HOTEL, WIN, box
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim

G = Ground(560., 5.2, 1500.); g = ndi.gaussian_filter
P4 = lambda p: [(x / 3.8136 + 1200, y / 3.8136 + 470) for x, y in p]      # points measured on the 3.81x enlargement of the pier
MAIN_LEDGES = [([(677, 529.5), (742, 528.5), (822, 528.5)], 1.2), ([(843, 532.5), (952, 531.5)], 1.2), ([(948, 516.5), (1012, 515.5)], 1.2), ([(1105, 515.5), (1187, 514)], 1.2), ([(1180, 528), (1346, 528), (1404, 528)], 1.2), ([(820, 353), (850, 357), (876, 357), (893, 352)], 1.6), ([(824, 492.5), (858, 492.5)], 1.3), ([(1014, 512), (1026, 505), (1042, 493), (1059, 488), (1076, 493), (1092, 505), (1104, 512)], 1.3)]
SPA_LEDGES = [([(1403, 326.6), (1504, 327.4)], 1.0), ([(1412, 342), (1497, 342)], 1.2), ([(1368, 394), (1380, 383), (1392, 373), (1412, 364), (1434, 360), (1456, 363), (1473, 368), (1490, 380), (1514, 390)], 1.5), ([(1367, 448.5), (1505, 448.5)], 1.6), ([(1386, 507.5), (1480, 507.5)], 1.6), ([(1268, 457), (1282, 457)], 1.3), ([(1294, 457), (1310, 457)], 1.3), ([(1323, 456), (1339, 456)], 1.3), ([(1351, 455), (1366, 455)], 1.3)]
RAILS = [(P4([(150, 742), (188, 742), (890, 262), (1010, 186)]), 3.4), (P4([(1006, 184), (1425, 182)]), 3.8), (P4([(1425, 180), (1800, 26)]), 4.4), (P4([(1092, 322), (1364, 322)]), 2.2), (P4([(1092, 424), (1364, 424)]), 2.2), (P4([(1092, 236), (1364, 232)]), 1.6), (P4([(1448, 312), (1530, 303)]), 2.2), (P4([(1552, 294), (1646, 280)]), 2.4), (P4([(1676, 272), (1782, 254)]), 2.6), (P4([(1448, 428), (1530, 426)]), 2.2), (P4([(1552, 428), (1646, 428)]), 2.4), (P4([(1676, 428), (1782, 428)]), 2.6),
         (P4([(1448, 558), (1530, 580)]), 2.2), (P4([(1552, 584), (1646, 606)]), 2.4), (P4([(1676, 612), (1782, 644)]), 2.6), (P4([(1170, 1246), (1540, 1036)]), 3.0), (P4([(1212, 938), (1312, 888)]), 2.0), (P4([(120, 1040), (330, 1042)]), 2.2), (P4([(1556, 976), (1600, 980), (1766, 1072)]), 2.4)]
TREADS = [P4([(x0, y), (x1, y)]) for x0, x1, y in ((188, 242, 996), (246, 290, 948), (332, 390, 902), (390, 458, 856), (454, 520, 804), (566, 634, 742), (632, 700, 694), (690, 760, 652), (752, 822, 606), (806, 884, 566))]
KIOSK = [(436, 577), (458, 567.5), (480, 577), (480, 580.5), (459, 578.5), (436, 580.5)]


def panes(rd): return rd('windows_mask')[..., 3] / 255.


def roofs(c): return ss(44, 62, g(c[..., 0] - c[..., 2], .7)) * ss(1.28, 1.48, g(c[..., 0], .7) / np.maximum(g(c[..., 1], .7), 1))


def back(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); one = np.ones((H, W)); hp = lu - g(lu, (3, 3)); fine = noise((H, W), (1.1, 2.6), 8802); wind = noise((H, W), (5, 13), 8803); A = np.zeros((H, W)), one
    hot = poly(HOTEL + [(1672, 330), (1450, 260), (1158, 350)]) * ob; chroma = c.max(2) - c.min(2); wood = ob * (1 - hot) * (chroma < 26) * ss(44, 10, Y - np.interp(X, *R.RIDGE) + 5 * wind) * (lu < 125); A = merge(A, g(wood, .5) * np.clip(.24 + .32 * ss(-2, 8, hp) + .10 * fine, 0, .62), .92 * one); A = merge(A, np.clip(1.2 * g(rim(wood, 2), .5), 0, 1) * ob * .32, .90 * one)
    wall = poly([(104, 400), (145, 400), (145, 503), (104, 503)]) + poly([(130, 503), (232, 503), (232, 592), (104, 592)]); church = poly([(145, 455), (252, 455), (252, 503), (145, 503)]); rf = roofs(c) * ob * (1 - np.clip(wall, 0, 1)) * (Y < 560) * (~((X < 676) & (Y > 540)))
    rf = np.maximum(rf, church * ob * ss(40, 56, c[..., 0] - c[..., 2])); rf = g(ndi.grey_closing(ndi.grey_opening(rf, (2, 3)), (3, 5)), .5); A = merge(A, rf * np.clip(.93 + .04 * wind + .008 * np.clip(hp, -20, 6), 0, .95), .92 + .004 * np.clip(hp, -14, 8) + .02 * wind)
    n = 0
    for p, t in SPA_LEDGES: n += 1; a, s = ledge(p, t, .7, 8810 + n); A = merge(A, a * np.clip(ndi.grey_dilation(ob, (3, 1)), 0, 1) * .94, s)
    A = merge(A, g(rim(ob * poly([(104, 398), (146, 398), (146, 434), (104, 434)]), 2), .5) * .7, .95 * one)
    tb = boughs(rd('trunks_back'), 8890)[0]; A = merge(A, tb * ob * .85 + tb * (base[..., 3] == 0) * .85, .95 * one); A = A[0] * (1 - om), A[1]
    mr = roofs(c) * om * (Y < 536) * (1 - poly([(818, 180), (896, 180), (896, 505), (843, 531), (818, 531)])); tur = poly([(822, 470), (843, 436), (860, 470)]) * om; mr = np.maximum(mr, tur); mr = g(ndi.grey_closing(ndi.grey_opening(mr, (2, 3)), (3, 5)), .5); A = merge(A, mr * np.clip(.95 + .03 * wind + .008 * np.clip(hp, -20, 5), 0, .97), .93 + .004 * np.clip(hp, -14, 8) + .02 * wind)
    cop = poly([(820, 317), (846, 262), (850, 247), (862, 247), (866, 262), (892, 317), (876, 325)]) * om * (1 - poly([(853, 309), (866, 303), (879, 309), (879, 327), (853, 327)])); A = merge(A, cop * np.clip(.26 + .20 * wind + .10 * fine + .42 * ss(292, 318, Y), 0, .85), .91 * one); a, s = ledge([(848, 224), (851, 218), (856, 215), (861, 218), (864, 224)], 1.5, .8, 8840); A = merge(A, a * .9, s)
    for p, t in MAIN_LEDGES: n += 1; a, s = ledge(p, t, .8, 8810 + n); A = merge(A, a * np.clip(ndi.grey_dilation(om, (3, 1)), 0, 1) * .94, s)
    for q, _, p in WIN:
        if q[:5] in ('pav_l', 'pav_m', 'pav_r', 'hall_', 'shaft'): y = max(v[1] for v in p) + 1.4; n += 1; a, s = ledge([(min(v[0] for v in p) - 1, y), (max(v[0] for v in p) + 1, y)], 1.2, .5, 8810 + n); A = merge(A, a * om * .85, s)
    return A[0] * (1 - np.minimum(6 * ndi.grey_dilation(panes(rd), (1, 1)), 1)) * (1 - of), A[1]


def front(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; of = rd('occlusion_front')[..., 3] / 255.; one = np.ones((H, W)); hp = lu - g(lu, (1.4, 5)); sea = g(ex['sea'] * 1., .8); deck = ex['deck'] * 1.; lamps = np.zeros((H, W)); red = c[..., 0] - c[..., 2]
    for i, v in enumerate(R.LAMPS): lamps = np.maximum(lamps, R.lamp(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), *v, 61 + i)[1])
    shore = np.interp(X, [0, 830, 1240, 1440], [684, 692, 704, 706]); kiosk = poly([(434, 610), (434, 575), (458, 565), (484, 575), (484, 607)]); fence = of * (Y > 584) * (Y < 607) * (lu > 150) * (red < 40) * (1 - kiosk) * (1 - ex['pier'])
    beach = of * ss(.45, .95, g(1 - deck, .9)) * (1 - deck) * (1 - np.minimum(1.2 * lamps, 1)) * (Y > 600) * (1 - kiosk); rel = G.relief(8900, ((9., .055), (3.2, .035), (1.2, .020))); wind = ss(.4, 1.8, G.field(14., 8905) + .6 * G.field(4., 8906)); walk = np.maximum.reduce([G.track(p, h) for p, h in (([(-5, 624), (420, 623), (900, 626), (1420, 626)], 1.6), ([(700, 608), (760, 640), (600, 668)], .9))]); pr = ss(-.2, 1., G.field(1.6, 8907)); lap = noise((H, W), (1.5, 40), 8908)
    edge = ss(4, 30, shore - 12 - Y + 5 * lap + 6 * noise((H, W), (2, 9), 8909)); A = np.zeros((H, W)), one; A = merge(A, beach * edge * np.clip(.97 - .30 * wind - walk * (.14 + .34 * pr) + .012 * np.clip(hp, -14, 4), 0, .97), .93 + .10 * rel - walk * (.04 + .08 * pr) - .04 * wind)
    far = of * (1 - ex['pier']) * (Y > 578) * (Y <= 601) * (1 - ex['bush']) * (1 - kiosk) * (1 - np.minimum(1.2 * lamps, 1)); A = merge(A, far * (1 - fence) * .86, .90 * one); A = merge(A, np.clip(1.1 * rim(fence, 1), 0, 1) * .9, .97 * one)
    gr = rd('ground_winter'); a, s = clumps(gr, .0, 1.0, 2.0); top = np.clip(gr[..., 3] / 255. - np.roll(gr[..., 3] / 255., 3, 0), 0, 1); m = gr[..., 3] / 255.; A = A[0] * (1 - m), A[1]; A = merge(A, np.clip(np.maximum(.72 * a, .95 * g(top, .6)), 0, .95) * m, s)
    A = merge(A, poly(KIOSK) * .95, .94 + .02 * noise((H, W), (2, 6), 8910))
    # pier: deck between the rails, treads, rails, braces
    plank = deck * poly(P4([(1090, 588), (1090, 460), (1364, 455), (1364, 588)])) * (red > -14) * (lu < 158) * ss(462, 480, (Y - 470) * 3.8136); side = np.maximum.reduce([poly(P4(p)) for p in ([(1500, 478), (1528, 478), (1528, 552), (1500, 545)], [(1610, 478), (1646, 478), (1646, 604), (1610, 575)], [(1742, 478), (1782, 478), (1782, 640), (1742, 612)])]) * deck * (lu < 165); A = merge(A, np.maximum(plank, side) * np.clip(.90 + .05 * noise((H, W), (1.2, 6), 8911) + .010 * np.clip(hp, -30, 0), 0, .95), .90 + .02 * noise((H, W), (1, 7), 8912))
    n = 0
    for p, t in RAILS: n += 1; a, s = ledge(p, t, 1.0, 8920 + n); A = merge(A, a * .96, s)
    for p in TREADS: n += 1; a, s = ledge(p, 2.4, 1.1, 8920 + n); A = merge(A, a * .94, s)
    a, s = ledge(P4([(998, 592), (1430, 592)]), 1.8, .6, 8960); A = merge(A, a * .9, s)
    for i, (x, f, h) in enumerate(R.LAMPS):
        for m0 in (-1, 1): t = f - h; a, s = ledge([(x + m0 * 4 - 3.4, t + 2), (x + m0 * 4, t + .2), (x + m0 * 4 + 3.4, t + 2)], 1.2, .4, 8970 + 2 * i + m0); A = merge(A, a * .92, s)
    x, f, h = R.BIG; t = np.linspace(.55, np.pi - .55, 20)[::-1]; a, s = ledge([(x - 25 + 27.4 * np.cos(q), f - h + 28 - 27.4 * np.sin(q)) for q in t], 2.2, .6, 8990); A = merge(A, a * .94, s); gx, gy, r = R.globes()[-1]; a, s = ledge([(gx - 7, gy - r + 1.6), (gx - 4, gy - r - 5.4), (gx + 4, gy - r - 5.4), (gx + 7, gy - r + 1.6)], 1.8, .5, 8991); A = merge(A, a * .9, s)
    tf = boughs(rd('trunks_front'), 8995)[0] * (1 - of); A = merge(A, tf * .85, .95 * one); glass = rd('lamps_mask')[..., 3] / 255.; return A[0] * (1 - np.minimum(4 * glass, 1)) * (1 - ex['sea']) * (1 - .9 * np.clip(sea * 2 - 1, 0, 1)), A[1]


TYPES = {'paving': ((0, 120, 255), .82), 'sand': ((220, 180, 110), .70), 'wood': ((160, 110, 60), .62), 'roof_tile': ((190, 70, 50), .70), 'plaster': ((220, 205, 150), .40), 'metal': ((90, 90, 110), .60), 'grass': ((60, 170, 60), .50)}


def wet(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); dry = np.maximum(panes(rd), rd('lamps_mask')[..., 3] / 255.); shore = np.interp(X, [0, 830, 1240, 1440], [684, 692, 704, 706]); land = of * (1 - ex['deck']) * (1 - ex['sea']); chroma = c.max(2) - c.min(2); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    strip = land * (Y > shore - 17) * ((X < 1236) | (Y > 690)); wood = ob * (chroma < 26) * (Y < 512) * (c @ L < 125)      # wet swash strip mirrors, dry sand only darkens
    for k, m in [('plaster', ob), ('grass', wood), ('roof_tile', roofs(c) * ob), ('plaster', om), ('roof_tile', roofs(c) * om), ('sand', land * (Y > 600)), ('plaster', land * (Y <= 600)), ('paving', strip), ('grass', ex['bush'] * land), ('wood', ex['deck'] * of), ('metal', (ex['lamp'] > .1) * of)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)) * (1 - ex['sea']); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['plaster'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/sopot-molo')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); sea = ex['sea']; save(np.dstack([np.repeat(sea[..., None] * 255., 3, 2), sea * 255.]), o / 'water_mask.png')
    gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum.reduce([rd(k)[..., 3] for k in ('base_reference', 'trunks_back', 'trunks_front')]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((sf[..., 3] > 25) & (gl > 127)).sum()), 'snow_on_water_px': int(((S > 0) & sea).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & sea).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum()), 'water_px': int(sea.sum())}}))
