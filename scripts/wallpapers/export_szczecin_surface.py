#!/usr/bin/env python3
"""Szczecin Waly Chrobrego SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, snow_cover_front. The halls of the pavilions, the fountain niche and the figure niches are sheltered.
The basin keeps open water; its mask is the thin strip above the rim. There are no plants in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_szczecin_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_szczecin_light import BASIN, NICHES, pavilion
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(800., 3.2, 1100.)
FOOT = ([0, 18, 19, 110, 300, 400, 489, 512, 559, 592, 640, 700, 770, 840, 910, 980, 1040, 1088, 1121, 1168, 1184, 1270, 1400, 1585, 1652, 1653, 1671], [836, 836, 861.6, 861.6, 860.4, 859.4, 855, 854, 856, 858, 862, 865.4, 867, 867.6, 867, 865.4, 862, 858, 856, 854, 855.5, 859.4, 861, 862, 862.8, 836, 836])
ENDS = [[(738, 411), (754, 414), (762, 418), (770, 420), (788, 430), (797, 436), (807, 443), (817, 452.5), (826, 465.5), (836.5, 479), (847, 494.5)], [(738, 1265.5), (747, 1263.5), (754, 1261), (762, 1258), (770, 1255.5), (788, 1247), (798, 1239.5), (807, 1232.5), (817, 1224.5), (826, 1210), (836.5, 1198), (847, 1182.5)]]


def flight(start, ends, rest):
    """Outline of a flight: beside the pedestal every step ends further out than the one above it; snow may rise 4.5 px over the nosing."""
    p = [start]
    for y, x in ends: p += [(p[-1][0], y - 4.5), (x, y - 4.5)]
    return p + rest


STAIRS = [flight((407, 651), ENDS[0], [(494.5, 857), (300, 861), (86, 862), (86, 847), (107, 847), (107, 836), (115, 836), (115, 825), (121, 825), (121, 800), (193, 710), (241, 706), (306, 653)]),
          flight((1268, 651), ENDS[1], [(1182.5, 857), (1390, 861), (1585, 862), (1585, 848), (1561, 848), (1561, 837), (1552, 837), (1548, 800), (1480, 711), (1432, 708), (1366, 655)])]
HANDRAILS = [[(109, 719), (167, 654.5), (193, 655.5), (125, 735.5), (116, 721.5)], [(231, 656.5), (287, 616), (309, 614), (240, 660.5)], [(364, 621.5), (402, 598), (411, 599.5), (371, 627)],
             [(1479, 655), (1502, 655.5), (1564, 721), (1554, 722), (1549, 736)], [(1366, 615.5), (1386, 616.5), (1441, 658), (1432, 662)], [(1261, 599.5), (1270, 599.5), (1306, 624), (1299, 626)]]
# top edges of ledges: points, snow depth, pixels painted below the edge
NEAR = [([(506, 560.6), (533, 558), (600, 547), (620, 541.8), (650, 539), (700, 534.8), (750, 531.8), (785, 530.8), (895, 530.8), (930, 531.8), (960, 534.6), (1000, 537.8), (1040, 541.2), (1075, 546.6), (1100, 550.2), (1141, 558.8), (1168, 563.6)], 3.4, 1.4),
        ([(508, 621.4), (560, 614.4), (600, 609.4), (650, 603.8), (700, 600.8), (742, 599.4)], 2.6, 1.), ([(938, 602.4), (985, 603.4), (1040, 606.4), (1080, 610), (1130, 616.4), (1165, 620.4)], 2.6, 1.),
        ([(419, 535.8), (440, 534.2), (504, 529.8), (518, 539.6), (537, 551)], 3.0, 1.2), ([(1141, 550.4), (1172, 530.8), (1240, 533.4), (1254, 536)], 3.0, 1.2), ([(409, 621), (420, 620.4), (506, 620.4), (513, 624)], 3.0, 1.2), ([(1160, 620.6), (1172, 619.8), (1262, 622.4), (1268, 626)], 3.0, 1.2),
        ([(440, 519.4), (452, 516), (494, 516), (506, 519.6)], 2.0, .8), ([(1164, 519.6), (1176, 515.8), (1212, 515.6), (1224, 519.4)], 2.0, .8),
        ([(0, 553), (50, 555.4), (100, 558.4), (140, 562), (180, 567), (215, 571.8), (240, 575), (262, 579.4), (272, 583), (304, 583.4), (318, 589.6), (340, 592.6), (412, 593.4)], 3.0, 1.2), ([(1262, 594.4), (1330, 593), (1350, 590.4), (1368, 585.6), (1400, 585.6), (1410, 581.4), (1440, 576.4), (1475, 569.4), (1520, 563.4), (1560, 559.4), (1610, 555.8), (1672, 552.4)], 3.0, 1.2),
        ([(0, 597.4), (60, 599.8), (120, 603), (180, 608.4), (230, 614.6), (288, 622)], 2.4, .9), ([(1402, 621.4), (1440, 615.4), (1500, 607.4), (1560, 602), (1620, 599.2), (1672, 597)], 2.4, .9),
        ([(193, 656), (215, 661.4), (232, 664)], 2.6, 1.), ([(308, 614.6), (330, 619), (350, 623), (371, 628)], 2.4, 1.), ([(1440, 662.4), (1470, 657.6), (1480, 655.6)], 2.6, 1.), ([(1302, 627.4), (1325, 625.4), (1350, 621.6), (1366, 616.4)], 2.4, 1.),
        ([(20, 732), (103, 731.6), (125, 735)], 4.2, 1.4), ([(1548, 736), (1570, 733), (1651, 733.8)], 4.2, 1.4), ([(32, 721.6), (117, 721.6)], 3.0, 1.), ([(1555, 722.8), (1640, 721.8)], 3.0, 1.), ([(54, 703.4), (62, 701.6), (92, 701.6), (98, 703.4)], 4.0, 1.), ([(1574, 706.4), (1581, 704.4), (1610, 704.4), (1616, 706.4)], 4.0, 1.),
        ([(24, 814), (100, 814), (122, 815)], 2.6, 1.2), ([(19, 840), (108, 840)], 3.4, 1.4), ([(1552, 815.4), (1572, 814.6), (1648, 814.6)], 2.6, 1.2), ([(1563, 842.6), (1652, 842.6)], 3.4, 1.4),
        ([(559, 786), (656.5, 786)], 3.4, 1.2), ([(1023.5, 786), (1121, 786)], 3.4, 1.2), ([(582, 833.4), (600, 832), (700, 831.8), (980, 831.8), (1080, 832), (1098, 833.4)], 2.8, 1.8),
        ([(640, 834.6), (840, 835.2), (1040, 834.6)], 2.8, 1.4), ([(822, 577), (828, 572), (846, 571.4), (857, 576)], 2.4, 1.), ([(441, 236.4), (509, 236.4)], 2.2, .8), ([(1161, 236.4), (1229, 236.4)], 2.2, .8), ([(19, 461), (77, 426.6), (156, 464)], 2.0, .8), ([(1516, 465), (1590, 428.4), (1651, 461)], 2.0, .8)]
WINDOWS = (532, 587, 641, 695, 977, 1031, 1086, 1140)
FAR = [([(704, 398.6), (836.5, 318.6), (970, 398.6)], 2.4, .9), ([(705, 399.4), (772, 399)], 2.0, .8), ([(901, 399), (970, 399.4)], 2.0, .8), ([(713, 441.8), (768, 441.8)], 1.9, .8), ([(906, 441.8), (960, 441.8)], 1.9, .8), ([(767, 487.4), (908, 487.4)], 1.9, .7),
       ([(505, 422.4), (709, 422.4)], 1.8, .7), ([(965, 422.4), (1167, 422.4)], 1.8, .7), ([(721, 270.8), (952, 270.8)], 1.7, .6), ([(710, 346.6), (786, 346.6)], 2.2, .8), ([(888, 346.6), (963, 346.6)], 2.2, .8), ([(779, 202), (895, 202)], 1.8, .8),
       ([(362, 420), (380, 408.6), (396, 403.6), (410, 402), (430, 405.4), (444, 411.4)], 2.0, .8), ([(1227, 411.4), (1240, 405.6), (1262, 402), (1276, 403.6), (1291, 408.6), (1312, 419.6)], 2.0, .8), ([(393, 508), (402, 498), (410, 494.6), (419, 498), (429, 508)], 1.7, .6), ([(1240, 508), (1250, 499), (1258, 495.6), (1266, 499), (1276, 508)], 1.7, .6)]
PATHS = [([(290, 861), (420, 890), (836, 941)], 1.0), ([(1390, 862), (1250, 892), (836, 941)], 1.0), ([(0, 905), (420, 884), (836, 890), (1250, 884), (1672, 905)], .9)]


def edges(c, p):
    """Tread edges of one flight: rows where a dark shadow line meets a lighter nosing, found in the middle and followed to both sides, then fitted with a parabola."""
    m = poly(p); f = ndi.gaussian_filter(c @ L, (.7, 5)); e = np.zeros((H, W)); e[1:-1] = f[2:] - f[:-2]; x0, x1 = int(min(q[0] for q in p)), int(max(q[0] for q in p)); xm = 356 if x0 < W / 2 else 1318; mid = e[:, xm - 18:xm + 19].mean(1); out = []
    cand = np.flatnonzero((mid >= ndi.maximum_filter1d(mid, 3)) & (mid > 1.4) & (m[:, xm] > .5)); rows = []
    for r0 in cand[np.argsort(-mid[cand])]:                                          # strongest first, no two closer than one riser
        if all(abs(r0 - q) >= np.interp(r0, [650, 720, 800, 860], [4.2, 5.6, 7.6, 8.6]) for q in rows): rows.append(r0)
    for r0 in sorted(rows):
        xs, ys = [xm], [float(r0)]
        for step in (-4, 4):
            r, x = float(r0), xm
            while x0 < x + step < x1 - 1 and m[int(round(r)), x + step] > .5:
                x += step; k = np.arange(int(round(r)) - 2, int(round(r)) + 3); v = np.clip(e[np.clip(k, 0, H - 1), x], 0, None) * np.exp(-((k - r) / 1.3) ** 2)
                if v.sum() > 1.5: r += .35 * np.clip((v * k).sum() / v.sum() - r, -.8, .8)
                xs.append(x); ys.append(r)
        if len(xs) > 12: out.append(np.polyfit((np.array(xs) - xm) / 100., ys, 2))
    return m, xm, out


def treads(c):
    """Every tread carries a strip of snow, thinner in the middle where people walk."""
    A = np.zeros((H, W)), np.ones((H, W)); wear = noise((H, W), (1.4, 26), 6101)
    for i, p in enumerate(STAIRS):
        m, xm, fits = edges(c, p); lo, hi = ([356, 300], [22, 62]) if i == 0 else ([1318, 1380], [22, 62]); walk = np.exp(-((X - np.interp(Y, [650, 860], lo)) / np.interp(Y, [650, 860], hi)) ** 2)
        for k, q in enumerate(fits):
            r = np.polyval(q, (X[0] - xm) / 100.) + .6; w = ndi.gaussian_filter1d(np.random.default_rng(6110 + 40 * i + k).standard_normal(W), 7) * 5; t = np.interp(r, [650, 780, 860], [1.8, 2.7, 4.3]) * (1 + .13 * np.clip(w, -1.6, 1.6)); t = t * (1 - .38 * walk * ss(-.4, .9, wear))
            a = np.clip(Y + 1 - (r - t), 0, 1) * np.clip(r + .7 - Y, 0, 1) * m; A = merge(A, a * .97, .99 - .34 * np.clip((Y - r + t) / t, 0, 1) ** 1.5 - .06 * walk)
    return A


def roofs(c, back, main):
    """Copper and slate: cool or grey pixels above the cornices."""
    cool = ss(17, 5, ndi.gaussian_filter(c[..., 0] - c[..., 2], 1.3)); side = (X < 346) | (X > 1327); wings = ((X > 336) & (X < 446) | (X > 1224) & (X < 1336)) & (Y < 421); mid = ((X > 504) & (X < 712) | (X > 963) & (X < 1168)) & (Y > 376) & (Y < 411.5)
    pav = ndi.grey_closing(cool * side * (Y > 361) * (Y < 479) * main, (9, 21)); pav = ndi.grey_opening(pav, (3, 5)); m = ndi.grey_closing(cool * (wings | mid) * back, (5, 11)); bell = back * (Y > 206) * (Y < 264.5) * (X > 715) * (X < 958); cap = back * (Y > 146) * (Y < 169) * (X > 780) * (X < 892)
    return pav * main, np.maximum(m, mid * back * ss(24, 12, ndi.gaussian_filter(c[..., 0] - c[..., 2], 1.3))), np.maximum(bell, cap)


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; lamp = rd('lamps_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one
    hp = lu - ndi.gaussian_filter(lu, (4, 4)); wind = noise((H, W), (10, 26), 6001) + .5 * noise((H, W), (4, 8), 6002); pav, far, steep = roofs(c, ob, om); dark = ss(66, 44, ndi.gaussian_filter(lu, .6))
    # museum
    for m, cov, sh in ((far, .94, 0), (steep, .80, -.02)):
        m = ndi.gaussian_filter(m, .5) * ob; seam = ss(-5, -17, hp); A = merge(A, m * np.clip(cov - .22 * seam - .12 * ss(1.1, 2.4, wind) - .34 * dark * (1 if cov > .9 else .5), 0, 1), .93 + sh + .0032 * np.clip(hp, -18, 8) + .016 * wind)
    A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(np.maximum(al, om), 3, 1) * ob, .4), 0, 1) * (Y < 440) * (Y > 128) * .94, .97 * one); n = 0
    for p, t, u in FAR: n += 1; a, s = ledge(p, t, u, 6010 + n); A = merge(A, a * np.maximum(ndi.grey_dilation(ob, (9, 1)), 0) * .96, s)
    for cx in WINDOWS: n += 1; a, s = ledge([(cx - 19, 508.6), (cx - 10, 502.4), (cx, 500.4), (cx + 10, 502.4), (cx + 19, 508.6)], 1.6, .6, 6010 + n); A = merge(A, a * ob * .94, s)
    A = A[0] * (1 - np.clip(om, 0, 1)) * (1 - np.minimum(1.7 * glass, 1)), A[1]
    # pavilions, terraces, light towers, stairs, fountain
    m = ndi.gaussian_filter(pav, .5) * om; seam = ss(-5, -17, hp); A = merge(A, m * np.clip(.95 - .20 * seam - .12 * ss(1.1, 2.4, wind) - .40 * dark, 0, 1), .93 + .0032 * np.clip(hp, -18, 8) + .016 * wind)
    solid = ndi.grey_opening(om, (3, 7)); A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(solid, 3, 1), .4), 0, 1) * ((Y < 500) & (Y < 232) | (Y < 482) & ((X < 340) | (X > 1330))) * np.clip(ndi.grey_dilation(om, (3, 1)), 0, 1) * .95, .97 * one)
    A = A[0] * (1 - pavilion(c, om)), A[1]                                               # halls stay dry; the balustrade in front of them does not
    a, s = treads(c); A = merge(A, a * om, s)
    for i, p in enumerate(HANDRAILS): e = noise((H, W), (3, 7), 6050 + i); A = merge(A, ndi.gaussian_filter(poly(p), .5) * np.clip(.965 - .10 * ss(1.2, 2.2, e), 0, 1) * om, .94 + .025 * e)
    shaft = np.maximum.reduce([(abs(X - cx) < 33) * (Y > 250) * (Y < 514) for cx in R.TOWERS]) * 1.
    for p, t, u in NEAR: n += 1; a, s = ledge(p, t, u, 6010 + n); A = merge(A, a * np.clip(ndi.grey_dilation(om, (13, 1)), 0, 1) * (1 - shaft) * .97, s)
    for cx in R.TOWERS:                                                               # snow caps on the globes
        for dx, y in ((-41.4, 256.4), (-33, 260.6), (33, 260.6), (41.4, 256.4)): v = np.linspace(-1, 1, 7) * 3.; n += 1; a, s = ledge([(cx + dx + k, y - np.sqrt(16 - k * k) + .8) for k in v], 1.3, .5, 6010 + n); A = merge(A, a * .92, s)
    wm = R.water_cover(); keep = 1 - np.maximum.reduce([R.polys([BASIN]) * (Y < 829), (wm > 0) * 1., lamp * (Y > 188) * (Y < 208)]); return A[0] * keep * (1 - of), A[1]


def front(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); foot = np.interp(X, *FOOT); depth = ss(858, 895, Y); rel = G.relief(6200, ((3.6, .055), (1.4, .035), (.6, .020)))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (1., 1., .8))]); prints = ss(-.2, 1., G.field(.7, 6203) + .5 * G.field(1.4, 6204)); thin = ss(.7, 2.1, G.field(5., 6205) + .7 * G.field(1.7, 6206)); joint = ss(-3, -15, hp) * depth
    cover = .975 - walk * (.16 + .38 * prints) - thin * (.18 + .30 * joint) - .10 * joint; bank = ndi.gaussian_filter1d(np.random.default_rng(6207).standard_normal(W), 9) * 5.6; bank = 1.9 + .6 * np.clip(bank, -1.6, 1.6); line = np.interp(X[0] + .5, *FOOT); a = np.maximum(of, np.clip(Y + 1 - (line - bank), 0, 1) * (Y > line - 5)); jump = ndi.maximum_filter1d((abs(np.gradient(line)) > 3) * 1., 3); a = np.where(jump > 0, of, a)      # snow banked against the foot of the walls hides the pixel steps of the paving edge
    return a * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'steps': ((60, 200, 190), .78), 'roof_sheet': ((90, 90, 110), .85)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); pav, far, steep = roofs(c, ob, om); wm = R.water_cover()
    dry = np.maximum.reduce([rd('windows_mask')[..., 3] / 255., rd('lamps_mask')[..., 3] / 255., pavilion(c, om)] + [poly([(cx - 14.6, 746), (cx - 14.6, 691), (cx - 11, 681), (cx, 676.4), (cx + 11, 681), (cx + 14.6, 691), (cx + 14.6, 746)]) for cx in NICHES])
    M = dict(stone=np.maximum(ob, om), steps=np.maximum.reduce([poly(p) for p in STAIRS + HANDRAILS]) * om, roof_sheet=np.maximum.reduce([pav, far, steep]), paving=of); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry) * (wm == 0); a = a * (1 - .55 * R.polys([BASIN]) * (Y < 806)); a[a < .01] = 0; o[a <= 0] = 0; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}, wm * om


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n, wm = wet(rd); save(w, o / 'wetness_mask.png'); save(np.dstack([np.full((H, W, 3), 255.) * (wm > 0)[..., None], wm * 255]), o / 'water_mask.png')
    g = rd('windows_mask')[..., 3] > 127; hall = (pavilion(rd('base_reference')[..., :3], rd('occlusion_main')[..., 3] / 255.) > .9) & (Y < 548); al = rd('base_reference')[..., 3]
    print(json.dumps({'types_px': n, 'water_px': int((wm > .5).sum()), 'checks': {'snow_on_window_glass_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_in_halls_px': int(((sb[..., 3] > 25) & hall).sum()), 'snow_on_water_px': int(((sb[..., 3] > 0) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_over_5px_above_base_px': int(((sb[..., 3] > 25) & (ndi.maximum_filter(al, (11, 7)) == 0)).sum())}}))
