#!/usr/bin/env python3
"""SURFACE of Wiskitki: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py).

Order: BASE back, trunks_back, crowns_back, BASE main, snow_cover_back, trunks_front, crowns_front, BASE front, ground_<season>, snow_cover_front.
Both snow layers are already cut by everything that stands before them.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, cap, clumps, merge, noise, paint, poly, raise_up, rim
from export_wiskitki_seasons import CONIFERS, SHRUBS, lawn, soil

G = Ground(773., 1.35, 1400.)
ROOFS = {   # visible slopes and their eaves; chimneys are cut out
    'house_left': ([(-2, 645.5), (36, 649), (51, 658), (59, 658), (59, 652), (143, 660.5), (158, 670), (164, 670), (164, 663), (189, 666), (194, 670), (207, 675.5), (250, 698), (292, 719.5), (289, 720), (0, 700.5), (-2, 700.5)], [(-1, 701), (100, 708), (290, 720)], .97),
    'house_far': ([(250, 697), (266, 700), (276, 704), (310, 706), (357, 733), (296, 727)], [(297, 727), (356, 733)], .93),
    'house_right': ([(1520, 708), (1532, 701), (1582, 678), (1587, 678), (1601, 670), (1625, 659), (1634, 658), (1636, 668), (1643, 668), (1654, 659), (1673, 656.5), (1673, 702.5), (1586, 703.5)], [(1520, 708.5), (1586, 703), (1672, 702)], .96)}
CHIMNEYS = [(36, 60, 631), (143.5, 164.5, 645.5), (192, 208, 659), (265.5, 279, 690), (299, 306.5, 698.5), (1582, 1601, 653), (1634.5, 1653, 643)]
LEDGES = [   # top edge of sills, copings and cornices of the church and the belfry, depth in px
    ([(826, 298.5), (846, 298)], 2.6), ([(856, 296.5), (875, 296)], 2.6), ([(884, 294), (903, 293.5)], 2.6), ([(913, 292.5), (931, 292)], 2.6), ([(942, 289.5), (961, 289), (966, 293)], 2.6), ([(965, 298), (973, 299.5), (982, 306), (992, 314), (1001, 320)], 2.0),
    ([(844, 316.5), (857, 316.5)], 2.0), ([(872, 314), (886, 313.5)], 2.0), ([(901, 312), (915, 311.5)], 2.0), ([(929, 310), (944, 309.5)], 2.0), ([(898, 287.5), (914, 286.5)], 1.6), ([(930, 287.5), (943, 288)], 1.6),
    ([(819, 337), (890, 333), (961, 327.5), (966, 328.5)], 2.3), ([(966, 328.5), (1008, 359)], 1.5), ([(822, 462.5), (849, 460.5)], 2.4), ([(850, 461.5), (936, 459)], 2.0), ([(936, 457.5), (961, 455.5), (976, 466)], 2.2),
    ([(1263, 311.5), (1284, 311)], 2.6), ([(1295, 310), (1313, 309.5)], 2.6), ([(1322, 308), (1341, 307.5)], 2.6), ([(1352, 306.5), (1370, 305.5)], 2.6), ([(1381, 305), (1401, 304)], 2.6), ([(1402, 314), (1415, 332)], 1.4),
    ([(1283, 330.5), (1297, 330.5)], 2.0), ([(1311, 328.5), (1325, 328)], 2.0), ([(1340, 327), (1354, 326.5)], 2.0), ([(1369, 325.5), (1383, 325)], 2.0), ([(1328, 302.5), (1344, 302)], 1.6),
    ([(1259, 351), (1330, 347), (1402, 342.5)], 2.3), ([(1403, 342.5), (1422, 372)], 1.2), ([(1261, 459.5), (1291, 458)], 2.4), ([(1292, 459), (1374, 457.5)], 2.0), ([(1374, 456), (1402, 454), (1409, 459)], 2.2), ([(1246, 449.5), (1268, 449.5)], 2.2),
    ([(1118, 343), (1060, 397), (1000, 448), (975, 470)], 2.4), ([(1121, 343), (1190, 400), (1262, 459)], 2.4), ([(1113, 334.5), (1117, 331)], 1.0), ([(1123, 331), (1127, 334.5)], 1.0),
    ([(813, 567.5), (820, 565), (849, 565)], 2.2), ([(932, 563), (966, 562)], 2.2), ([(1261, 562), (1294, 562)], 2.2), ([(1378, 561), (1409, 561.5), (1413, 566)], 2.2), ([(817, 669), (849, 668)], 2.2), ([(931, 667.5), (961, 666.5)], 2.2), ([(1261, 667), (1295, 667)], 2.2), ([(1379, 666), (1410, 666), (1421, 671)], 2.2), ([(1430, 673), (1443, 679)], 1.5),
    ([(886, 554.5), (907, 554.5)], 1.5), ([(1317, 561), (1342, 561)], 1.3), ([(1000, 668), (1043, 668)], 2.3), ([(1201, 667.5), (1245, 667.5)], 2.3), ([(1080, 655.5), (1101, 655)], 2.3), ([(1143, 655), (1164, 654.5)], 2.3),
    ([(1117, 632), (1098, 660), (1071, 698)], 1.6), ([(1124, 632), (1145, 660), (1172, 698)], 1.6), ([(1055, 706), (1071, 706)], 1.6), ([(1172, 706), (1188, 706)], 1.6), ([(1056, 700), (1063, 676)], .7), ([(1173, 700), (1179, 676)], .7),
    ([(1423, 537.5), (1454, 565), (1500, 610), (1521, 630)], 2.0), ([(1443, 721.5), (1453, 723)], 1.3), ([(1465, 725), (1473, 727)], 1.2), ([(1485, 729), (1492, 731)], 1.1), ([(1499, 734), (1505, 735)], 1.0),
    ([(392, 687.5), (448, 687)], 2.4), ([(478, 688.5), (501, 690.5)], 2.0), ([(367, 691), (374, 690)], 1.5), ([(377, 573), (389, 572.5)], 1.8), ([(453, 570.5), (475, 570.5)], 1.8), ([(505, 572), (512, 577)], 1.3)]
SILLS = [[(400, 684), (406, 676.5), (443, 676.5), (443, 686), (398, 687)], [(478, 678), (492, 678), (500, 689), (478, 688)]]     # broad sloping sills of the belfry
SPIRES = [[(919, 72), (879, 191), (885, 185), (891.5, 201), (906.5, 178.5), (922, 202), (935.5, 178.5), (951.5, 201), (956.5, 187.5), (961, 192)], [(1329, 98), (1298, 210), (1308, 197.5), (1319, 218), (1336, 191.5), (1355.5, 218), (1365, 196.5), (1374, 207)]]
PILLARS = [(161.5, 749, 142, 182, 757.5), (360.5, 751, 341, 380, 758.5), (591, 749, 573, 610, 757.5), (790, 749, 772, 808, 757), (938, 749, 920, 956, 757.5), (1061.5, 749, 1043, 1079, 757.5), (1182, 749, 1165, 1200, 757.5), (1370, 749.5, 1354, 1388, 757.5), (1571.5, 750, 1555, 1588, 758)]
FAR_PILLARS = [(333, 757, 327, 340, 761.5), (531, 756, 517, 542, 760.5), (645, 763, 639, 650, 766), (748, 763, 740, 756, 766), (1551, 758, 1533, 1562, 761)]
COPING = [[(167, 826.5), (343, 828.5)], [(375, 827), (574, 827.3)], [(599, 827.6), (773, 829.4)], [(805, 829.3), (921, 830.6)], [(953, 830.6), (1045, 832)], [(1196, 832), (1355, 834.6)], [(1387, 835), (1555, 836.6)], [(1587, 836.6), (1672, 837.4)]]
BENCHES = [([(395, 809.6), (481, 811)], [(383, 826.4), (476, 826.6)]), ([(768, 812), (854, 813)], [(761, 830.8), (850, 831.6)]), ([(1331, 817), (1418, 818)], [(1331, 836.6), (1419, 837.6)])]
KERB_FACES = [[(0, 887.5), (280, 891), (506, 862.5), (506, 868), (280, 901), (0, 897)], [(803, 900.5), (1100, 906), (1467, 914), (1467, 924.5), (1100, 917), (803, 910)]]
PATH = [(1121, 853), (1000, 853), (820, 868), (735, 895), (655, 960)]                                           # from the gate round the bed to the viewer


def back(rd, tr):
    A = np.zeros((H, W)), np.ones((H, W)); base = rd('base_reference'); lu = base[..., :3] @ L; om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back')); tb = tr['back'][..., 3] / 255.; free = 1 - om
    # far trees behind the church and the belfry
    for solid, t, k in ((3, 2, .85), (1, 1, .34)): r = ndi.gaussian_filter(rim(tb, t, solid), .45); A = merge(A, np.clip(r * 1.25, 0, 1) * k * free * ss(800, 770, Y), np.full((H, W), .84))
    clear = free * (1 - tb)
    B = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, (3, 8))
    for i, (r, (pts, eave, tone)) in enumerate(ROOFS.items()):
        m = poly(pts); worn = noise((H, W), (5, 16), 300 + i); s = tone - .05 + .0035 * np.clip(hp, -14, 10) + .022 * noise((H, W), (4, 12), 310 + i); B = merge(B, m * (.965 - .10 * ss(1.0, 2.0, worn)), s)
        low = np.interp(X[0], [p[0] for p in eave], [p[1] for p in eave]); B = B[0], B[1] - .16 * m * ss(low - 5, low - 1, Y)      # rounded lip over the gutter
        a, s = cap(eave, 2.2, 320 + i, under=1.2); B = merge(B, a, s * .97)
        ridge = m * (1 - np.roll(m, 2, 0)) * (ob > .5); B = merge(B, raise_up(ridge, np.full((H, W), 1.6)) * .9 * (1 - ndi.grey_erosion(m, (3, 3))) * (Y < low - 6), np.full((H, W), .98))
    for i, (x0, x1, y) in enumerate(CHIMNEYS): B = merge(B, *cap([(x0, y + .5), (x1, y + .5)], 3.0, 330 + i))
    for i, (ax, ay, x0, x1, y) in enumerate(FAR_PILLARS): B = merge(B, poly([(x0, y + .5), (ax, ay - 1.8), (x1, y + .5)]) , .96 - .18 * ss(ax - 2, ax + 4, X))
    B = merge(B, *cap([(519, 804.6), (640, 801), (773, 797.4)], 1.8, 340)); far = ob * ss(786, 799, Y) * (Y < 812) * (X > 512) * (X < 776) * (lu > 40); B = merge(B, far * .55 * (Y < np.interp(X, [519, 773], [803, 796])), np.full((H, W), .84))
    A = merge(A, B[0] * clear, B[1])
    # church and belfry: only ledges, copings, sills and the flared foot of the belfry roof
    C = np.zeros((H, W)), np.ones((H, W))
    for i, (pts, t) in enumerate(LEDGES):
        p = pts if pts[-1][0] >= pts[0][0] else pts[::-1]; C = merge(C, *cap(p, t, 400 + i))
    for i, p in enumerate(SILLS): C = merge(C, poly(p) * .95, .93 - .10 * ss(676, 689, Y))
    roof = poly([(443, 380), (436, 396), (420, 440), (400, 480), (378, 510), (359, 525), (377, 515.5), (475, 513), (518, 526), (497, 503), (476, 462), (460, 420), (449, 392)]); course = noise((H, W), (.8, 3), 501) + .7 * noise((H, W), (6, 6), 502)
    k = np.clip(ss(462, 512, Y) * 1.05 + .20 * course * ss(440, 480, Y) - .06, 0, .95) + .20 * ss(.7, 1.8, course) * ss(400, 440, Y); s = .92 + .004 * np.clip(hp, -18, 10) - .10 * ss(440, 500, X); C = merge(C, roof * om * np.clip(k, 0, .95), s)
    C = merge(C, *cap([(360, 525), (377, 515.5), (475, 513), (517, 526)], 2.0, 503, 1.0))
    for pts, y0, y1 in ((SPIRES[0], 120, 196), (SPIRES[1], 140, 212)):     # steep slate: dust between the courses only
        c = noise((H, W), (.7, 2.2), y0) + .8 * noise((H, W), (6, 5), y1); C = merge(C, ndi.gaussian_filter(poly(pts), .5) * om * .46 * ss(.1, 2.1, c + 1.2 * ss(y0, y1, Y) - .4), .88 - .06 * ss(0, 20, X - pts[0][0]))
    near = ndi.grey_dilation(om, (9, 5)); C = C[0] * near * (1 - of * (1 - np.clip((750 - Y) / 2, 0, 1))), C[1]
    A = merge(A, C[0], C[1]); return A


def front(rd, tr):
    base = rd('base_reference'); of = rd('occlusion_front')[..., 3] / 255.; near = rd('terrain_near')[..., 3] / 255.; far = rd('terrain_far')[..., 3] / 255. * (Y > 803) ; tf = tr['front'][..., 3] / 255.; con = rd('crowns_winter_front'); ca = con[..., 3] / 255.; gw = rd('ground_winter')
    A = np.zeros((H, W)), np.ones((H, W)); see = 1 - of
    for solid, t, k in ((5, 3, .95), (3, 2, .75), (1, 1, .30)): r = ndi.gaussian_filter(rim(tf, t, solid), .5); A = merge(A, np.clip(r * 1.3, 0, 1) * k * see * (1 - ca) * ss(812, 790, Y), np.full((H, W), .90))
    a, s = clumps(con, .05, .85); top = np.maximum(a * .96, ndi.gaussian_filter(rim(ca, 2), .5) * .9); A = merge(A, top * see, s)
    # turf and paths behind the fence
    lm = np.clip(far + lawn(base, 'winter')[..., 3] / 255., 0, 1); lm = ndi.grey_closing(lm, (5, 7)) * (Y > 803) * (Y < 848); foot = np.maximum(tf * ss(822, 818, Y), ca * ss(822, 818, Y)); rel = G.relief(601)
    lu = base[..., :3] @ L; red = (base[..., 0] > 1.45 * base[..., 2]) & (base[..., 0] > 1.3 * base[..., 1]); vis = np.maximum(see, np.maximum(lawn(base, 'winter')[..., 3] / 255. * ss(44, 72, lu), ss(66, 98, lu) * (Y > 805)) * (1 - ndi.binary_dilation(red)))      # DEPTH V1 keeps slivers of turf in the front plane
    yard = raise_up(lm, np.full((H, W), 2.)); s = .90 + .10 * rel - .07 * ss(824, 812, Y); A = merge(A, yard * (1 - foot) * vis * (1 - near) * .97, s)
    # square and beds
    t = G.depth(7.5); faces = np.maximum(*(poly(p) for p in KERB_FACES)); drift = ss(-.6, 1.2, noise((H, W), (1.2, 14), 602)); fy = np.zeros((H, W))
    for p in KERB_FACES:                                                                  # the lower half of each kerb stone is buried
        n = len(p) // 2; hi = np.interp(X[0], [q[0] for q in p[:n]], [q[1] for q in p[:n]]); lo = np.interp(X[0], [q[0] for q in p[n:]][::-1], [q[1] for q in p[n:]][::-1]); fy = np.maximum(fy, poly(p) * ss(.62, .40, (Y - hi) / (lo - hi) + .16 * (drift - .5)))
    sh = np.zeros((H, W))
    for k, cx, fo, w, h, _ in SHRUBS:
        box = (abs(X - cx) < w * .56) * (Y > fo - h - 4) * (Y < fo + 5); v = box * (gw[..., 3] > 150) * (gw[..., :3] @ L > 16 if k == 'gold' else 1.)
        sh = np.maximum(sh, v * ss(fo - 1.5, fo - 3.5, Y + .8 * noise((H, W), 2, 7)))
    path = G.track(PATH, .62); prints = ss(-.2, 1.0, G.field(.62, 603) + .5 * G.field(1.3, 604)); worn = path * (.30 + .34 * prints)
    rel = G.relief(605); s = .885 + .13 * rel - path * (.10 + .10 * prints)
    for p in KERB_FACES:                                                                  # soft shade at the foot of the kerb, light lip on its top
        n = len(p) // 2; hi = np.interp(X[0], [q[0] for q in p[:n]], [q[1] for q in p[:n]]); lo = np.interp(X[0], [q[0] for q in p[n:]][::-1], [q[1] for q in p[n:]][::-1]); on = (X >= p[0][0]) * (X <= p[n - 1][0]); s = s - on * .13 * ss(9, 0, Y - lo) * (Y > hi + 1) + on * .06 * ss(5, 0, hi - Y) * (Y <= hi + 1)
    q = near * (1 - fy); edge = raise_up(near, t * (.75 + .5 * drift)) * (1 - near); s = s - .10 * ss(12, 0, Y - (ndi.maximum_filter1d(np.argmax(near > .5, 0), 1)[None, :])) * (near > .5)
    A = merge(A, q * (1 - sh) * (1 - worn) * .985, s); A = merge(A, edge * (Y > 836) * ss(0, 1, near.any(0)[None, :] * 1.) * .97, .90 + .05 * rel)
    # shrubs carry a white crown; the low juniper is almost buried
    a, sc = clumps(np.dstack([gw[..., :3], sh * 255]), .1, 1.0, 2.4); a = ndi.gaussian_filter(a, .4) * .9; B = a, sc
    for i, (k, cx, fo, w, h, _) in enumerate(SHRUBS):
        n = noise((H, W), 2.0, 620 + i)
        if k == 'gold': u = (X - cx) / (w * .53); v = (Y - (fo - h * .52)) / (h * .56); q = 1 - np.hypot(u, v); hood = ss(0, .10, q) * ss(.42, .20, v + .35 * u ** 2 + .10 * n + .25); B = merge(B, hood, 1.0 - .20 * ss(-.1, .9, u) - .10 * ss(-.5, .2, v))      # rounded white crown, sides stay green
        else: u = (X - cx) / (w * .52); v = (Y - (fo - h * .45)) / (h * .50); q = 1 - np.hypot(u, v); B = merge(B, ss(0, .25, q) * ss(.05, .55, .62 + .42 * n - .1 * v), .93 - .10 * ss(-.4, .8, v) + .02 * n)                                  # low juniper: a hump with a few tufts showing
    A = merge(A, *B)
    # masonry, benches, lamp
    F = np.zeros((H, W)), np.ones((H, W))
    for i, p in enumerate(COPING): F = merge(F, *cap(p, 3.4, 700 + i, under=2.2))
    for i, (ax, ay, x0, x1, y) in enumerate(PILLARS):
        z = lambda d: [(x0 - .5, y + 1), (x0 + 1, y - 1.8 - d * .3), (ax - 5, ay + .6 - d), (ax, ay - .4 - d), (ax + 5, ay + .6 - d), (x1 - 1, y - 1.8 - d * .3), (x1 + .5, y + 1)]
        F = merge(F, poly(z(3.2)), .98 - .15 * ss(ax - 1, ax + 5, X) - .12 * ss(y - 3, y + 1, Y))
    # snow on coping lies behind the benches: cut it where bench wood is, then add the bench snow
    bw = np.zeros((H, W))
    for b, s2 in BENCHES: bw = np.maximum(bw, poly([(b[0][0], b[0][1]), (b[1][0], b[1][1]), (s2[1][0], s2[1][1] + 4), (s2[0][0], s2[0][1] + 4)]))
    lamp = (abs(X - 693.5) < 14) * (Y > 600) * of * (base[..., :3] @ L < 95); F = F[0] * (1 - bw * .999) * (1 - lamp), F[1]
    for i, (b, s2) in enumerate(BENCHES): F = merge(F, *cap(b, 3.0, 720 + i)); F = merge(F, *cap(s2, 3.6, 730 + i, under=1.6))
    for i, (p, t2) in enumerate([([(678.5, 601.5), (686, 599.5), (702, 599.5), (710, 601.5)], 2.4), ([(686, 594.5), (694, 591.5), (702, 594.5)], 2.2), ([(691, 583), (697, 583)], 1.4), ([(685, 815.5), (702, 815.5)], 1.5), ([(681, 862.5), (707, 862.5)], 2.0)]): F = merge(F, *cap(p, t2, 740 + i))
    return merge(A, *F)


TYPES = {   # code colour, wettability (alpha), darkening and gloss for the renderer
    'paving': ((0, 120, 255), 1.0), 'stone': ((90, 160, 220), .85), 'soil': ((130, 80, 40), .80), 'turf': ((60, 170, 60), .55), 'roof_tile': ((200, 60, 60), .80), 'roof_slate': ((90, 90, 110), .85), 'brick': ((230, 120, 40), .65), 'metal': ((40, 40, 40), .55), 'wood': ((160, 110, 60), .75), 'plaster': ((240, 220, 150), .28)}


def wet(rd, tr):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; r, g, b = (c[..., i] for i in range(3)); lu = c @ L; near, far = (rd(n)[..., 3] / 255. for n in ('terrain_near', 'terrain_far')); om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back'))
    glass = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; M = {'plaster': al.copy()}
    roofs = np.maximum.reduce([poly(p) for p, _, _ in ROOFS.values()]) * (1 - om); M['roof_tile'] = roofs
    slate = poly([(443, 372), (436, 396), (420, 440), (400, 480), (378, 510), (358, 526), (377, 516.5), (475, 514), (519, 527), (497, 503), (476, 462), (460, 420), (449, 392)]); slate = np.maximum.reduce([slate, poly(SPIRES[0]), poly(SPIRES[1])]) * om; M['roof_slate'] = slate
    chim = np.maximum.reduce([(X > x0 - 1) * (X < x1 + 1) * (Y > y) * (Y < y + 28) * 1. for x0, x1, y in CHIMNEYS])
    brick = ndi.grey_closing(ndi.grey_opening(ss(1.45, 1.75, r / np.maximum(b, 1)) * ss(1.30, 1.55, r / np.maximum(g, 1)) * np.maximum((Y > 755) * 1., (ob > .5) * chim), (2, 2)), (3, 5)) * np.maximum(of, ob) * (1 - near) * (1 - roofs) * (1 - om * (1 - of)); M['brick'] = brick
    stone = np.maximum.reduce([poly([(x0, y + 1.5), (ax, ay), (x1, y + 1.5)]) for ax, ay, x0, x1, y in PILLARS] + [poly([(p[0][0], p[0][1] - 1), (p[1][0], p[1][1] - 1), (p[1][0], p[1][1] + 4.5), (p[0][0], p[0][1] + 4.5)]) for p in COPING])
    cross = np.maximum.reduce([(abs(X - x) < 16) * (Y < y) * 1. for x, y in ((919, 73), (1329, 98))] + [(abs(X - x) < 16) * (Y > y0) * (Y < y1) * 1. for x, y0, y1 in ((443, 320, 378), (1120, 288, 334))]); M['metal'] = np.maximum(of * (1 - near) * (1 - brick), cross * om); bw = np.zeros((H, W))
    for q, s2 in BENCHES: bw = np.maximum(bw, poly([(q[0][0], q[0][1]), (q[1][0], q[1][1]), (s2[1][0], s2[1][1] + 3), (s2[0][0], s2[0][1] + 3)]))
    M['wood'] = bw * of * ss(1.05, 1.2, r / np.maximum(b, 1)) * (lu < 130); M['turf'] = np.maximum(lawn(base, 'winter')[..., 3] / 255. * (1 - of * (lu < 60)), ob * (Y > 764) * (Y < 803) * (X > 512) * (X < 776) * (1 - of) * (1 - brick))
    street = far * (Y > 803) * (1 - M['turf']) * (abs(g / np.maximum(r, 1) - 1) < .12); M['paving'] = np.maximum(near, street * (1 - of)); so = soil(base) * 1.; k = ndi.binary_dilation(so > .5, np.ones((5, 9)), 1); face = np.maximum(*(poly(p) for p in KERB_FACES))
    M['stone'] = np.maximum(np.maximum(face, k * (so < .5) * 1.) * near, stone * of); M['soil'] = so
    o = np.zeros((H, W, 3)); a = np.zeros((H, W))
    for t in ('plaster', 'roof_tile', 'roof_slate', 'paving', 'soil', 'turf', 'brick', 'metal', 'wood', 'stone'): m = np.clip(M[t], 0, 1); col, w = TYPES[t]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - glass); o[a <= 0] = 0; return np.dstack([o, a * 255]), {t: int((np.all(o == TYPES[t][0], axis=2) & (a > 0)).sum()) for t in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); tr = {k: rd(f'trunks_{k}') for k in ('back', 'front')}
    save(paint(back(rd, tr)), o / 'snow_cover_back.png'); save(paint(front(rd, tr)), o / 'snow_cover_front.png'); w, n = wet(rd, tr); save(w, o / 'wetness_mask.png'); print(n)
