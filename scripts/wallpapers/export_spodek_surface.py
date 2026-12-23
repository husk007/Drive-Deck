#!/usr/bin/env python3
"""Katowice Spodek SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py). No water in the frame.

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks and crowns of the planters, snow_cover_front.
The scaled bowl overhangs, so it carries no snow; the ground floor under the terrace stays dry.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_spodek_light import BOWL_FOOT, BOWL_TOP, FOOT, RAMPS, RING_LOW, SOFFIT
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(690., 1.6, 1100.)
STAIRS = [(814, 651.5), (1172, 655), (1172, 662), (1186, 664), (1240, 684), (1290, 697), (1330, 713), (1364, 724), (1364, 727), (1090, 733), (905, 736), (880, 736), (880, 690), (846, 668)]
SLOPE = [(1464, 607), (1482, 609.5), (1520, 617.5), (1580, 631), (1640, 648), (1660, 653.5), (1619, 661), (1600, 657), (1545, 636)]      # flat roof of the low wing
# top edges that face the sky: line, depth in px, how far it covers below the edge
LEDGES = [([(136, 541.5), (200, 533), (260, 527.5), (330, 523.5), (420, 520.5), (520, 519.5), (700, 520), (860, 523), (1000, 528), (1100, 532), (1200, 541), (1300, 550), (1394, 561.5)], 3.4, .8), ([(1404, 563.5), (1430, 570), (1450, 577), (1463, 586)], 2.6, .8), ([(46, 577), (56, 568), (80, 558.5), (105, 551), (134, 544.5)], 2.6, .7),
          ([(0, 611.5), (44, 608.5), (100, 609), (186, 616)], 3.0, .8), ([(196, 617), (320, 628), (420, 638), (482, 645)], 2.6, .7), ([(196, 599.5), (322, 599.5)], 2.4, .6), ([(327, 584), (345, 584), (386, 592.5), (420, 606), (525, 617.5), (599, 622)], 2.8, .7), ([(600, 621.5), (708, 625)], 2.8, .7),
          ([(109, 710), (195, 701), (330, 687), (480, 671.5), (600, 659), (688, 652.5), (766, 652.5)], 3.6, .9), ([(764, 634), (781, 634.5), (878, 692)], 4.2, 2.6), ([(858, 692.5), (879, 692.5)], 2.6, .8),
          ([(1173, 635.5), (1192, 637), (1238, 657), (1275, 658), (1365, 706)], 2.8, .7), ([(1200, 638.5), (1240, 638.5), (1440, 643), (1468, 644)], 2.6, .7), ([(1468, 644.5), (1584, 678)], 2.6, .7), ([(1296, 662), (1400, 669), (1484, 677)], 2.8, .8), ([(1619, 661), (1660, 654)], 2.0, .6)]
RAILS = [([(110, 687), (190, 677), (330, 663.5), (480, 647), (600, 637.5), (700, 633), (762, 633)], 1.5, .3), ([(196, 582), (300, 585), (345, 585.5), (383, 587.5), (520, 602), (560, 606), (683, 619)], 1.4, .3), ([(0, 592.5), (44, 589.5), (120, 588.5), (186, 588)], 1.3, .3), ([(822, 648), (840, 657), (862, 669), (904, 698)], 1.3, .3), ([(1182, 635), (1240, 658.5), (1275, 658.5), (1364, 697)], 1.3, .3), ([(1202, 625.5), (1440, 634), (1470, 634.5), (1584, 672)], 1.2, .3)]
CAP = [(718, 258), (735, 247), (760, 238), (790, 232), (830, 228.5), (874, 227.5), (918, 228.5), (958, 232), (990, 238), (1013, 247), (1031, 258), (1031, 180), (718, 180)]                  # rounded lantern roof above its rim
HOODS = [([(162.5, 449), (168, 445.8), (178, 443.4), (188, 442.6), (198, 443.6), (208, 447.2), (216, 452)], 3.2), ([(1075, 505), (1080, 502.2), (1088, 500.2), (1098, 499.8), (1107, 501.4), (1116, 505)], 2.6), ([(1537.5, 554), (1542, 552.2), (1549, 550.8), (1558, 550.8), (1564, 552.4), (1568.8, 554.8)], 2.0), ([(181.5, 758), (198.5, 758)], 1.6), ([(1085.5, 754.5), (1101.5, 754.5)], 1.5), ([(1546, 734.5), (1558, 734.5)], 1.2)]
SOIL = [[(219, 720.5), (232, 717), (268, 715), (290, 715), (320, 717.2), (332, 720.5), (318, 723), (290, 724.3), (258, 724.3), (232, 723)], [(1400, 714.8), (1418, 712.3), (1433, 711.2), (1452, 712.3), (1472, 714.8), (1456, 717), (1434, 718), (1412, 717)], [(1595, 709), (1608, 707.6), (1624, 707), (1642, 708.2), (1654, 710), (1640, 712), (1622, 712.7), (1606, 711.6)]]
RIMS = [([(217.5, 720.8), (232, 723.4), (258, 724.9), (290, 724.9), (318, 723.4), (333, 720.8)], 2.4), ([(1398.6, 715.3), (1412, 717.4), (1434, 718.4), (1456, 717.4), (1473.4, 715.3)], 1.9), ([(1593.6, 709.8), (1606, 712), (1622, 713.1), (1640, 712.4), (1655, 710.4)], 1.7)]
TRACKS = [([(1050, 735), (900, 800), (700, 941)], 1.2), ([(1672, 760), (1250, 748), (1100, 737)], 1.0), ([(0, 735), (120, 742), (420, 775), (800, 850), (1000, 941)], .9), ([(1140, 734), (1350, 830), (1672, 900)], .8)]


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); lip = ndi.grey_dilation(np.maximum(ob, om), (5, 3)); wind = noise((H, W), (3, 26), 4701) + .5 * noise((H, W), (2, 8), 4702); hp = lu - ndi.gaussian_filter(lu, 3)
    # lantern roof: full at the crown, thinner where it steepens towards the rim, seams of the sheets show through
    q = np.clip((Y - 195) / 34, 0, 1.6); e = np.abs(X - 874) / 157; cov = np.clip(1.02 - .10 * q - .26 * ss(.70, 1., e) - .28 * ss(.6, 2., wind) * ss(.3, 1, q) + .010 * np.clip(hp, -20, 4), 0, 1); m = ndi.gaussian_filter(poly(CAP), .6) * om * (Y < 262); A = merge(A, m * cov, 1.0 - .16 * ss(.0, 1.1, (X - 874) / 157) - .05 * q + .02 * wind)
    rimcap = np.clip(rim(om, 3, 1), 0, 1) * (Y < 264) * (X > 700) * (X < 1045); A = merge(A, rimcap * .95, np.full((H, W), .97))
    # roof rim seen edge-on: an even crest, thinning towards the steep ends
    hub = (X > 712) & (X < 1036); top = np.where(al > .5, Y, H).min(0); top = np.where(hub[0], np.interp(X[0], [700, 740, 780, 880, 940, 980, 1020, 1060], [267, 265, 264, 264, 265, 267, 270, 272]), top); top = ndi.gaussian_filter1d(top, 2.); x = X[0]; ok = (x > 14) & (x < 1577); slope = np.abs(np.gradient(top)); t = 4.4 * np.clip(1.15 - .85 * slope, .0, 1) * ok * (1 + .10 * np.clip(ndi.gaussian_filter1d(np.random.default_rng(4710).standard_normal(W), 9) * 6, -1.5, 1.5))
    d = Y + .5 - (top - t)[None]; crest = np.clip(d, 0, 1) * np.clip(top + 1.4 - Y, 0, 1) * (t > .3) * (1 - (X > 727) * (X < 1021) * (Y < top[None] - .6)); A = merge(A, crest * .97, .99 - .40 * np.clip(d / (t + 1.4)[None], 0, 1) ** 1.6)
    m = ndi.gaussian_filter(poly(SLOPE), .5) * om; A = merge(A, m * np.clip(.96 - .22 * ss(.7, 2., wind) - .10 * ss(-4, -16, hp), 0, 1), .93 + .02 * wind)
    far = np.maximum(ob, 0); A = merge(A, np.clip(rim(far, 4, 1), 0, 1) * (np.where(ob > .5, Y, H).min(0)[None] + 4 > Y) * (X > 1412) * (Y < 556) * .92, np.full((H, W), .95))
    # stairs: snow stays on the treads (light rows of BASE), worn away along the middle flight
    st = poly(STAIRS) * om * (1 - of); lr = ndi.gaussian_filter(lu, (.5, 4)); tread = ss(-5, 5, lr - ndi.gaussian_filter(lr, (4, 4))); worn = np.exp(-np.abs((X - 1010 - .35 * (Y - 650)) / 95) ** 3) + .5 * np.exp(-np.abs((X - 1130 - .5 * (Y - 650)) / 40) ** 2); spots = noise((H, W), (1.0, 6), 4720); A = merge(A, st * np.clip((.16 + .80 * tread) * (1 - .62 * np.clip(worn, 0, 1) * ss(-.9, .8, spots + .4)) - .10 * ss(.8, 2, spots), 0, 1), .80 + .17 * tread)
    n = 0
    for p, th, u in LEDGES + RAILS: n += 1; a, s = ledge(p, th, u, 4730 + n); A = merge(A, a * lip * .96, s)
    under = np.clip(Y - np.interp(X, *SOFFIT) - .5, 0, 1) * np.clip(np.interp(X, *RAMPS) - Y - 3.5, 0, 1) * (X > 200) * (X < 1462); drift = 1 - .75 * under
    return A[0] * drift * (1 - np.minimum(1.5 * glass, 1)) * (1 - of), A[1]


def front(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; tn = rd('terrain_near')[..., 3] / 255.; of = rd('occlusion_front')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); sm = ndi.gaussian_filter(lu, (.9, 1.8)); hp = 1.7 * (sm - ndi.gaussian_filter(lu, (4, 12))); foot = np.interp(X, *FOOT); depth = ss(735, 800, Y); rel = G.relief(4800, ((3.6, .055), (1.4, .035), (.6, .020)))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(TRACKS, (1., .85, .8, .7))]); prints = ss(-.2, 1., G.field(.7, 4803) + .5 * G.field(1.4, 4804)); thin = ss(.7, 2.1, G.field(5., 4805) + .7 * G.field(1.7, 4806)); joint = ss(-9, -26, hp) * depth       # joints of the slabs, not the grain of the stone
    foot_clear = 1 - np.clip(1.3 * rd('trunks_front')[..., 3] / 255., 0, 1)                          # stems stand in the snow of the planter, not behind it
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.18 + .30 * joint) - .10 * joint; cover *= .60 + .40 * ss(-.5, 3, Y - foot + noise((H, W), (1, 9), 4807)); A = merge(A, foot_clear * tn * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .003 * np.clip(hp, -16, 8) - .03 * thin)
    solid = ndi.grey_dilation(of * (1 - tn), (5, 3)); n = 0
    for p in SOIL: A = merge(A, foot_clear * ndi.gaussian_filter(poly(p), .5) * np.clip(.92 - .30 * ss(.4, 1.6, noise((H, W), (1.0, 3), 4811)), 0, 1), .90 + .03 * noise((H, W), (.8, 4), 4812))
    for p, t in HOODS + RIMS: n += 1; a, s = ledge(p, t, .6, 4820 + n); A = merge(A, a * .95 * solid, s)
    tw = rd('trunks_front')[..., 3] / 255.; up = np.clip(tw - .75 * np.roll(tw, 1, 0), 0, 1); hold = np.clip(1.5 * up, 0, 1) * ss(-.9, .5, noise((H, W), (2, 2.6), 4813)); return merge(A, .62 * hold, .97 * np.ones((H, W)))


TYPES = {'paving': ((0, 120, 255), .85), 'concrete': ((90, 160, 220), .65), 'scales': ((150, 150, 90), .55), 'roof_sheet': ((90, 90, 110), .85), 'metal': ((40, 40, 40), .55)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; lu = ndi.gaussian_filter(c @ L, 1.2); ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); tn = rd('terrain_near')[..., 3] / 255.; up = np.interp(X, *BOWL_TOP); low = np.interp(X, *BOWL_FOOT); arena = (X > 8) & (X < 1580)
    ring = np.interp(X, *RING_LOW); bowl = om * (Y >= up) * (Y < low - 1) * (X > 66) * (X < 1514); eave = om * (Y >= ring) * (Y < up) * arena; hood = om * (Y < 270) * (X > 700) * (X < 1045); post = of * (1 - tn) * (np.maximum.reduce([np.abs(X - x) < w for x, w in ((190, 28), (1095, 23), (1552, 18))])) * ~((X > 216) & (Y > 712)); slope = poly(SLOPE) * om
    M = dict(concrete=np.maximum(om, of * (1 - tn)), scales=bowl, metal=np.maximum(np.maximum(eave, post), ob), roof_sheet=np.maximum(hood, slope), paving=tn); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for n, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[n]; o[m > .5] = col; a = a * (1 - m) + w * m
    sf, rm = np.interp(X, *SOFFIT), np.interp(X, *RAMPS); a *= 1 - om * np.clip(Y - sf, 0, 1) * np.clip(rm - Y, 0, 1) * (X > 44) * (X < 1462) * .92; a *= 1 - .92 * om * poly([(0, 647), (62, 642), (186, 646), (400, 663), (108, 690), (108, 719), (0, 719)]); a *= 1 - .85 * np.clip(eave, 0, 1); a *= np.where(bowl > .5, .35 + ss(.5, 1., (Y - up) / np.maximum(low - up, 1)) * .3, 1)            # the bowl leans outwards under the roof: only driven rain reaches it
    dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; a *= al * (1 - (dry > .1)); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['concrete'][0]
    return np.dstack([o, a * 255]), {n: int((np.all(o == TYPES[n][0], axis=2) & (a > 0)).sum()) for n in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); g = rd('windows_mask')[..., 3] > 127; al = rd('base_reference')[..., 3]; sn = np.maximum(sb[..., 3], sf[..., 3] * (rd('trunks_front')[..., 3] == 0))
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_over_5px_above_base_px': int(((sn > 25) & (ndi.maximum_filter(al, (11, 7)) == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 2) & (al == 0)).sum())}}))
