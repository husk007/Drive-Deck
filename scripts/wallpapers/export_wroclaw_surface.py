#!/usr/bin/env python3
"""Wroclaw Old Town Hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, snow_cover_front. The two recessed doors and the panes stay dry and free of snow. There are no plants and no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim
from export_wroclaw_light import COPPER_BAY, FOOTX, GABLE, HOUSES, LAMPS, PINS, area

G = Ground(800., 2.9, 1100.)                             # the hall stands about 60 m away: 740 px for its 40 m gable
# tiled slopes: plane, outline, cover, shade
ROOFS = [('main', [(456, 574), (517, 456), (492, 444), (573, 408), (650, 376), (720, 345), (850, 292), (906, 268), (1000, 226), (1046, 201), (1116, 171), (1152, 166), (1150, 190), (1040, 440), (1010, 470), (1000, 462), (934, 370), (931, 361), (919, 344), (917, 330), (912, 300), (900, 345), (870, 444), (846, 466), (812, 473), (755, 492.5), (668, 518)], .94, 0),
         ('main', [(339, 521), (400, 497), (394, 575), (391, 592), (289, 623), (300, 610), (331, 565), (303, 562)], .94, 0), ('main', [(242, 636), (278, 597), (280, 624)], .92, 0), ('main', [(292, 561), (331, 565), (315, 591), (297, 589)], .94, .01), ('main', [(436, 440), (518, 455), (456, 566), (455, 540), (450, 500), (440, 470)], .94, .01),
         ('main', [(667, 422), (714, 433), (704, 469), (680, 464)], .94, .01), ('main', [(791, 346), (868, 368), (855, 420), (821, 408), (806, 385)], .94, .01), ('main', [(931, 361), (967, 377), (982, 402), (950, 406)], .92, 0),
         ('back', [(60, 562), (112, 566), (110, 577), (98, 592), (92, 610), (84, 640), (80, 604), (64, 588)], .92, 0), ('back', [(153, 583), (216, 592), (205, 606), (184, 612), (182, 642), (172, 636), (170, 618)], .92, 0), ('back', [(230, 591), (272, 595), (272, 640), (243, 640), (246, 612)], .92, 0),
         ('back', [(1404, 548), (1431, 566), (1424, 588), (1406, 606)], .92, 0), ('back', [(1501, 530), (1560, 549), (1548, 584), (1524, 568), (1520, 556)], .92, 0), ('back', [(1560, 575), (1586, 520), (1600, 530), (1588, 560), (1575, 572)], .92, 0), ('back', [(1652, 500), (1672, 503), (1672, 518)], .9, 0)]
# masonry in front of the slopes: finial of the bay window, dormers and chimney
BLOCKS = [[(906, 240), (911, 240), (915, 250), (911, 262), (915, 270), (916, 276), (911, 282), (914, 290), (915.5, 298), (913, 306), (904, 306), (903, 298), (905, 290), (907, 282), (900, 277), (900, 270), (905, 264), (901, 254), (903, 248)], [(644, 473), (658, 428), (660, 402), (662.5, 396), (665, 402), (666, 420), (681, 465), (704, 470), (690, 484), (668, 510), (645, 523), (650, 512), (650, 474)], [(757, 428), (752, 424), (779, 330), (790, 345), (820, 408), (856, 420), (846, 428), (816, 470), (800, 482), (757, 492)], [(570, 430), (573, 380), (589, 380), (589, 410), (575, 426)], [(276, 598), (286, 555), (293, 560), (298, 590), (315, 592), (288, 624), (278, 622)], [(388, 600), (398, 510), (424, 405), (437, 440), (450, 500), (457, 545), (456, 575)], [(950, 405), (984, 402), (990, 470), (975, 455), (962, 425)]]
DOMES = [([(637, 137), (641, 126), (649, 120), (662, 120), (670, 127), (674, 137), (655, 133)], .92), ([(622, 192), (632, 182), (643, 172), (668, 172), (680, 181), (689, 192), (668, 187), (640, 187)], .92), ([(620, 239), (633, 231), (680, 231), (693, 245), (668, 242), (640, 244)], .92), ([(601, 279), (620, 258), (640, 246), (668, 246), (694, 255), (720, 281), (655, 266), (640, 262)], .92), ([(647, 110), (650, 101), (661, 101), (664, 110)], .9)]
LEDGES = [  # top edge, depth, how far the snow hangs below it
    ([(252, 720), (264, 720)], 1.4, .5), ([(276, 717.5), (290, 717)], 1.5, .5), ([(304, 715), (319, 711.5)], 1.7, .5), ([(333, 716), (351.5, 710)], 3.6, .4), ([(365, 711.5), (387, 705)], 4.4, .4), ([(431, 700), (440, 696)], 4.4, .4), ([(490, 692), (519.5, 684)], 4.6, .4), ([(561, 685), (596, 676.5)], 5.4, .4), ([(621, 676), (661, 669)], 5.8, .4), ([(727, 660.5), (776, 653.5)], 6.2, .4),
    ([(388, 708), (412, 703)], 1.6, .4), ([(441, 699.5), (461, 696)], 1.6, .4), ([(466, 695.5), (490, 691)], 1.6, .4), ([(520, 687.5), (533, 685.5)], 1.6, .4), ([(544, 685), (561, 682)], 1.6, .4),
    ([(337, 797), (350, 796)], 1.2, .4), ([(368, 797.5), (384, 797)], 1.3, .4), ([(428, 793.5), (444, 793)], 1.4, .4), ([(491, 792.5), (516, 792)], 1.6, .4), ([(565, 791), (592, 790.5)], 1.8, .4), ([(626, 790), (658, 788)], 1.8, .4), ([(727, 787.5), (767, 787)], 2.2, .5), ([(849, 787), (880, 787)], 2, .5), ([(988, 786), (1022, 786)], 2, .5),
    ([(517, 727.5), (558, 725.5)], 1.7, .4), ([(520, 726), (538, 668), (556, 722)], 4.6, .3), ([(520, 824), (549, 824)], 1.6, .8), ([(504, 829.5), (557, 829.5)], 1.6, .8), ([(499, 834.5), (559, 834.5)], 1.6, .8), ([(495, 839.5), (564, 839.5)], 1.6, .8),
    ([(848, 521), (910, 509), (978, 516), (1005, 526)], 2.6, .5), ([(850, 627), (912, 618), (980, 622), (1006, 628)], 2.6, .5), ([(857, 664), (912, 660), (978, 661), (1000, 665)], 1.6, .5),
    ([(1008, 677), (1066, 682)], 1.7, .4), ([(1121, 683), (1157, 687)], 1.7, .4), ([(1272, 693), (1286, 694)], 1.6, .4), ([(1333, 696.5), (1382, 701)], 1.7, .4), ([(1062, 639), (1128, 644.5)], 6.2, .4), ([(1182, 646), (1205, 646)], 5.4, .4), ([(1229, 646), (1245, 651)], 5, .4), ([(1282, 654.5), (1335, 660)], 6.2, .4),
    ([(1069, 788), (1121, 789)], 6.5, .4), ([(1289, 792), (1331, 793)], 6.5, .4), ([(1355, 788), (1380, 788)], 1.8, .4), ([(1069, 703), (1121, 703)], 1.6, .4), ([(1286, 709), (1331, 713)], 1.6, .4), ([(849, 736), (881, 735)], 1.4, .4), ([(987, 735.5), (1022, 735.5)], 1.6, .4),
    ([(1025, 601), (1058, 602)], 1.4, .3), ([(1142, 611), (1176, 611)], 1.4, .3), ([(1253, 621), (1284, 620)], 1.4, .3), ([(1343, 631), (1374, 630)], 1.4, .3), ([(1172, 704), (1216, 638), (1262, 713)], 3.4, .3), ([(1152, 738.5), (1179, 739)], 1.8, .4), ([(1256, 741.5), (1280, 742)], 1.8, .4), ([(1155, 806), (1181, 806)], 1.8, .4), ([(1257, 806), (1279, 806)], 1.8, .4),
    ([(1174, 830), (1268, 830)], 1.8, .9), ([(1165, 835.5), (1286, 835.5)], 1.8, .9), ([(1150, 841), (1299, 841)], 1.8, .9), ([(1143, 846), (1312, 846)], 1.8, .9),
    ([(1037, 463), (1146, 483.5)], 2.6, .6), ([(1152, 475), (1253, 490)], 2.8, .6), ([(1254, 491.5), (1352, 508)], 2.6, .6), ([(1362, 508), (1403, 519)], 2.4, .5), ([(1150, 354), (1249, 374)], 2.8, .6), ([(1184, 335), (1203, 337)], 1.6, .4),
    ([(978, 403), (1019, 403)], 2, .5), ([(1011, 352), (1039, 354)], 2, .5), ([(1014, 439), (1037, 441)], 1.8, .4), ([(1033, 294), (1068, 297)], 2.2, .5), ([(1040, 371), (1061, 375)], 1.8, .4), ([(1066, 321), (1085, 324)], 1.7, .4), ([(1089, 270), (1106, 273)], 1.7, .4), ([(1108, 217), (1131, 219)], 1.7, .4), ([(1138, 151), (1160, 151)], 1.8, .4), ([(1134, 180), (1148, 181)], 1.6, .4), ([(1350, 438), (1392, 441)], 2.2, .5),
    ([(645, 472), (662, 421), (679, 464)], 4.4, .3), ([(753, 424), (780, 336), (817, 406)], 4.2, .3), ([(770, 471.5), (797, 463.5)], 1.6, .4), ([(800, 411), (820, 411)], 1.8, .4), ([(591, 371), (640, 349)], 1.3, .3), ([(279, 589), (289, 564), (296, 588)], 4.2, .3), ([(409, 575), (423, 571)], 1.2, .3),
    ([(0, 601), (81, 607.5)], 2, .5), ([(0, 633), (85, 639)], 2.2, .5), ([(0, 756.5), (82, 759)], 1.6, .4), ([(87, 637), (180, 646)], 2.2, .5), ([(85, 760.5), (178, 763)], 1.6, .4), ([(110, 577), (153, 580.5)], 1.7, .4), ([(183, 650.5), (242, 657)], 2, .5), ([(199, 616), (245, 621)], 1.8, .4), ([(180, 764), (240, 766)], 1.6, .4),
    ([(1412, 611.5), (1537, 592)], 2.4, .5), ([(1429, 574), (1522, 559)], 2, .5), ([(1420, 765), (1541, 760)], 1.7, .4), ([(1546, 593.5), (1672, 574)], 2.4, .5), ([(1590, 537), (1672, 523)], 2, .5), ([(1551, 760.5), (1672, 757)], 1.7, .4)]
DOORS = [[(1178, 735), (1186, 716), (1204, 706), (1222, 718), (1230, 735), (1231, 829), (1180, 829)], [(537, 757), (544, 741), (551, 757), (551, 823), (538, 823)]]
PATHS = [([(1230, 941), (1222, 890), (1222, 850)], 1.3), ([(0, 900), (420, 878), (836, 884), (1260, 876), (1672, 902)], 1.2), ([(530, 941), (528, 880), (530, 846)], .8)]
QUIET = {'b_oval'}


def slopes(c, planes):
    """Tiles inside every outline. Dormers, chimneys, pinnacles, the gable and the copper roof of the bay window cut into them and stay bare."""
    block = np.maximum.reduce([area(p) for p in BLOCKS + PINS + [COPPER_BAY, GABLE]]); block = np.maximum(block, (X > 1133) & (X < 1390)); out = []
    for i, (k, p, cov, sh) in enumerate(ROOFS):
        m = poly(p) * planes[k]
        if k == 'back': warm = ndi.gaussian_filter(c[..., 0] - c[..., 2], .9); m = m * ndi.binary_opening(ndi.binary_closing((warm > 34) & (ndi.gaussian_filter(c @ L, .9) < 128), np.ones((3, 5))), np.ones((3, 3))) if i != len(ROOFS) - 2 else m
        elif i in (0, 1, 2): m = m * (1 - block)
        elif i == 7: m = m * (1 - area(COPPER_BAY))
        out.append((np.clip(m, 0, 1), cov, sh))
    return out


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; solid = np.maximum(ob, om); lip = np.maximum(ndi.grey_dilation(solid, (3, 1)), 0)
    hp = lu - ndi.gaussian_filter(lu, (3, 3)); wind = noise((H, W), (13, 24), 2501) + .5 * noise((H, W), (4, 7), 2502)
    for i, (m, cov, sh) in enumerate(slopes(c, dict(back=ob, main=om))):       # the glazed pattern of the large slope is colour, not relief: it must not print through
        k = .45 if i == 0 else 1.; m = ndi.gaussian_filter(m, .5) * (solid > 0); joint = ss(-9, -26, hp) * k; bare = ss(1.0, 2.4, wind) * .5; A = merge(A, m * np.clip(cov - .11 * joint - bare * (.3 + .6 * joint), 0, 1), .92 + sh + .0028 * k * np.clip(hp, -18, 8) + .018 * wind)
    edge = np.clip(1.3 * ndi.gaussian_filter(rim(np.maximum(solid, of), 3, 1), .4), 0, 1); A = merge(A, edge * ob * (Y < 700) * .95, .96 * one); A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(np.maximum(solid, of), 2, 1), .4), 0, 1) * om * (Y < 640) * (Y > 60) * ~((X > 1152) & (X < 1163) & (Y > 120) & (Y < 143)) * .90, .96 * one)
    k = noise((H, W), (5, 3), 2503); green = ss(14, 4, ndi.gaussian_filter(c[..., 0] - c[..., 1], .6))
    for p, cov in DOMES: x = [q[0] for q in p]; mid, half = (min(x) + max(x)) / 2, (max(x) - min(x)) / 2; A = merge(A, ndi.gaussian_filter(area(p) * om * green, .5) * np.clip(cov + .05 * k - .05 * ss(-4, -14, hp), 0, .97), .95 + .02 * k - .09 * ss(-.2, 1, (X - mid) / half) + .002 * np.clip(hp, -14, 6))
    # the copper spire of the bay window is steep: snow holds on the flared foot and thins out upwards
    spire = area(COPPER_BAY) * om; hold = ss(395, 452, Y + 7 * k); A = merge(A, ndi.gaussian_filter(spire, .5) * hold * np.clip(.90 - .16 * ss(-3, -12, hp), 0, 1), .94 + .02 * k - .10 * ss(0, 10, X - 910) + .002 * np.clip(hp, -14, 6))
    n = 0
    for p, t, u in LEDGES: n += 1; a, s = ledge(p, t, u, 2510 + n); A = merge(A, a * lip * .96, s)
    for name, x0, y0, x1, y1, _ in HOUSES:
        if 'shop' in name or name in QUIET: continue
        n += 1; q = (.08 if name[0] in 'abc' else -.12) * (x1 - x0) / 2; a, s = ledge([(x0 - 2, y1 + 1.6 - q), (x1 + 2, y1 + 1.6 + q)], 1.7, .5, 2510 + n); A = merge(A, a * .94, s)
    dry = np.maximum.reduce([area(p) for p in DOORS]); return A[0] * (1 - glass) * (1 - of) * (1 - dry), A[1]


def front(rd):
    near = rd('terrain_near'); base = rd('base_reference'); lu = base[..., :3] @ L; tn = near[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); foot = np.interp(X, *FOOTX); depth = ss(848, 885, Y); rel = G.relief(2600, ((3.6, .055), (1.4, .035), (.6, .020)))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (1., .85, .7))]); prints = ss(-.2, 1., G.field(.7, 2603) + .5 * G.field(1.4, 2604)); thin = ss(.7, 2.1, G.field(5., 2605) + .7 * G.field(1.7, 2606)); joint = ss(-3, -15, hp) * depth
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint; edge = ss(-.5, 3, Y - foot + 1.0 * noise((H, W), (1, 9), 2607)); cover = cover * (.62 + .38 * edge)
    A = merge(A, tn * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin); post = ndi.grey_dilation((rd('occlusion_front')[..., 3] / 255.) * (1 - tn), (5, 3))
    for i, (_, x, y0, _, a, _, base_y) in enumerate(LAMPS):      # hoods and plinths of the lanterns
        k = a / 9.; b, s = ledge([(x - a - 2 * k, y0 - .6), (x - 4.5 * k, y0 - 5.5 * k), (x, y0 - 8 * k), (x + 4.5 * k, y0 - 5.5 * k), (x + a + 2 * k, y0 - .6)], 1.9 * k, .6, 2620 + i); A = merge(A, b * .95 * post, s); b, s = ledge([(x - 8.5 * k, base_y - 5 * k), (x + 8.5 * k, base_y - 5 * k)], 1.8 * k, .6, 2630 + i); A = merge(A, b * .95 * post, s)
    return A


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'brick': ((200, 80, 50), .70), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((170, 60, 90), .70), 'roof_sheet': ((90, 90, 110), .85), 'gilding': ((230, 180, 40), .35), 'metal': ((40, 40, 40), .55)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); tn = rd('terrain_near')[..., 3] / 255.; dry = np.maximum.reduce([rd('windows_mask')[..., 3] / 255., rd('lamps_mask')[..., 3] / 255.] + [area(p) for p in DOORS])
    f = lambda v, s: ndi.gaussian_filter(v, s); red = f(c[..., 0] - c[..., 1], 1.6) / np.maximum(f(c[..., 0], 1.6), 1); sl = np.maximum.reduce([v[0] for v in slopes(c, dict(back=ob, main=om))]); clean = lambda m, n=40: ndi.binary_closing(ndi.binary_opening(m, np.ones((2, 2))), np.ones((3, 3)))
    gable = area(GABLE) > .5; brick = om * clean((red > .30) & ~gable); brick = brick * (sl < .5); sheet = om * (np.maximum(area(COPPER_BAY), (Y > 56) & (Y < 286) & (X > 590) & (X < 725) & clean(red < .10))); gold = om * ((np.hypot(X - 655, Y - 50) < 6) | (Y < 42) & (X < 670))
    clock = om * (np.hypot((X - 1200) / 40, (Y - 427) / 51) < 1) * (f(c[..., 0] - c[..., 2], .7) > 60)
    M = dict(plaster=np.maximum(ob, om * gable * (red < .22)), stone=om * ~(gable & (red < .22)), brick=brick, roof_tile=(sl > .5) * sl, roof_sheet=sheet, gilding=np.maximum(gold, clock), metal=of * (1 - tn), paving=tn); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); g = rd('windows_mask')[..., 3] > 127; al = rd('base_reference')[..., 3]
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 2) & (al == 0)).sum()), 'snow_over_3px_above_base_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 25) & (ndi.maximum_filter(al, (7, 7)) == 0)).sum())}}))
