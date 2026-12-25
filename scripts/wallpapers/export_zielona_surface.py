#!/usr/bin/env python3
"""Zielona Gora Town Hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks_front, crowns_<season>_front, ground_<season>, snow_cover_front.
Snow lies on roofs, the domes of the tower, cornices, sills, balustrade, lamps, planters, kerbs, tree pits, boughs and paving; trodden paths show the stone. Panes and walls stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_zielona_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

Z = R.Z; G = Ground(815., 1.7, 1400.); g = ndi.gaussian_filter; one = np.ones((H, W)); fr, sd, wg = (lambda P: lambda *q: R.on(P, *q))(Z.FRONT), (lambda P: lambda *q: R.on(P, *q))(Z.SIDE), (lambda P: lambda *q: R.on(P, *q))(Z.WING); T = lambda *q: [R.F(*p) for p in Z.A(*q)]; Q = lambda *q: [R.F(*p) for p in Z.Q(*q)]
EAVE = [(585, 964), (860, 964), (905, 961), (950, 950), (1000, 931), (1050, 902), (1100, 871), (1150, 839), (1232, 786), (1314, 839), (1364, 871), (1414, 902), (1464, 931), (1514, 950), (1559, 961), (1604, 964), (2500, 964)]
ROOFS = [Q((640, 196), (655, 187), (735, 127), (845, 40), (975, 104), (1100, 183), (1200, 249), (1320, 323), (1440, 394), (1600, 486), (1610, 500), (1400, 440), (1000, 300)), fr((0, 861), (600, 864), (642, 886), (0, 886)), sd((0, 862), (92, 862), (108, 876), (0, 876)), [R.F(*p) for p in Z.FAR], wg((585, 767), (2500, 767), *EAVE[::-1])]
FACES = [wg((676, 850), (690, 846), (738, 846), (751, 853), (751, 936), (704, 936), (672, 905)), wg(*[(2464 - u, v) for u, v in ((676, 850), (690, 846), (738, 846), (751, 853), (751, 936), (704, 936), (672, 905))]), fr((188, 664), (224, 636), (252, 622), (276, 624), (300, 640), (326, 662), (300, 668), (200, 668))]
STEEP = [T((205, 540), (208, 495), (225, 472), (268, 450), (270, 405), (300, 350), (320, 350), (352, 395), (352, 445), (398, 475), (408, 522), (310, 500)), T((153, 838), (155, 795), (195, 752), (215, 705), (320, 672), (418, 706), (440, 762), (447, 815), (320, 780)), T((79, 1215), (85, 1165), (150, 1092), (165, 1050), (320, 1002), (455, 1050), (510, 1135), (518, 1190), (340, 1135))]
LEDGES = [(fr((a, 845.5), (b, 846.5)), 1.5) for a, b in ((72, 134), (265, 327), (460, 521))] + [(fr((a, 1103), (b, 1103)), 1.6) for a, b in ((71, 162), (270, 358), (461, 550))] + [(fr((a, 1354), (b, 1354)), 1.6) for a, b in ((81, 168), (272, 360))] + [(fr((456, 1219), (543, 1219)), 1.3), (fr((-4, 1146), (320, 1148), (640, 1159)), 1.7), (sd((0, 1147), (508, 1147)), 1.6), (sd((112, 838), (508, 838)), 1.9), (wg((632, 1196), (2500, 1196)), 1.5)]
for _n in range(5): _t = 96.5 * (_n - 1); _u = 28 + (0 if _n == 0 else 97 + _t); LEDGES += [(sd(*((29, 1104), (82, 1104)) if _n == 0 else ((125.5 + _t, 1104), (178.5 + _t, 1104))), 1.3), (sd((_u + 3, 1353), (_u + 53, 1353)), 1.3)]
for _u in (745, 899, 1053, 1232, 1411, 1565, 1719, 1873, 2027, 2181, 2335): LEDGES.append((wg((_u - 39, 1149), (_u + 39, 1149)), 1.3)); LEDGES += [(wg((_u - 35, 1360), (_u + 34, 1360)), 1.2)] if _u != 1232 else []
LEDGES += [(T(*p), 1.4) for p in (((66, 1246), (205, 1158), (375, 1140), (546, 1200)), ((144, 862), (226, 795), (350, 785), (466, 838)), ((191, 562), (250, 510), (345, 505), (430, 545)), ((70, 1330), (185, 1294), (372, 1272), (530, 1326)), ((68, 1545), (185, 1444), (372, 1424), (526, 1500)), ((62, 1606), (185, 1524), (372, 1503), (530, 1572)), ((152, 1072), (238, 1008), (350, 1000), (455, 1046)), ((192, 732), (252, 676), (340, 672), (420, 706)))] + [(Q((458, 566), (474, 562)), 1.8)]
row = lambda u0, u1, v: [R.ROW.at(u0, v), R.ROW.at(u1, v)]


def back(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9801) + .5 * noise((H, W), (2, 5), 9802); n = 0; val = .93 + .004 * np.clip(hp, -20, 10) + .02 * wind; red = ss(28, 52, g(c[..., 0] - c[..., 2], 1.2))
    q = np.clip(.95 - .20 * ss(1.0, 2.2, wind) - .16 * ss(-6, -24, hp), 0, 1); faces = np.maximum.reduce([poly(p) for p in FACES])
    for i, p in enumerate(ROOFS): A = merge(A, poly(p) * ((ex['part'] == 1) if i == 4 else (ex['part'] != 1) & (ex['part'] != 4)) * om * (1 - faces) * q, val)
    # houses: roofs by outline and tile colour
    eave = R.ROW.yv + (589 - R.ROW.yv) * (R.ROW.xv - X) / R.ROW.d; right = (X > 1252) * ss(1., -1., Y - eave) * ob * np.maximum(red * ss(150, 132, g(c[..., 1], 1.)), (X > 1470)); A = merge(A, right * q, val)
    for (name, x0, x1, fy), (t, b) in zip(R.HOUSES_L, ((14, 53), (0, 45), (0, 0))):
        h = {'gorzow': 211 / 160, 'green': 193 / 145, 'pink': 350 / 224}[name] * (x1 - x0); k = (x1 - x0) / {'gorzow': 160, 'green': 145, 'pink': 224}[name]; top = fy + .5 - h
        m = (X > x0) * (X < x1) * ss(1, -1, Y - (top + b * k if b else top + 350 * k * (735 - 683) / 170)) * ob * (red if name == 'pink' else 1.); A = merge(A, m * q, val); lines = {'gorzow': (739.5, 789, 838), 'green': (), 'pink': ()}[name]
        for y in lines: n += 1; a, s = ledge([(max(x0, 0), top + (y - 647) * k), (x1, top + (y - 647) * k)], 1.2, .5, 9900 + n); A = merge(A, a * ob * .7, s)
        if name == 'green':
            for i in range(5): n += 1; a, s = ledge([(x0 + (29 * i + 4) * k, top + 111.5 * k), (x0 + (29 * i + 24) * k, top + 111.5 * k)], 1.3, .5, 9900 + n); A = merge(A, a * ob, s)
        if name == 'pink':
            for x, y in ((1349, 787.5), (1379.5, 786.5), (1412, 785), (1379.5, 834.5), (1412, 833.5)): n += 1; kx = (x1 - x0) / 105; yy = lambda x, y: top + h * (y - (683 - (x - 1347.5) * .1143)) / (853 - (683 - (x - 1347.5) * .1143)); a, s = ledge([(x0 + (x - 1347.5) * kx, yy(x, y)), (x0 + (x + 17 - 1347.5) * kx, yy(x, y))], 1.3, .5, 9900 + n); A = merge(A, a * ob, s)
    for u0, u1, v, t in ((2, 209, 588, 1.8), (209, 342, 587, 1.6), (342, 660, 592, 1.5), (2, 209, 710, 1.6), (209, 342, 709, 1.4), (342, 660, 709, 1.3)): n += 1; a, s = ledge([(float(x), float(y)) for x, y in row(u0, u1, v)], t, .5, 9900 + n); A = merge(A, a * ob * (X > 1284) * .9, s)
    streak = noise((H, W), (7, 1.6), 9803)
    for p in STEEP: A = merge(A, poly(p) * om * np.clip(.62 - .34 * ss(.2, 1.5, streak), 0, 1), val)
    r = ndi.grey_opening(rim(np.maximum(om, of), 3, 1), (1, 2)) * (Y < 700) * (Y > 100); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * om * (1 - of) * .92, .97 * one); A = merge(A, np.clip(g(rim(ob, 2), .5), 0, 1) * ob * .7, .95 * one); lip = ndi.grey_dilation(om, (5, 1))
    for p, t in LEDGES: n += 1; a, s = ledge([(float(x), float(y)) for x, y in p], t, .6, 9800 + n); A = merge(A, a * lip * .95, s)
    foot = np.clip(om + ob, 0, 1) * ss(3., .6, R.foot - Y + 1.2 * noise((H, W), (1, 5), 9804)); A = merge(A, foot * .8, .93 * one); return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - of), A[1]


def front(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; st = np.maximum(ex['street'], ex['soil'] > .5) * of; hp = lu - g(lu, (1.6, 5)); depth = ss(836, 885, Y); rel = G.relief(9850, ((3.0, .055), (1.1, .035), (.45, .020))); A = np.zeros((H, W)), one
    walk = np.maximum.reduce([G.track(p, h) * k for p, h, k in (([(0, 856), (260, 860), (470, 876), (640, 892), (842, 880), (1100, 866), (1400, 856), (1672, 846)], .55, .85), ([(842, 866), (838, 884), (760, 941)], .5, .9), ([(1066, 848), (1090, 872), (1200, 941)], .5, .8), ([(300, 941), (640, 906), (1000, 892), (1330, 890), (1672, 914)], .5, .7))]) * (ex['soil'] < .3)
    prints = ss(-.2, 1., G.field(.55, 9853) + .5 * G.field(1.2, 9854)); thin = ss(.7, 2.0, G.field(4., 9855) + .7 * G.field(1.4, 9856)); joint = ss(-3, -13, hp) * depth
    cover = .97 - walk * (.18 + .42 * prints) - thin * (.18 + .28 * joint) - .10 * joint; A = merge(A, g(st, .4) * st * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    tw = rd('trunks_front'); A = (A[0] * (1 - tw[..., 3] / 255. * ss(0, 1, noise((H, W), (1, 3), 9857) * .25 + 1.6)), A[1])      # trunks stand in the snow, not under it
    A = merge(A, boughs(tw, 9851)[0] * .85, .95 * one); n = 0
    for x0, y0, x1, y1 in R.CRATES: n += 1; a, s = ledge([(x0 - .5, y0 + 1), ((x0 + x1) / 2, y0 - 2), (x1 + .5, y0 + 1)], 4.2, 1.2, 9860 + n); A = merge(A, a * .96, s)
    # kerbs of the tree pits, caps and arms of the lamps
    lamp = lambda n, *p: [((a - R.LF[0]) * R.LAMPS[n][2] + R.LAMPS[n][0], (b - R.LF[1]) * R.LAMPS[n][2] + R.LAMPS[n][1]) for a, b in p]
    for p, t in [([(0, 916), (60, 914), (150, 908.5), (222, 908)], 2.6), ([(1472, 883), (1560, 886), (1626, 888), (1672, 880)], 2.2)] + [(lamp(n, *q), t) for n in R.LAMPS for q, t in ((((1440, 615), (1454, 604), (1469, 615)), 2.4), (((1486, 620), (1500, 609), (1515, 620)), 2.4), (((1452, 653), (1506, 658)), 1.2), (((1470, 849), (1491, 849)), 1.6))]: n += 1; a, s = ledge(p, t, .6, 9860 + n); A = merge(A, a * ndi.grey_dilation(of, (5, 3)) * .95, s)
    return A[0] * (1 - np.minimum(3 * rd('lamps_mask')[..., 3] / 255., 1)), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((190, 70, 50), .70), 'metal': ((90, 90, 110), .60), 'wood': ((140, 100, 60), .60), 'grass': ((60, 170, 60), .50)}


def wet(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; faces = np.maximum.reduce([poly(p) for p in FACES]); tile = np.maximum.reduce([poly(p) for p in ROOFS]) * om * (1 - faces); red = ss(28, 52, g(c[..., 0] - c[..., 2], 1.2))
    eave = R.ROW.yv + (589 - R.ROW.yv) * (R.ROW.xv - X) / R.ROW.d; ht = ob * np.maximum((X > 1252) * (Y < eave) * red, (X < 446) * (Y < np.where(X < 142, 684, np.where(X < 300, 677, 692)))); metal = om * (ex['part'] == 4) * (Y < 353); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('plaster', ob), ('plaster', om), ('roof_tile', tile), ('roof_tile', ht), ('metal', metal), ('paving', (of > 0) * of), ('grass', ex['soil'] * of), ('wood', ex['crate'] * of), ('metal', ex['iron'] * of)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['metal'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/zielona-gora-ratusz')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum(rd('base_reference')[..., 3], rd('trunks_front')[..., 3]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((S > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))
