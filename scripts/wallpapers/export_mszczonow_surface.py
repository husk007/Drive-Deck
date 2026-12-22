#!/usr/bin/env python3
"""SURFACE of Mszczonow: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py).

Order: trunks_back, crowns_back, BASE, snow_cover_back, trunks_front, crowns_front, ground_<season>, snow_cover_front.
The limes stand behind all of BASE. Both snow layers are already cut by everything that stands before them.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, cap, clumps, merge, noise, paint, poly, raise_up, rim

YARD, STREET = Ground(790., 1.42, 1400.), Ground(790., 2.1, 1400.)     # the street lies one flight of steps lower
FIN = [([(514.5, 406.5), (518.5, 403), (522.5, 406.5)], 1.2), ([(512, 416.5), (526, 416.5)], 1.1), ([(510.5, 425.5), (527, 425.5)], 1.1), ([(508, 438), (529, 438)], 1.4), ([(507.5, 471.5), (529.5, 471.5)], .9)]
LEDGES = [   # top edge of copings, cornices and sills of the church, depth in px
    ([(832, 40), (839, 40)], 1.0), ([(826, 131), (846, 131)], 1.2), ([(806, 159), (824, 149.5), (849, 149.5), (865.5, 159)], 1.8), ([(809, 200), (825, 192), (848, 192), (864, 200)], 2.2),
    ([(759.5, 246.5), (789, 246.5)], 2.4), ([(885, 246.5), (914, 246.5)], 2.4), ([(749, 262.5), (836.5, 226)], 2.6), ([(836.5, 226), (925, 262.5)], 2.6), ([(772, 264.5), (902, 264.5)], 1.6), ([(760, 286), (914, 286)], 1.3),
    ([(819, 307), (832, 304)], 1.0), ([(841, 304), (854, 307)], 1.0), ([(802, 411.5), (872, 411.5)], 2.0), ([(756, 421), (777, 421)], 1.1), ([(897, 421), (919, 421)], 1.1),
    ([(523, 521), (600, 494), (700, 461), (800, 428), (837.5, 417)], 3.0), ([(837.5, 417), (920, 444), (1000, 471), (1100, 503.5), (1151, 521)], 3.0), ([(534, 502.5), (573, 502.5)], 2.4), ([(1101, 502.5), (1140, 502.5)], 2.4),
    ([(466.5, 526.5), (493, 523.5), (526, 523.5)], 3.0), ([(1149, 523.5), (1181, 523.5), (1207.5, 526.5)], 3.0), ([(554, 527), (1121, 527)], 2.6), ([(487, 563), (543, 563)], 1.4), ([(545, 563), (1129, 563)], 1.4), ([(1131, 563), (1187.5, 563)], 1.4),
    ([(571, 612.5), (1103, 612.5)], 2.5), ([(754.5, 656), (837.5, 624)], 2.7), ([(837.5, 624), (920.5, 656)], 2.7), ([(786, 657.5), (893, 657.5)], 1.6), ([(767, 675), (908, 675)], 1.3),
    ([(473, 813), (483, 813)], 1.7), ([(511, 813), (535, 813)], 1.7), ([(659, 813), (698, 813)], 1.7), ([(733, 813), (763, 813)], 1.7), ([(910, 813), (945, 813)], 1.7), ([(977, 813), (1019, 813)], 1.7), ([(1138, 813), (1158, 813)], 1.7), ([(1195, 813), (1203, 813)], 1.7),
    ([(491, 488), (534, 488)], 1.7), ([(533, 488), (541, 500)], 1.0), ([(1139, 488), (1182, 488)], 1.7), ([(1133, 500), (1140, 488)], 1.0)] + FIN + [([(x + 637, y) for x, y in p], t) for p, t in FIN]
DOME = [(773.5, 246.5), (776, 238), (780, 229), (787, 220), (795, 213.5), (804, 209.5), (812, 207), (816, 203), (836, 201), (858, 203), (862, 207), (871, 210), (882, 216), (890, 225), (896, 237), (899, 246.5)]
FLARE = [(828, 140), (846, 140), (851, 147), (865, 159), (849, 150), (824, 150), (806, 159), (820, 148)]
ROOFS = [([(0, 760.5), (22, 765.5), (60, 774), (89.5, 780.5), (89.5, 784), (60, 779.5), (22, 773), (0, 769.5)], .97), ([(1590, 794), (1620, 787.5), (1650, 781), (1672, 775), (1672, 781.5), (1650, 786.5), (1620, 793), (1590, 798.5)], .94)]
EAVES = [[(0, 770), (22, 773.5), (60, 780), (89.5, 784.5)], [(1590, 799), (1620, 793.5), (1650, 787), (1672, 782)], [(180, 801.5), (207, 807)]]
PILLARS = [   # (top edge, depth): cap plate, stone steps, slopes, urn rim, urn knob, plinth
    ([(79, 739), (98, 738.5)], 2.0), ([(98, 738.8), (150, 738.8), (173, 741.5)], 1.6), ([(172, 742), (189, 745)], 2.0), ([(97, 731.5), (108, 731)], 2.0), ([(107, 724.5), (119, 722.5), (128, 718)], 1.9), ([(140, 718), (150, 724.5), (161, 727)], 1.9), ([(161, 733.5), (173, 735.5)], 1.9), ([(115, 684), (121, 681.5), (148, 681.5), (155, 684)], 2.4), ([(129, 671.5), (140, 671.5)], 2.4), ([(86, 865.5), (152, 865.5), (180, 861.5)], 1.8),
    ([(566, 740), (583, 738.5)], 2.0), ([(583, 738.8), (646, 738.8)], 1.6), ([(645, 739), (660, 746.5)], 2.0), ([(582, 731.5), (591, 731.5)], 2.0), ([(590, 724.5), (600, 723), (609, 717)], 1.9), ([(619, 717), (629, 723), (637, 727.5), (640, 732), (646, 736.5)], 1.8), ([(595, 684.5), (601, 681.5), (627, 681.5), (633.5, 684.5)], 2.4), ([(609.5, 671.5), (620.5, 671.5)], 2.4), ([(572, 865.8), (645, 865.8), (651, 862.5)], 1.8),
    ([(1015.5, 746.5), (1030, 739.5)], 2.0), ([(1030, 738.8), (1094, 738.8)], 1.6), ([(1093, 738.5), (1110, 740)], 2.0), ([(1030, 736.5), (1038, 729), (1046, 723.5), (1055, 717)], 1.8), ([(1067, 717), (1075, 722.5), (1086, 724.5)], 1.9), ([(1085, 731), (1094.5, 731.5)], 2.0), ([(1042, 684.5), (1048, 681.5), (1074, 681.5), (1080.5, 684.5)], 2.4), ([(1055.5, 671.5), (1066.5, 671.5)], 2.4), ([(1024, 862.5), (1032, 865.8), (1101, 865.8)], 1.8),
    ([(1490, 745.5), (1508, 742.5)], 2.0), ([(1507, 742), (1526, 739.2), (1581, 739.2)], 1.6), ([(1580, 739.5), (1600, 741)], 2.0), ([(1507, 735.5), (1518, 733.5)], 1.9), ([(1517, 728), (1528, 725.5), (1539, 718.5)], 1.9), ([(1551, 718.5), (1560, 724.5), (1571, 725.5)], 1.9), ([(1571, 732), (1582, 732)], 2.0), ([(1525, 685.5), (1531, 682.5), (1558, 682.5), (1565, 685.5)], 2.4), ([(1539, 673), (1550.5, 673)], 2.4), ([(1500, 862), (1527, 865.5), (1590, 865.5)], 1.8)]
COPING = [[(0, 864.5), (84, 865.5)], [(156, 866), (571, 865.8)], [(1106, 865.8), (1520, 866)], [(1591, 867), (1672, 868)]]
CHEEKS = [[(570, 872), (602, 872), (575, 913), (570, 918.5), (535.5, 918.5), (541, 911)], [(1074, 872), (1106, 872), (1136, 911), (1140.5, 918.5), (1106, 918.5), (1101, 912)]]
LANDING = [(602, 884), (640, 883.5), (652, 878), (1024, 878), (1035, 883.5), (1075, 884), (1074, 885), (602, 885)]
STEPS = [(896.5, 588, 1087, 5.6), (909.5, 580, 1095, 6.0), (925.5, 572, 1105, 7.6)]           # tread front edge, x range, tread and snow depth in px
STREET_AREA = [(0, 923), (535.5, 923), (535.5, 937), (1140.5, 937), (1140.5, 923), (1672, 923), (1672, 942), (0, 942)]


def worn(seed):
    """Trodden way from the door through the gate down the steps: 1 in its middle."""
    half = np.interp(Y[:, 0], [849, 884, 941], [40, 58, 78])[:, None]; d = np.abs(X - 838) / half + .16 * noise((H, W), (2.5, 9), seed); return ss(1.15, .55, d)


def tread(y, x0, x1, t, seed):
    """Even layer on one step: the far edge climbs the riser a little unevenly, the near edge is soft."""
    rng = np.random.default_rng(seed); w = lambda sg: (lambda v: v / v.std())(ndi.gaussian_filter1d(rng.standard_normal(W), sg)); e = np.clip(np.minimum(X[0] - x0, x1 - X[0]) / 5, 0, 1) ** .5
    top, low = y - t * e * (1 + .05 * w(28) + .04 * w(5)), y + .8 + .25 * w(4); a = np.clip(Y + 1 - top, 0, 1) * np.clip(low - Y, 0, 1) * (e > 0); return a, .98 - .30 * np.clip((Y - low + 2.6) / 2.6, 0, 1)


def back(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; lu = base[..., :3] @ L; om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back')); tb = rd('trunks_back')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W))
    stem = ndi.grey_dilation(ndi.grey_opening(tb, (1, 9)), (1, 5))                                   # upright trunk sides hold no snow
    for solid, t, k, y0 in ((3, 2, .85, 700), (1, 1, .34, 0)): r = ndi.gaussian_filter(rim(tb, t, solid) * (1 - stem * (Y > y0)), .45); A = merge(A, np.clip(r * 1.25, 0, 1) * k * (1 - al), np.full((H, W), .84))
    B = np.zeros((H, W)), np.ones((H, W))
    for i, (p, tone) in enumerate(ROOFS): B = merge(B, raise_up(poly(p), np.full((H, W), 1.8)) * .97, tone + .025 * noise((H, W), (3, 14), 300 + i))
    for i, p in enumerate(EAVES): B = merge(B, *cap(p, 2.0, 310 + i, under=1.0))
    A = merge(A, B[0] * (1 - of), B[1])
    C = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, 4)
    # dome: snow stays where the shell is flat, lower down it only keeps along the seams
    dome = poly(DOME) * (1 - poly([(749, 262), (836.5, 225.5), (925, 262), (925, 300), (749, 300)])); v = (246.5 - Y) / 43.; u = (X - 836.5) / 62.
    k = ss(.42, .80, v + .10 * noise((H, W), (3.5, 5), 401) - .012 * np.clip(hp, -8, 8)); C = merge(C, dome * om * k * .95, .93 - .16 * ss(-.1, 1.0, u) + .05 * ss(.5, 0, np.abs(u + .25)) - .10 * ss(.8, .45, v))
    C = merge(C, poly(FLARE) * om * .86, .92 - .10 * ss(830, 860, X))
    for i, (p, t) in enumerate(LEDGES): C = merge(C, *cap(p, t, 420 + i))
    near = ndi.grey_dilation(om, (9, 5)); return merge(A, C[0] * near * (1 - of), C[1])


def front(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; lu = base[..., :3] @ L; om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front')); see = 1 - of; tf = rd('trunks_front')[..., 3] / 255.; con = rd('crowns_winter_front'); ca = con[..., 3] / 255.; gw = rd('ground_winter')
    A = np.zeros((H, W)), np.ones((H, W)); foot = np.maximum(tf, ca) * ss(859, 857, Y)
    # hedge: a white pillow on the clipped top, broken at its lower rim
    side = ss(206, 209, X) * ss(484, 476, X) + ss(1191, 1199, X) * (X < 1500); c = base; green = ndi.binary_dilation((c[..., 1] > c[..., 0] * .99) & (c[..., 1] > c[..., 2] * 1.12) & (c[..., 3] > 0), np.ones((3, 3))); n1 = ndi.gaussian_filter1d(np.random.default_rng(501).standard_normal(W), 7); n1 = n1 / n1.std(); n2 = ndi.gaussian_filter1d(np.random.default_rng(502).standard_normal(W), 1.6); n2 = n2 / n2.std()
    ends = 3.5 * (1 - side.max(0)); top, low = 802.6 - .7 * n1 + ends, 809.8 + .7 * n1 + 1.1 * n2; h = np.clip(Y - top + .5, 0, 1) * np.clip(low - Y + .5, 0, 1) * ss(0, .5, side) * np.where((om > .02) & ~green, 0, 1); h = np.maximum(h, green * (om > .02) * (Y > 800) * (Y < 814) * (side > 0)); A = merge(A, h * see * (1 - foot) * .97, .99 - .17 * ss(804, 811, Y))
    tuft = (gw[..., 3] / 255.) * (side > .5) * (Y > 808) * (Y < 846) * ss(.9, 1.9, noise((H, W), (.8, 1.6), 503) + .5 * ss(822, 808, Y)); A = merge(A, tuft * .62 * see * (1 - foot), np.full((H, W), .84))
    for solid, t, k in ((5, 3, .95), (3, 2, .75), (1, 1, .30)): r = ndi.gaussian_filter(rim(tf, t, solid), .5); A = merge(A, np.clip(r * 1.3, 0, 1) * k * see * (1 - ca) * ss(852, 836, Y), np.full((H, W), .90))
    a, s = clumps(con, .05, .85); A = merge(A, np.maximum(a * .96, ndi.gaussian_filter(rim(ca, 2), .5) * .9) * see, s)
    # churchyard: lawn and paving behind the fence and the gate
    way = worn(510); prints = ss(-.4, 1.0, noise((H, W), (1.1, 3.2), 511)); gate = (X > 645) & (X < 1030)
    yd = np.where(gate, (Y > 849.5) & (Y < 879), (Y > 850.5) & (Y < 867) & (X > 179) & (X < 1501)) * 1.; yd = np.maximum(yd, ((X > 1590) & (Y > 862.5) & (Y < 869)) * 1.); yd = raise_up(yd, np.full((H, W), 2.2 )); rel = YARD.relief(512)
    A = merge(A, yd * (1 - foot) * see * (1 - way * (.30 + .30 * prints)) * .98, .89 + .10 * rel - .08 * ss(857, 849, Y) - .13 * way * (.5 + .5 * prints) - .10 * ss(26, 0, np.hypot(X - 990, (Y - 859) * 3)))
    # street
    F = np.zeros((H, W)), np.ones((H, W)); st = poly(STREET_AREA); drift = ss(-1, 1.3, noise((H, W), (1, 22), 520)); st = raise_up(st, 2.2 + 2.0 * drift); rel = STREET.relief(521); wall = np.where((X > 535.5) & (X < 1140.5), 937, 923)
    way = worn(522); F = merge(F, st * (1 - way * (.35 + .35 * prints) * (Y > 934)) * .985, .90 + .10 * rel - .13 * ss(7, 0, Y - wall + 2) * (Y > wall - 1) + .04 * (Y <= wall - 1) - .10 * way * (Y > 934))
    # steps: snow on the treads only, the risers stay brick; the middle is trodden
    lan = raise_up(poly(LANDING), np.full((H, W), 1.0)); S = lan * (1 - way * (.42 + .33 * prints)) * .97, .95 - .18 * way * prints - .10 * ss(883, 886, Y) + .03 * noise((H, W), (1, 9), 523)
    for i, (y, x0, x1, t) in enumerate(STEPS): a, s = tread(y, x0, x1, t, 530 + i); S = merge(S, a * (1 - way * (.42 + .33 * prints)) * .97, s - .14 * way * prints)
    F = merge(F, *S)
    for i, p in enumerate(CHEEKS):
        m = poly(p); sl = .93 + .035 * noise((H, W), (4, 6), 540 + i); F = merge(F, m * .97, sl - .17 * ss(914.5, 919, Y)); outer = m * (1 - np.roll(m, 1, 0)); F = merge(F, outer * .8, np.full((H, W), .99))
    for i, p in enumerate(COPING): F = merge(F, *cap(p, 3.2, 550 + i, under=3.0))
    for i, (p, t) in enumerate(PILLARS): F = merge(F, *cap(p, t, 560 + i, under=1.0))
    return merge(A, *F)


TYPES = {   # code colour, wettability (alpha)
    'paving': ((0, 120, 255), 1.0), 'stone': ((90, 160, 220), .85), 'turf': ((60, 170, 60), .55), 'roof_tile': ((200, 60, 60), .80), 'roof_sheet': ((90, 90, 110), .85), 'brick': ((230, 120, 40), .75), 'metal': ((40, 40, 40), .55), 'wood': ((160, 110, 60), .45), 'plaster': ((240, 220, 150), .28)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; r, g, b = (c[..., i] for i in range(3)); lu = c @ L; om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back')); glass = rd('windows_mask')[..., 3] / 255.; M = {'plaster': al.copy()}
    grey = ss(34, 22, r - b)                                                                       # white stone against the yellow wall
    M['roof_tile'] = np.maximum.reduce([poly(p) for p, _ in ROOFS]) * (1 - of); M['roof_sheet'] = np.maximum.reduce([poly(DOME) * (1 - poly([(749, 262), (836.5, 225.5), (925, 262), (925, 300), (749, 300)])), poly([(836, 46), (847, 131), (847, 140), (866, 160), (862, 172), (862, 200), (865, 208), (808, 208), (810, 172), (806, 160), (826, 140), (825, 131)])]) * om
    socle = ndi.grey_closing((Y > 813) * (Y < 851) * om * ss(186, 172, ndi.gaussian_filter(lu, .8)) * ss(70, 58, r - b), (11, 23)) * (Y > 813) * (Y < 851) * np.where((X > 764) & (X < 912), 0, 1); urn = np.maximum.reduce([(abs(X - x) < 41) * (Y > 668) * (Y < y) * 1. for x, y in ((134, 748), (614, 748), (1061, 748), (1545, 748))]) * of * np.maximum(grey, ss(1.25, 1.1, r / np.maximum(b, 1)))
    cop = np.maximum.reduce([poly([(p[0][0], p[0][1] - 3), (p[1][0], p[1][1] - 3), (p[1][0], p[1][1] + 7.5), (p[0][0], p[0][1] + 7.5)]) for p in COPING] + [poly(p) for p in CHEEKS] + [poly([(535.5, 917), (574, 917), (572, 922), (535.5, 922)]), poly([(1102, 917), (1140.5, 917), (1140.5, 922), (1106, 922)])]); fin = np.maximum(abs(X - 518.5) < 17, abs(X - 1155.5) < 17) * (Y < 488) * om
    M['stone'] = np.maximum.reduce([socle, urn, cop, fin]); green = ndi.grey_closing(ss(.98, 1.05, g / np.maximum(r, 1)) * ss(1.1, 1.22, g / np.maximum(b, 1)), (5, 5)); M['turf'] = green * (Y > 803) * (Y < 868) * np.where((X > 645) & (X < 1030), 0, 1) * (1 - om) * (1 - of)
    pave = (((Y > 850) & (Y < 866) & (((X > 455) & (X < 577)) | ((X > 1100) & (X < 1222)))) | ((X > 645) & (X < 1030) & (Y > 849) & (Y < 879))) * (1 - of) * (1 - om) * (1 - M['turf'])
    M['paving'] = np.maximum(pave, poly(STREET_AREA)); M['brick'] = np.maximum(poly([(652, 878), (1024, 878), (1035, 883.5), (1081, 884), (1081, 895), (1089, 896), (1089, 908), (1097, 909), (1106, 925), (1106, 937), (570, 937), (570, 925), (579, 909), (587, 908), (587, 896), (595, 895), (595, 884), (640, 883.5)]), np.maximum(poly([(535.5, 922), (572, 922), (572, 937), (535.5, 937)]), poly([(1106, 922), (1140.5, 922), (1140.5, 937), (1106, 937)]))) * (1 - np.maximum.reduce([poly(p) for p in CHEEKS]))
    M['wood'] = np.maximum(poly([(799, 733), (877, 733), (877, 843.5), (799, 843.5)]), poly([(813, 411), (813, 332), (820, 320), (837, 315), (854, 320), (861, 332), (861, 411)])) * (1 - of) * om
    iron = of * ss(62, 46, lu) * ss(26, 16, r - b) * (Y > 748) * (Y < 879); M['metal'] = np.maximum(iron, (abs(X - 836) < 14) * (Y < 47) * al)
    o = np.zeros((H, W, 3)); a = np.zeros((H, W))
    for t in ('plaster', 'roof_tile', 'roof_sheet', 'turf', 'paving', 'wood', 'stone', 'brick', 'metal'): m = np.clip(M[t], 0, 1); col, w = TYPES[t]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - glass); o[a <= 0] = 0; return np.dstack([o, a * 255]), {t: int((np.all(o == TYPES[t][0], axis=2) & (a > 0)).sum()) for t in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    save(paint(back(rd)), o / 'snow_cover_back.png'); save(paint(front(rd)), o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); print(n)
