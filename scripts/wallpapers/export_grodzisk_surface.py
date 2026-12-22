#!/usr/bin/env python3
"""SURFACE of Grodzisk Mazowiecki: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py).

Order: BASE back, trunks_back, crowns_back, BASE main, snow_cover_back, trunks_front, crowns_front, BASE front, ground_<season>, snow_cover_front.
snow_cover_back is cut by BASE front; near trees and the hedge are painted over it. snow_cover_front is cut by the lamp and the hedge.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_grodzisk_depth import LAMP
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, cap, clumps, merge, noise, paint, poly, raise_up, rim

G = Ground(793., 1.9, 1200.)                                                     # the model of lighting.json
HOUSES = [   # visible slope, eave line, tone
    ([(-2, 667), (55, 678), (120, 688), (160, 700), (200, 717.5), (214, 724.5), (200, 723.5), (120, 712.5), (40, 701.5), (-2, 682.5)], [(-2, 683.5), (40, 702.5), (120, 713.5), (214, 725)], .97),
    ([(228, 757.5), (247, 757.5), (276, 759.5), (292, 758), (313, 750), (324, 785.5), (242, 782.5), (242, 768)], [(243, 783.5), (326, 786.5)], .94), ([(247, 750), (275, 750), (275, 758), (247, 757)], [(247, 758), (275, 758.5)], .91),
    ([(383, 774), (394, 771.5), (404, 775), (405, 789), (383, 789)], [(383, 789), (404, 789)], .90),
    ([(1351, 748.5), (1362, 751.5), (1385, 760), (1413, 772.5), (1392, 770), (1372, 767.5)], [(1372, 768), (1392, 770.5), (1413, 773.5)], .95),
    ([(1387, 760), (1404, 759.5), (1441, 762.5), (1466, 767), (1532, 767), (1532, 779), (1434, 780), (1413, 780), (1413, 772.5)], [(1413, 780.5), (1434, 780.5), (1531, 779.5)], .93), ([(1469, 767), (1500, 754.5), (1532, 746.5), (1532, 767)], [(1469, 767), (1531, 767)], .91),
    ([(1521, 728.5), (1560, 709), (1600, 689.5), (1640, 670), (1673, 653), (1673, 720.5), (1600, 726), (1523, 731.5)], [(1519, 732.5), (1600, 727), (1672, 721.5)], .97)]
CHIMNEYS = [[(120, 680.5), (161, 680.5)], [(236.5, 748), (247.5, 748)], [(276, 748), (293, 749.5)], [(299, 749.5), (314.5, 749.5)], [(1354, 742.5), (1367, 742.5)], [(1430, 755.5), (1443, 755.5)], [(1495, 749.5), (1501.5, 749.5)], [(1510, 744.5), (1517, 744.5)], [(1609, 656.5), (1635, 656)], [(945, 417.5), (967.5, 415.5)], [(967, 415.5), (976, 423)]]
CHOIR = [(1011.5, 478), (1060, 474), (1120, 468.5), (1182, 463.5), (1203, 482), (1222, 499), (1260, 536), (1300, 566), (1339, 595.5), (1322, 593), (1290, 587), (1262, 580.5), (1240, 578), (1180, 576.5), (1127, 578), (1080, 543), (1040, 504.5)]
SKIRT = [[(388, 327.5), (398, 324), (422, 314), (448, 301.5), (470, 297.5), (520, 291.5), (578, 283.5), (588, 291), (606, 298.5), (560, 303.5), (500, 311), (440, 319), (400, 325.5)], [(579, 283), (600, 294), (625, 308), (655, 322), (678, 338), (702, 354), (690, 350), (660, 333), (630, 314.5), (607, 299.5), (590, 291)]]
HIP = (1182, 463.5), (1212, 499), (1230, 540), (1246, 578)                        # edge between the lit and the turned slope of the presbytery roof
BULB = [(496, 226), (564, 215), (603, 236), (610, 250), (630, 268), (648, 280), (658, 295), (660, 305), (656, 322), (600, 293), (578, 283), (450, 300), (443, 295), (440, 285), (445, 272), (455, 259), (480, 250), (490, 243)]
SHOULDER = np.array([(440, 277), (447, 267), (455, 259), (470, 253), (485, 249.5), (510, 247), (545, 243), (572, 239), (590, 248), (605, 255), (625, 265), (642, 277), (655, 292), (661, 303)], float)
LANTERN = [(502, 126.5), (520, 120), (526, 113), (539, 107), (551, 103.5), (560, 108), (569, 116), (575, 122.5), (562, 116), (545, 118.5), (520, 123)]
FLATS = [   # sheet-covered ledges seen from slightly below
    [(401, 607), (422, 599.5), (460, 597.5), (540, 593.5), (590, 590.5), (600, 590.5), (626, 601), (600, 596.5), (540, 599.5), (460, 604.5)], [(390, 614.5), (404, 610), (409, 614)], [(981, 545), (992, 537), (1012, 536), (1040, 535), (1049, 538.5), (1065, 541), (1030, 543)],
    [(799, 571.5), (803, 568), (880, 603), (959, 641), (957, 644), (905, 627.5), (850, 602.5)]]
LEDGES = [
    ([(605, 509), (700, 402), (799, 294)], 3.6), ([(799, 294), (900, 385), (1000, 474), (1080, 545)], 3.6), ([(1081, 546), (1125, 580), (1148, 598), (1162, 608)], 2.6), ([(811, 299), (818, 300.5), (838, 320)], 2.0),
    ([(489, 214.5), (566, 202.5)], 2.2), ([(566, 202.5), (610, 228.5)], 2.2), ([(501, 126.5), (561, 115.5)], 1.7), ([(561, 115.5), (595, 137)], 2.0), ([(542.5, 72), (547.5, 69), (552.5, 72)], 1.5),
    ([(622, 640.5), (690, 601), (765, 558.5)], 3.6), ([(765, 558.5), (800, 573.5)], 3.4), ([(644, 645), (700, 641.5), (800, 638.5), (897, 636)], 1.7), ([(645, 674), (692, 673)], 1.8), ([(848, 667.5), (893, 666), (908, 671)], 1.8), ([(710, 725), (734, 725)], 1.3), ([(816, 722.5), (831, 722)], 1.3),
    ([(487, 451.5), (524, 447.5)], 2.2), ([(487, 576.5), (524, 574)], 2.2), ([(487, 733), (523, 731.5)], 2.2), ([(627, 455.5), (646, 463.5)], 2.0), ([(790, 480), (803, 481.5), (815, 480)], 1.4), ([(766, 511), (838, 505.5)], 1.2),
    ([(1095, 746), (1110, 750)], 2.0), ([(1129, 755), (1139, 758)], 1.7), ([(1279, 741), (1307, 743)], 2.2), ([(1067.5, 739), (1073, 739)], 1.3), ([(1323, 657), (1342, 673.5)], 2.4), ([(1339, 737), (1352, 750)], 2.4),
    ([(424, 366), (461, 359)], 1.5), ([(549, 350), (600, 347), (619, 354)], 1.5), ([(420, 640), (461, 638)], 1.5), ([(547, 634), (600, 631.5), (613, 636)], 1.5), ([(421, 811), (461, 811)], 1.3), ([(548, 811), (613, 811)], 1.3), ([(646, 817), (692, 817)], 1.4), ([(849, 817), (907, 817)], 1.4), ([(993, 580), (1050, 578.5)], 1.2),
    ([(1125, 579), (1180, 577.5), (1240, 579), (1290, 588), (1338, 596.5), (1343, 601.5)], 1.7)]
SILLS = [[(69, 770), (86, 770)], [(101, 772), (116, 772)], [(125, 773), (138, 773)], [(151, 774), (163, 774)], [(1588, 785.5), (1620, 785.5)]]
COPING = [[(17, 792), (100, 791), (195, 789.5)], [(384, 789), (424, 788.5)], [(1069, 792), (1127, 792)], [(1160, 791.5), (1335, 791)], [(1370, 791.5), (1544, 791)], [(1579, 791), (1673, 791)]]
CAPS = [   # brick posts: left eave, apex, front corner (None: seen square on), right eave
    ((190, 766), (215, 754), (223, 767), (248, 768)), ((332, 764.5), (357, 752.5), (370, 765.5), (389, 766)), ((1122, 769), (1143, 757), None, (1165, 769.5)), ((1329.5, 768.5), (1350.5, 756.5), None, (1372.4, 768.5)), ((1538.5, 768.5), (1559.5, 756.5), None, (1581.5, 768.5)), ((-22, 772), (-4, 759), (6, 770), (24, 772))]
STEPS = [   # near edge of each granite step with its turned right side; snow depth in px
    ([(621, 846.5), (888, 848)], [(888, 848), (916, 846.8)], 2.2), ([(592, 855.5), (900, 858.5)], [(900, 858.5), (942, 854.8)], 3.6), ([(566, 864.8), (916, 869.3)], [(916, 869.3), (964, 862.6)], 3.8), ([(537, 874.3), (930, 880)], [(930, 880), (985, 870.8)], 4.0)]
STAIR = [(536, 874), (566, 864), (592, 855), (621, 845.5), (916, 845.5), (942, 854), (964, 862), (985, 870), (985, 877.5), (930, 888), (536, 882)]
FOOT = [(0, 874.5), (240, 872.5), (286, 871.5), (334, 873), (420, 872), (536, 875), (985, 875), (1070, 877), (1340, 879.5), (1672, 881.5)]                                # where the square meets the walls
WAYS = [([(776, 889), (766, 915), (742, 965)], .95), ([(304, 872), (330, 892), (420, 912), (560, 965)], .62)]                                              # from the door and from the gate to the viewer
LAMP_FOOT = 56., 888.


def ice(m, tone, seed, lu):
    """Snow on a roof slope: faint seams of the sheet or tile below."""
    hp = lu - ndi.gaussian_filter(lu, (4, 5)); return m * .965, tone + .0042 * np.clip(hp, -20, 9) + .022 * noise((H, W), (6, 9), seed + 1)


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back')); tb = rd('trunks_back')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W))
    # houses, then the bare trees before them, then the church
    B = np.zeros((H, W)), np.ones((H, W))
    for i, (p, e, tone) in enumerate(HOUSES):
        m = poly(p); low = np.interp(X[0], [q[0] for q in e], [q[1] for q in e]); B = merge(B, *ice(raise_up(m, np.full((H, W), 1.4)), tone - .12 * m * ss(low - 4, low - .5, Y), 300 + 2 * i, lu)); B = merge(B, *cap(e, 1.8, 330 + i, under=1.0))
    for i, p in enumerate(CHIMNEYS[:9]): B = merge(B, *cap(p, 2.6, 340 + i))
    for i, p in enumerate(SILLS): B = merge(B, *cap(p, 1.6, 350 + i))
    # yard behind the gate; the bars are painted over it later
    yd = poly([(236, 846), (334, 845.5), (334, 873), (236, 873)]) * ob; rel = G.relief(360); B = merge(B, yd * .97, .90 + .08 * rel - .08 * ss(852, 846, Y) - .10 * ss(18, 0, np.abs(X - 304)) * (Y > 853))
    A = merge(A, B[0], B[1]); A = A[0] * (1 - tb), A[1]
    stem = ndi.grey_dilation(ndi.grey_opening(tb, (1, 9)), (1, 5))
    for solid, t, k in ((3, 2, .85), (1, 1, .34)): r = ndi.gaussian_filter(rim(tb, t, solid) * (1 - stem * (Y > 640)), .45); A = merge(A, np.clip(r * 1.25, 0, 1) * k, np.full((H, W), .84))
    A = A[0] * (1 - om), A[1]
    C = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, 4)
    # presbytery: covered copper with its seams just readable
    ch = poly(CHOIR); hip = np.interp(Y[:, 0], [p[1] for p in HIP], [p[0] for p in HIP])[:, None]; turned = ss(-3, 3, X - hip); seams = ndi.gaussian_filter(np.clip(-hp - 4, 0, 26), .5)
    a, s = ice(ch, .975 - .13 * turned, 401, lu); C = merge(C, a * (1 - .013 * seams) * (1 - .10 * ss(.6, 1.6, noise((H, W), (12, 4), 405))), s - .004 * seams)
    C = merge(C, raise_up(ch, np.full((H, W), 2.)) * (1 - ch) * (Y < 480) * (X < 1186) * .95, np.full((H, W), .99))
    # helm: lies on the shoulder of the onion and on the flared skirt, slides off everything steeper
    sh = np.interp(X[0], SHOULDER[:, 0], SHOULDER[:, 1])[None, :]; d = Y - sh; right = ss(570, 580, X); wob = 2.6 * noise((H, W), (2.5, 6), 411) - .10 * seams
    k = ss(-11, -6.5, d + .5 * wob) * ss(13.5, 9.5, d + wob + .9 * noise((H, W), 1.1, 412)); C = merge(C, poly(BULB) * k * .94, .96 - .16 * right - .10 * ss(4, 15, d) + .03 * ss(-8, 0, d))
    for i, p in enumerate(SKIRT): a, s = ice(raise_up(poly(p), np.full((H, W), 1.5)), (.96, .84)[i], 420 + i, lu); C = merge(C, a * (1 - .010 * seams), s)
    C = merge(C, poly(LANTERN) * .9 * ss(101, 110, Y), .95 - .12 * ss(550, 560, X))
    for i, p in enumerate(FLATS): m = raise_up(poly(p), np.full((H, W), 2.0)); C = merge(C, m * .97, .97 - .10 * ss(0, 1.5, Y - ndi.gaussian_filter1d(np.where(m.max(0) > .5, H - 1 - np.argmax(m[::-1] > .5, 0), 0).astype(float), 2)[None, :] + 1.5))
    for i, (p, t) in enumerate(LEDGES): C = merge(C, *cap(p, t, 440 + i))
    for i, p in enumerate(CHIMNEYS[9:]): C = merge(C, *cap(p, (2.8, 2.0)[i], 490 + i))
    cross = (abs(X - 799.5) < 14) * (Y < 291) + (abs(X - 765) < 2) * (Y > 505) * (Y < 556); C = C[0] * ndi.grey_dilation(om, (11, 7)) * (1 - np.clip(cross, 0, 1)), C[1]
    n = merge(A, *C); return n[0] * (1 - of), n[1]


def post(q):
    """Snow pyramid on a brick post: lit left face, shaded right one, a soft overhang on the eaves."""
    (x0, y0), (ax, ay), mid, (x1, y1) = q; d = 3.2; edge = [(x0 - .5, y0 + 1), (x0 + 1, y0 - 2.6), (ax - 5, ay + .8 - d), (ax, ay - .4 - d), (ax + 5, ay + .8 - d), (x1 - 1, y1 - 2.6), (x1 + .5, y1 + 1)]
    ex = ax if mid is None else np.interp(Y, [ay - d, mid[1]], [ax, mid[0]]); lo = np.interp(X, [x0, x1] if mid is None else [x0, mid[0], x1], [y0, y1] if mid is None else [y0, mid[1], y1]); return poly(edge + ([] if mid is None else [(mid[0], mid[1] + 1.3)])[::-1]) if mid is None else np.maximum(poly(edge), poly([(x0, y0), (ax, ay), (x1, y1), (mid[0], mid[1] + 1)])), .985 - .15 * ss(-2, 4, X - ex) - .10 * ss(-3, 1, Y - lo)


def front(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front')); near = rd('terrain_near')[..., 3] / 255.; tf = rd('trunks_front')[..., 3] / 255.; gw = rd('ground_winter'); hg = gw[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W))
    stem = ndi.grey_dilation(ndi.grey_opening(tf, (1, 13)), (1, 7))
    for solid, t, k in ((5, 3, .95), (3, 2, .75), (1, 1, .30)): r = ndi.gaussian_filter(rim(tf, t, solid) * (1 - .8 * stem * (Y > 640)), .5); A = merge(A, np.clip(r * 1.3, 0, 1) * k, np.full((H, W), .90))
    A = A[0] * (1 - of) * (1 - hg) * (Y < 792), A[1]
    # square
    ways = np.zeros((H, W)); prints = ss(-.2, 1.0, G.field(.55, 603) + .5 * G.field(1.2, 604))
    for p, half in WAYS: ways = np.maximum(ways, G.track(p, half))
    foot = np.interp(X[0], [q[0] for q in FOOT], [q[1] for q in FOOT])[None, :]; drift = ss(-1, 1.3, noise((H, W), (1, 22), 520)); rel = G.relief(605); stair = poly(STAIR); lamp = poly(LAMP); q = np.maximum(near, (Y > foot + 1) * of * (1 - lamp)) * (1 - stair)
    beside = np.clip(np.maximum(530 - X, X - 992) / 26, 0, 1); A = merge(A, raise_up(q, (2.6 + 2.2 * drift) * beside) * (1 - lamp) * (1 - ways * (.30 + .34 * prints)) * .985, .895 + .13 * rel - .12 * ss(10, 0, Y - foot) * (Y > foot) + .03 * (Y <= foot) - ways * (.09 + .10 * prints) - .12 * stair.max() * ss(9, 0, Y - np.interp(X, [536, 930, 985], [882, 888, 878])) * (X > 534) * (X < 988) * (Y > 876))
    mound = ss(1.0, .45, np.hypot((X - LAMP_FOOT[0]) / 19, (Y - LAMP_FOOT[1] - 2) / 5.5)) * (Y > LAMP_FOOT[1] - 2.5); A = merge(A, mound * .97, .96 - .12 * ss(-6, 16, X - LAMP_FOOT[0]))
    # steps: treads only, the granite risers stay visible; the middle is trodden
    F = np.zeros((H, W)), np.ones((H, W)); mid = ss(1.15, .55, np.abs(X - 776) / 52 + .16 * noise((H, W), (2.5, 9), 522)); sp = ss(-.4, 1.0, noise((H, W), (1.1, 3.2), 511))
    for i, (p, r, t) in enumerate(STEPS):
        a, s = tread(p, t, 530 + i, 1); F = merge(F, a * (1 - mid * (.40 + .32 * sp)) * .97, s - .14 * mid * sp); a, s = tread(r, t, 536 + i, -1); F = merge(F, a * .97, s - .07)
    door = (X > 734) * (X < 818) * (Y < 844.3); F = F[0] * (1 - door), F[1]
    # masonry and lamp
    for i, p in enumerate(COPING): F = merge(F, *cap(p, 3.2, 550 + i, under=3.0))
    for q in CAPS: F = merge(F, *post(q))
    F = F[0] * (1 - hg) * (1 - np.maximum(lamp, (abs(X - 57.3) < 3.4) * (Y > 690) * (Y < 820))), F[1]                    # hedge and lamp stand before the wall
    m = poly(HOUSES[0][0]) * of * ss(3.0, 3.8, np.abs(X - 57.3)) * (Y < 692); F = merge(F, m * .965, np.full((H, W), .97))      # DEPTH V1 keeps slivers of the roof beside the lamp in the front plane
    for i, (p, t, u) in enumerate([([(63, 538), (67, 533.5), (74, 531), (80, 533), (83.5, 538)], 1.5, .7), ([(79.5, 551), (89.5, 551)], 1.6, .8), ([(70, 566.3), (75, 562), (80, 559.5), (89, 559.5), (94, 563), (99, 567.6)], 2.2, 1.0), ([(57.5, 576), (61.5, 576)], .9, .6)]): F = merge(F, *cap(p, t, 560 + i, under=u))
    F = F[0] * (1 - (abs(X - 84) < 4.2) * (Y < 550.5) * (Y > 545)), F[1]
    # clipped hedge: white pillow on its flat top, tufts through the lower rim, a little caught on the face
    top = np.where(hg.max(0) > .5, np.argmax(hg > .5, 0), 0); top = ndi.median_filter(top, 31).astype(float); on = ss(1434, 1441, X); n1, n2 = (lambda v: v / v.std())(ndi.gaussian_filter1d(np.random.default_rng(501).standard_normal(W), 9)), (lambda v: v / v.std())(ndi.gaussian_filter1d(np.random.default_rng(502).standard_normal(W), 1.7))
    end = np.clip((X[0] - 1435) / 9, 0, 1) ** .5; hi, lo = top - 5.2 * end - .7 * n1 + 2.6, top + 6.5 + 1.0 * n1 + 1.8 * n2; h = np.clip(Y - hi + 1, 0, 1) * np.clip(lo - Y, 0, 1) * (X > 1435); F = merge(F, h * .98, .99 - .20 * ss(lo - 6, lo + 1, Y))
    a, s = clumps(gw, .35, 1.5, 2.6); F = merge(F, a * hg * (Y > lo - 1) * (Y < 878) * (.14 + .50 * ss(812, 782, Y)) * on, s - .06)
    fh = ss(4, 0, Y - 881) * (Y > 875) * on * (X > 1438); F = merge(F, fh * ss(873.5 + 2.0 * drift, 877.5 + 2.0 * drift, Y) * .96, np.full((H, W), .90))
    A = A[0] * (1 - hg * (Y < 876)), A[1]; return merge(A, *F)


def tread(p, t, seed, side):
    """Even layer on one step along its near edge: straight, with only a slight wave; the far edge climbs the riser."""
    rng = np.random.default_rng(seed); w = lambda sg: (lambda v: v / v.std())(ndi.gaussian_filter1d(rng.standard_normal(W), sg)); (x0, y0), (x1, y1) = p; e = np.clip((X[0] - x0 if side > 0 else x1 - X[0]) / 5, 0, 1) ** .5 * ((X[0] >= x0) & (X[0] <= x1)); y = np.interp(X[0], [x0, x1], [y0, y1])
    top, low = y - t * e * (1 + .05 * w(28) + .04 * w(5)), y + .7 + .22 * w(4); return np.clip(Y + 1 - top, 0, 1) * np.clip(low - Y, 0, 1) * (e > 0), .98 - .26 * np.clip((Y - low + 2.2) / 2.2, 0, 1)


TYPES = {   # code colour, wettability (alpha)
    'paving': ((0, 120, 255), 1.0), 'stone': ((90, 160, 220), .85), 'turf': ((60, 170, 60), .55), 'roof_tile': ((200, 60, 60), .80), 'roof_sheet': ((90, 90, 110), .85), 'brick': ((230, 120, 40), .75), 'metal': ((40, 40, 40), .55), 'wood': ((160, 110, 60), .45), 'plaster': ((240, 220, 150), .28)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; r, g, b = (c[..., i] for i in range(3)); lu = c @ L; om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back')); near = rd('terrain_near')[..., 3] / 255.; glass = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; M = {'plaster': al.copy()}
    copes = [poly([(x, y - 1) for x, y in p] + [(x, y + 6.5) for x, y in p[::-1]]) for p in COPING]; hats = [poly([(x0, y0 + 1.5), (ax, ay - 1), (x1, y1 + 1.5)] + ([] if m is None else [(m[0], m[1] + 2)])) for (x0, y0), (ax, ay), m, (x1, y1) in CAPS]
    M['roof_tile'] = np.maximum(np.maximum.reduce([poly(p) for p, _, _ in HOUSES[1:2] + HOUSES[4:]]) * ob, np.maximum.reduce(copes + hats) * of)
    helm = np.maximum.reduce([poly(BULB), poly(LANTERN), poly([(489, 213), (566, 200), (611, 228), (603, 238), (564, 217), (496, 228)]), poly([(511, 134), (560, 125), (587, 146), (587, 214), (566, 203), (511, 212)]), poly([(502, 125), (561, 114), (595, 137), (588, 144), (560, 131), (511, 139)]), poly([(545, 88), (550, 88), (553, 104), (542, 105)])] + [raise_up(poly(p), np.full((H, W), 1.)) for p in SKIRT])
    M['roof_sheet'] = np.maximum(np.maximum.reduce([helm, poly(CHOIR)] + [poly(p) for p in FLATS] + [poly([(604, 508), (799, 292), (1082, 545), (1066, 541), (799, 298), (608, 511)]), poly([(622, 639), (765, 557), (905, 626), (959, 641), (959, 652), (900, 635), (765, 570), (625, 647)])]) * om, np.maximum.reduce([poly(HOUSES[i][0]) for i in (0, 2, 3)]) * ob)
    red = ndi.grey_closing(ss(1.38, 1.62, r / np.maximum(b, 1)) * ss(1.25, 1.45, r / np.maximum(g, 1)) * (lu > 34), (5, 9)); M['brick'] = np.maximum(red * of * (Y > 772) * (1 - near) * (1 - M['roof_tile']), np.maximum(((Y > 828) * (Y < 880) * np.where((X > 419) & (X < 648) | (X > 895) & (X < 1066), 1, 0)) * om * (1 - poly(STAIR)), ((Y > 836) * (Y < 846) * (X > 240) * (X < 333)) * ob))
    M['brick'] = np.maximum(M['brick'], np.maximum.reduce([(X >= p[0][0]) * (X <= p[1][0]) * (Y > min(p[0][1], p[1][1]) - 1) * (Y < p[0][1] + 28) * 1. for p in CHIMNEYS[:9]]) * ob * (1 - M['roof_tile']) * (1 - M['roof_sheet']))
    rail = (Y > 176) * (Y < 226) * ((X > 489) & (X < 511) | (X > 587) & (X < 609)) * (1 - helm) * om
    pipes = [[(1059, 575), (1078, 548), (1083, 560), (1068, 585), (1069, 830), (1077, 873), (1066, 876), (1062, 830)], [(1147, 640), (1160, 608), (1166, 615), (1155, 640), (1155, 760), (1150, 760)], [(1240, 581), (1248, 581), (1248, 791), (1243, 791)], [(945, 668), (957, 645), (963, 655), (951, 672), (952, 820), (958, 860), (948, 860), (945, 820)]]
    M['metal'] = np.maximum(np.maximum.reduce([poly(p) for p in pipes]) * om * ss(105, 85, lu), np.maximum(of * (1 - near) * ss(84, 64, lu) * ((X > 236) & (X < 337) | (X < 102)) * (1 - red), np.maximum(rail + (abs(X - 547) < 21) * (Y < 88), (abs(X - 799) < 14) * (Y < 292) + (abs(X - 765) < 17) * (Y > 508) * (Y < 558) * ss(100, 80, lu)) * om))
    boxes = [(493, 367, 524, 450), (493, 490, 524, 576), (627, 380, 641, 460), (734, 722, 818, 844.5)]; M['wood'] = np.maximum(np.maximum.reduce([(X >= x0) * (X <= x1) * (Y >= y0) * (Y <= y1) * 1. for x0, y0, x1, y1 in boxes]), (X > 493) * (X < 524) * (Y > 648) * (Y < 731) * 1.) * om * ss(120, 95, lu)
    M['stone'] = poly(STAIR) * om; M['turf'] = ob * (Y > 843) * (Y < 855) * (X > 238) * (X < 337) * ss(1.02, 1.10, g / np.maximum(r, 1)); M['paving'] = np.maximum(near, ob * (Y > 851) * (Y < 876) * (X > 238) * (X < 337) * (1 - M['turf']))
    o = np.zeros((H, W, 3)); a = np.zeros((H, W))
    for t in ('plaster', 'roof_tile', 'roof_sheet', 'turf', 'paving', 'wood', 'stone', 'brick', 'metal'): m = np.clip(M[t], 0, 1); col, w = TYPES[t]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - glass); o[a <= 0] = 0; return np.dstack([o, a * 255]), {t: int((np.all(o == TYPES[t][0], axis=2) & (a > 0)).sum()) for t in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    save(paint(back(rd)), o / 'snow_cover_back.png'); save(paint(front(rd)), o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); print(n)
