#!/usr/bin/env python3
"""SURFACE of Skierniewice: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py).

Order: BASE back, trunks_back, crowns_back, BASE main, snow_cover_back, BASE front, ground_<season>, snow_cover_front.
snow_cover_back holds the trees behind the palace, roofs, ledges and entrance steps; it is cut by BASE front.
snow_cover_front holds the park lawn, forecourt, beds, near lawn and the shrubs of ground_winter, which stand before the facade.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_grodzisk_surface import ice, tread
from export_mszczonow_trunks import H, W, L, save, ss
from export_skierniewice_light import STEPS
from export_skierniewice_seasons import lawn
from export_town_surface import Ground, X, Y, cap, clumps, merge, noise, paint, poly, raise_up, rim

G = Ground(681., 1.6, 550.)                                                      # the model of lighting.json
MAIN = [(88, 397), (98, 394.5), (140, 377), (200, 357.5), (240, 347), (300, 332.5), (345, 325.5), (400, 321.5), (440, 319), (494, 315), (542, 313), (600, 310), (640, 307.5), (700, 304.5), (780, 301), (828, 298.5), (850, 308.5), (876, 320.5), (900, 330.5), (922, 340.5), (950, 351.5), (984, 364), (860, 367.5), (760, 370.5), (700, 373.5), (642, 376), (642, 357.2), (520, 363), (384, 368), (384, 384.5), (300, 388.5), (180, 393.5)]
WING = [(992, 441), (1000, 430), (1012, 419), (1048, 411), (1080, 401), (1100, 396.5), (1140, 386), (1166, 380.5), (1190, 381), (1230, 383.5), (1262, 383.5), (1289, 381.5), (1290, 414), (1303, 422), (1307, 428), (1240, 426), (1180, 423.5), (1128, 421), (1060, 430.5)]
TOWER = [(1295, 347.5), (1318, 336), (1340, 324.5), (1390, 299), (1424, 282), (1443, 273), (1470, 286), (1500, 301.5), (1520, 311), (1546, 323), (1500, 327.5), (1420, 337), (1360, 342)]
PATCH = [(1036, 399.5), (1049, 401), (1055, 405), (1047, 408.5)]                 # far slope behind the wing chimney
HIP = (1166, 380), (1128, 421)                                                   # wing: left slope lit, right one turned away
STACKS = [[(299, 299), (350, 300), (348, 326), (340, 325), (328, 338.5), (301, 341)], [(494, 285), (543, 286), (542, 313.5), (536, 312), (527, 328.5), (494, 329.5)], [(786, 270), (831, 276), (830, 299.5), (826, 298), (818, 314), (786, 315)], [(1049, 384), (1086, 385), (1085, 399), (1075, 404.5), (1050, 402)]]
TOPS = [([(297, 297.5), (328, 294), (352, 306)], 3.2), ([(491, 283), (526, 279.5), (547, 292.5)], 3.2), ([(782, 269), (820, 265), (836, 279.5)], 3.2), ([(1048, 379), (1074, 374.5), (1089, 382)], 2.6)]
CUPOLA = [([(643.5, 270), (647, 265), (652, 260.5), (655, 256)], 1.7), ([(659, 256), (662, 260.5), (667, 265), (670.5, 270)], 1.7), ([(640, 277.5), (650, 274.8), (664, 274.8), (673, 277.8)], 1.7), ([(639, 303.5), (647, 300), (668, 300), (675, 303.5)], 1.6), ([(653, 237.5), (657, 235.5), (661, 237.5)], 1.2)]
LEDGES = [
    ([(383, 367.5), (510, 362.5), (641.5, 357.5)], 3.4), ([(381, 394.3), (440, 391.5), (637, 384.5)], 1.7),                                   # parapet and the cornice below it
    ([(990, 368.5), (1016, 384.5), (1046, 406.5)], 1.6), ([(1555, 327.5), (1584, 343), (1613, 361.5)], 1.8), ([(1440, 270.5), (1445.5, 270.5)], 1.3),   # eaves turned away, finial
    ([(123, 443), (187, 440.8)], 2.7), ([(217, 440), (284, 437.5)], 2.7), ([(315, 437.5), (383, 434.8)], 2.7), ([(420, 435), (462, 432)], 2.5), ([(558, 431.3), (602, 429.5)], 2.5),
    ([(642, 430.2), (715, 426.6)], 2.7), ([(751, 425.5), (827, 423)], 2.7), ([(858, 422.8), (932, 420.8)], 2.7), ([(1378, 403), (1461, 396.3)], 2.8), ([(1562, 400.5), (1570, 400), (1596, 412.5)], 2.2),
    ([(81, 540.2), (180, 538.8), (275, 537.6), (384, 535.8)], 1.8), ([(629, 532.8), (700, 532), (800, 530.3), (925, 528.9), (984, 530)], 1.8), ([(985, 548.5), (1010, 545.8), (1060, 540), (1100, 536.3), (1148, 535.2), (1180, 536), (1300, 539.8)], 1.7), ([(1308, 538), (1380, 534), (1460, 530.8), (1550, 526.4), (1607, 540.5)], 1.8),
    ([(76, 568), (200, 566.3), (376, 563.8)], 2.6), ([(645, 562.5), (800, 559.3), (975, 556.8), (988, 560)], 2.6), ([(984, 578), (1010, 576), (1060, 572.7), (1130, 569), (1300, 573)], 2.4), ([(1308, 572.7), (1400, 568.6), (1500, 565.3), (1553, 564.2), (1610, 573.5)], 2.5),
    ([(80, 688), (386, 690)], 1.2), ([(640, 693), (984, 695)], 1.2), ([(1310, 702.3), (1470, 702), (1545, 703.5), (1605, 698)], 1.2),
    ([(376, 557.6), (500, 556.7), (616, 556), (646, 564)], 2.6), ([(385, 520.8), (451, 519.8), (545, 518.3), (613, 517.3), (625, 522)], 1.8)]                                                 # balcony slab, hand rail
SILLS = [[(133, 671.5), (178, 671.5)], [(227, 672), (273, 672)], [(325, 672.5), (373, 672.5)], [(652, 674.3), (706, 674.3)], [(762, 675), (817, 675)], [(867, 675.5), (925, 675.5)], [(1036, 678), (1084, 678)], [(1170, 678.5), (1224, 678.5)], [(1237, 678.5), (1289, 678.5)], [(1389, 680), (1456, 680)], [(1566, 680), (1588, 679.5)]]
LAMPS = [[(428 + d, 614.5), (432 + d, 608.5), (435.3 + d, 605.5), (438.6 + d, 608.5), (442.3 + d, 614.5)] for d in (0, 140.6)]
PIPES = [(386, 393, 402, 712), (635.5, 641.5, 550, 712), (1001, 1010, 438, 715), (1299.5, 1309, 432, 720), (983, 991, 688, 718)]
KERB = [(0, 721.5), (100, 722.7), (200, 723.5), (300, 724.3), (340, 720.6), (388, 714.5)], [(0, 724.5), (100, 725.5), (200, 726.2), (300, 727.2), (340, 723.5), (388, 716)]      # visible face: upper and lower edge
KERB2 = [(610, 726), (640, 729.5), (800, 733.3), (1040, 740.2), (1200, 747.8), (1300, 753.8), (1400, 759), (1450, 760), (1490, 758.7), (1550, 750), (1600, 740), (1650, 730.5)], [(610, 728), (640, 732.5), (800, 737), (1040, 743.6), (1200, 751.8), (1300, 757.8), (1400, 764), (1450, 765), (1490, 763.4), (1550, 754), (1600, 743.5), (1650, 733)]
LAWN = [(-400, 743), (0, 744.5), (300, 746.5), (640, 760), (760, 768), (840, 775), (900, 781.5), (950, 787), (1000, 793), (1040, 802), (1070, 814), (1090, 830), (1098, 846), (1095, 860), (1080, 876), (1050, 893), (1012, 908), (990, 921), (950, 934), (925, 942)]
LAWN_FACE = [(1097, 846), (1090, 862), (1070, 878), (1035, 894), (1000, 908), (950, 925), (903, 942), (925, 942), (950, 934), (990, 921), (1012, 908), (1050, 893), (1080, 876), (1095, 860), (1098.5, 847)]
RIGHT = [(1674, 777.5), (1650, 786), (1630, 793), (1625, 800), (1629, 807), (1640, 815), (1674, 829)]
RIGHT_FACE = [(1625, 800), (1631, 804.5), (1640, 809.5), (1674, 821.5), (1674, 829), (1640, 815), (1629, 807)]
EDGE = [(0, 711.5), (80, 709.5), (380, 710), (400, 716), (435, 717), (578, 717), (612, 720), (640, 713), (800, 715), (985, 718), (1125, 724), (1310, 722), (1525, 731), (1604, 725), (1640, 717), (1672, 718)]                       # where the ground meets the walls
WALK = [(508, 721), (503, 727), (496, 735), (488, 741)]                            # from the door to the wheel tracks


def shrub_mask(rd):
    """Plants of ground_winter without the lawn and without their painted contact shadow."""
    g = rd('ground_winter'); m = g[..., 3] / 255. * ss(4, 14, np.abs(g[..., :3] - (24, 20, 16)).max(2)) * (X > 380) * (X < 1482) * (Y < np.where(X < 640, 726, 757)); keep = ndi.grey_opening(m, (3, 3)) > .3; lab, n = ndi.label(keep); big = np.bincount(lab.ravel()); big[0] = 0
    return np.where(ndi.binary_dilation(np.isin(lab, np.flatnonzero(big > 200)), np.ones((5, 5))), np.maximum(m, g[..., 3] / 255. * ndi.binary_closing(keep, np.ones((5, 5)))), 0)


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front')); tb = rd('trunks_back')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W))
    # bare trees of the park; the lawn they stand on is covered in snow_cover_front, because ground_<season> repaints it
    stem = ndi.grey_dilation(ndi.grey_opening(tb, (1, 9)), (1, 5))
    for solid, t, k in ((5, 3, .95), (3, 2, .82), (1, 1, .32)): r = ndi.gaussian_filter(rim(tb, t, solid) * (1 - stem * (Y > 560)), .45); A = merge(A, np.clip(r * 1.25, 0, 1) * k, np.full((H, W), .87))
    A = A[0] * (1 - om) * (Y < 640), A[1]
    C = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, 4); seams = ndi.gaussian_filter(np.clip(-hp - 5, 0, 26), .5); stacks = np.maximum.reduce([poly(p) for p in STACKS])
    # copper roofs: even cover, standing seams just readable, thinner along the eaves
    turned = ss(-3, 3, X - np.interp(Y, [p[1] for p in HIP], [p[0] for p in HIP])); shade = np.zeros((H, W))
    for x, y, s in ((324, 338, .10), (518, 326, .10), (812, 312, .10)): shade = np.maximum(shade, s * ss(1.1, .2, np.hypot((X - x - 14) / 30, (Y - y) / 9)))       # soft shadow beside the stacks
    for i, (p, tone) in enumerate([(PATCH, .90), (MAIN, .975 - shade), (WING, .975 - .10 * turned), (TOWER, .97)]):
        m = poly(p); a, s = ice(raise_up(m, np.full((H, W), 1.8)) * (1 - stacks), tone, 720 + 2 * i, lu); low = np.where(m.max(0) > .5, H - 1 - np.argmax(m[::-1] > .5, 0), 0).astype(float)[None, :]
        thin = ss(5, .5, low - Y) * ss(-.2, 1.5, noise((H, W), (2.2, 5), 730 + i)); C = merge(C, a * (1 - .011 * seams) * (1 - .55 * thin), s - .005 * seams - .05 * ss(4, 0, low - Y))
    for i, (p, t) in enumerate(TOPS): C = merge(C, *cap(p, t, 740 + i, under=1.6))
    for i, (p, t) in enumerate(CUPOLA): C = merge(C, *cap(p, t, 750 + i, under=.5))
    F = np.zeros((H, W)), np.ones((H, W))
    for i, (p, t) in enumerate(LEDGES): F = merge(F, *cap(p, t, 760 + i))
    for i, p in enumerate(SILLS): F = merge(F, *cap(p, 2.4, 800 + i))
    pipe = np.maximum.reduce([np.clip(X - x0 + 1, 0, 1) * np.clip(x1 - X, 0, 1) * (Y > y0) * (Y < y1) for x0, x1, y0, y1 in PIPES]); C = merge(C, F[0] * (1 - pipe), F[1])
    for i, p in enumerate(LAMPS): C = merge(C, *cap(p, 1.7, 820 + i, under=.6))
    # entrance steps: treads only, the middle is trodden
    mid = ss(1.15, .5, np.abs(X - 511) / 26 + .16 * noise((H, W), (2, 7), 822)); sp = ss(-.4, 1.0, noise((H, W), (1, 3), 823))
    for i, (p, t) in enumerate((([(460, 711.4), (554, 711.4)], 1.9), ([(437.5, 716.7), (577, 716.7)], 2.4))): a, s = tread(p, t, 824 + i, 1); C = merge(C, a * (1 - mid * (.40 + .35 * sp)) * .97, s - .14 * mid * sp)
    C = C[0] * ndi.grey_dilation(om, (9, 7)) * (1 - (X > 484) * (X < 542) * (Y < 709) * (Y > 592)), C[1]
    n = merge(A, *C); return n[0] * (1 - of), n[1]


def band(e, soft=.8):
    """Coverage between two polylines sampled per column."""
    u, l = (np.interp(X[0], [q[0] for q in p], [q[1] for q in p])[None, :] for p in e); inside = (X >= e[0][0][0]) * (X <= e[0][-1][0]); return np.clip((Y - u) / soft + .5, 0, 1) * np.clip((l - Y) / soft + .5, 0, 1) * inside


def bed_mask():
    return np.maximum(poly([(4, 717), (60, 712), (100, 707), (384, 707), (384, 714), (340, 719), (300, 723), (0, 720.5)]), poly([(612, 727), (640, 711), (984, 714), (1125, 721), (1310, 718), (1525, 728), (1606, 733), (1550, 747), (1490, 756.5), (1440, 758), (1200, 746), (1040, 738.5), (640, 728)]))


def lawn_dist():
    """Metres on the ground from the outer edge of the lawn kerb; the drive follows it."""
    q = [G.at(*p) for p in LAWN]; d = np.full((H, W), 1e9)
    for (x0, z0), (x1, z1) in zip(q, q[1:]): t = np.clip(((G.x - x0) * (x1 - x0) + (G.z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); d = np.minimum(d, np.hypot(G.x - x0 - t * (x1 - x0), G.z - z0 - t * (z1 - z0)))
    return d


def front(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back')); tb = rd('trunks_back')[..., 3] / 255.; gw = rd('ground_winter'); sh = shrub_mask(rd); A = np.zeros((H, W)), np.ones((H, W))
    grass = np.maximum(poly(LAWN + [(-400, 942)]), poly(RIGHT)); face = np.maximum(np.maximum(band(KERB), band(KERB2)), np.maximum(poly(LAWN_FACE) * ss(846, 874, Y), poly(RIGHT_FACE) * ss(800, 812, Y)))
    rel = G.relief(840, ((3.2, .055), (1.1, .035), (.42, .020))); prints = ss(-.2, 1.0, G.field(.5, 843) + .5 * G.field(1.1, 844))
    d = lawn_dist() + .05 * G.field(1.6, 845); rut = np.maximum(ss(.20, .10, np.abs(d - 1.95)), ss(.20, .10, np.abs(d - 3.45))) * (1 - grass); walk = G.track(WALK, .42) * (1 - grass); ways = np.maximum(rut, walk)
    drift = ss(-1, 1.3, noise((H, W), (1, 22), 846)); edge = np.interp(X[0], [q[0] for q in EDGE], [q[1] for q in EDGE])[None, :]; wall = ((X > 80) & (X < 432) | (X > 582) & (X < 1606)) * 1.
    # soil lumps and turf still give the cover a little life
    soil = ss(75, 45, lu) * (Y < 757) * (1 - grass); lumps = soil * ss(-3, 6, lu - ndi.gaussian_filter(lu, 2.5)) * .10
    # snow lies higher on the lawn than on the drive; its edge casts a thin shade on the drive
    step = np.clip(ndi.shift(grass, (1.6, 1.6), order=1, mode='nearest') - grass, 0, 1) * ss(740, 860, Y)
    beyond = np.clip(ndi.gaussian_filter(ndi.shift(grass, (-1.6, .8), order=1, mode='nearest'), .5) - grass, 0, 1); hp = lu - ndi.gaussian_filter(lu, (2.5, 5)); drive = (1 - grass) * of * (1 - ss(-1, 1, bed_mask() - .5))
    A = merge(A, ob * (1 - tb) * (1 - om) * .97, .90 + .05 * noise((H, W), (1.2, 16), 710) + .04 * ss(712, 696, Y))
    rise = np.interp(X[0], np.arange(W), ndi.gaussian_filter1d(np.random.default_rng(847).standard_normal(W), 18) * 6)[None, :]; q = np.maximum(of, np.clip(Y - edge + 2.4 + np.clip(rise, -1.2, 1.2), 0, 1) * wall * (Y < edge + 12)); bare = rut * (.42 + .30 * prints) + walk * (.30 + .30 * prints)
    A = merge(A, q * (1 - np.clip(bare, 0, .8)) * (1 - .80 * face) * .985, .905 + .125 * rel + .03 * grass + lumps - .10 * ways - .08 * ways * prints - .16 * step - .20 * beyond - drive * (.045 - .0045 * np.clip(hp, -14, 8)) - .12 * face - .08 * ss(8, 0, Y - edge) * (Y > edge) * wall)
    # shade under the shrubs, then the shrubs themselves
    low = np.where(sh.max(0) > .5, H - 1 - np.argmax(sh[::-1] > .5, 0), 0).astype(float)[None, :]; low = ndi.gaussian_filter(ndi.median_filter(low, (1, 9)), (0, 3)); sh = sh * ss(1.2, 4.2 + 1.5 * drift, low - Y)      # the feet stand in snow
    foot = ndi.gaussian_filter(np.clip(ndi.shift(sh, (2.5, 5), order=1) - sh, 0, 1), 1.6) * (Y > 700); A = A[0], A[1] - .30 * foot; A = A[0] * (1 - sh), A[1]
    F = np.zeros((H, W)), np.ones((H, W)); g = np.dstack([gw[..., :3], sh * 255]); hedge = (X > 1083) * 1.
    top = np.where(sh.max(0) > .5, np.argmax(sh > .5, 0), H).astype(float); up = np.clip((Y - top[None, :]) / 60, 0, 1)
    a, s = clumps(g, .30, 1.35, 2.4); F = merge(F, a * (1 - hedge) * (.92 - .42 * up), s)
    r = ndi.gaussian_filter(rim(sh, 2, 3), .5) * (1 - hedge); F = merge(F, np.clip(r * 1.3, 0, 1) * .9 * sh, np.full((H, W), .96))
    # leafless hedge: a pillow on its flat top, ragged below, a little caught on the twigs of the face
    f = (lambda v: v / v.std()); w1, w2, w3 = (f(ndi.gaussian_filter1d(np.random.default_rng(850 + i).standard_normal(W), sg)) for i, sg in enumerate((14, 3.0, 1.3)))
    ht = ndi.gaussian_filter1d(ndi.median_filter(np.where(top < H, top, 757), 25), 4); ht = np.where((X[0] > 1205) & (X[0] < 1345), np.interp(X[0], [1205, 1345], [ht[1205], ht[1345]]), ht)      # the junipers behind the hedge stand out above it
    ht = ndi.gaussian_filter1d(np.where(X[0] > 1436, np.minimum(ht, ht[1436] + .5 * (X[0] - 1436)), ht), 5); end = np.clip(np.minimum(X[0] - 1086, 1459 - X[0]) / 14, 0, 1) ** .5; hi, lo = ht - 3.6 * end - .5 * w1 + 1.5, ht + 1.5 + end * (4.6 + 1.0 * w1 + 1.3 * w2 + .9 * w3)
    F = merge(F, np.clip(Y - hi + 1, 0, 1) * np.clip(lo - Y, 0, 1) * (end > 0) * .98, .99 - .20 * ss(lo - 5, lo + 1, Y))
    a, s = clumps(g, .10, 1.1, 1.6); F = merge(F, a * hedge * (Y < hi) * .9, s); r = ndi.gaussian_filter(rim(sh, 2, 1), .5) * hedge * (Y < hi); F = merge(F, np.clip(r * 1.2, 0, 1) * .85 * sh, np.full((H, W), .96))
    a, s = clumps(g, .55, 1.7, 1.6); F = merge(F, a * hedge * (Y > lo - 1) * (.16 + .55 * ss(lo + 34, lo, Y)), s - .07)
    return merge(A, *F)


TYPES = {   # code colour, wettability (alpha)
    'paving': ((0, 120, 255), 1.0), 'stone': ((90, 160, 220), .85), 'soil': ((120, 70, 40), .90), 'turf': ((60, 170, 60), .55), 'roof_sheet': ((90, 90, 110), .85), 'metal': ((40, 40, 40), .55), 'wood': ((160, 110, 60), .45), 'plaster': ((240, 220, 150), .28)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; r, g, b = (c[..., i] for i in range(3)); lu = c @ L; om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back')); glass = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; M = {'plaster': al.copy()}
    stacks = np.maximum.reduce([poly(p) for p in STACKS]); green = ndi.grey_closing(ss(3, 14, g - r), (3, 3)) * om; caps = np.maximum.reduce([cap(p, t + 1, 1, under=2.2)[0] for p, t in TOPS])
    roofs = np.maximum.reduce([raise_up(poly(p), np.full((H, W), 1.5)) for p in (PATCH, MAIN, WING, TOWER)]) * (1 - stacks); cup = (X > 636) * (X < 678) * (Y > 200) * (Y < 310) * 1.
    M['roof_sheet'] = np.maximum(np.maximum(roofs, cup), np.maximum(caps, green * (Y < 445))) * om
    pipe = np.maximum.reduce([(X >= x0) * (X <= x1) * (Y >= y0) * (Y <= y1) * 1. for x0, x1, y0, y1 in PIPES]); rail = (X > 383) * (X < 628) * (Y > 515) * (Y < 558) * ss(92, 66, lu); lamp = np.maximum.reduce([(abs(X - x) < 11) * (Y > 600) * (Y < 648) * ss(95, 70, lu) for x in (436, 577)]); sheet = np.maximum.reduce([cap(p, .8, 1, under=2.2)[0] for p in [q for q, t in LEDGES[5:19]] + SILLS]) * ss(150, 115, lu)
    M['metal'] = np.maximum.reduce([pipe * ss(1, 9, g - r), rail, lamp, sheet]) * om
    M['wood'] = np.maximum(poly([(484, 709), (484, 624), (487, 611), (495, 601), (505, 595.5), (513, 594), (521, 595.5), (531, 601), (539, 611), (541.5, 624), (541.5, 709)]), 0) * om * ss(135, 110, lu)
    grass = np.maximum(lawn(base, np.zeros_like(base), 'spring')[..., 3] / 255. * of, ob); kerb = np.maximum.reduce([band((LEFT_KERB_TOP, KERB[1])), band((RIGHT_KERB_TOP, KERB2[1])), poly(LAWN + [(-400, 942)]) * (1 - grass) * (X > 860), poly(RIGHT) * (1 - grass)]) * of
    plinth = om * (1 - green) * (Y > np.interp(X, [80, 386, 640, 984, 1100, 1310, 1545, 1606], [688, 690, 693, 695, 698, 702, 703.5, 698])) * (1 - (X > 484) * (X < 542) * (Y < 709.5)); M['stone'] = np.maximum(np.maximum(kerb, poly(STEPS) * om), plinth)
    M['soil'] = bed_mask() * of * (1 - kerb) * ndi.grey_closing(ss(110, 85, lu), (5, 9)); M['turf'] = grass; M['paving'] = of
    o = np.zeros((H, W, 3)); a = np.zeros((H, W))
    for t in ('plaster', 'roof_sheet', 'wood', 'metal', 'paving', 'soil', 'stone', 'turf'): m = np.clip(M[t], 0, 1); col, w = TYPES[t]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - glass); o[a <= 0] = 0; return np.dstack([o, a * 255]), {t: int((np.all(o == TYPES[t][0], axis=2) & (a > 0)).sum()) for t in TYPES}


LEFT_KERB_TOP = [(0, 718.8), (100, 719.8), (200, 720.6), (300, 721.8), (340, 718.5), (388, 713.2)]
RIGHT_KERB_TOP = [(610, 724.5), (640, 727.3), (800, 730), (1040, 737.3), (1200, 744.8), (1300, 750.8), (1400, 755.6), (1450, 756.7), (1490, 755.4), (1550, 747.2), (1600, 737.2), (1650, 728.5)]


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    save(paint(back(rd)), o / 'snow_cover_back.png'); save(paint(front(rd)), o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); print(n)
