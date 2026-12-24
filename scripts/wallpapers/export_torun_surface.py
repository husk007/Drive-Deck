#!/usr/bin/env python3
"""Torun Old Town Hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks_front, crowns_<season>_front, ground_<season>, snow_cover_front. Panes, doorways and the open arches of the corner turret stay dry and free of snow; snow_cover_front leaves out the trunks. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_torun_light import EAVES, FOOTX, HALL, HOUSES, LAMPS, TURRET_ARCHES, area, zones
from export_town_surface import Ground, X, Y, merge, noise, paint, rim

G = Ground(800., 2.9, 1100.)                             # the corner of the hall stands about 45 m away
# lower edge of the tiles: rows above the top of the wall taken by the gutter
GUTTER = ([296, 415, 550, 700, 800, 830, 862, 930, 1000, 1100, 1200, 1300, 1388], [5, 6, 8, 9, 9, 0, 10, 12, 12, 11, 6, 7, 7])
CHEEK = [(1080, 501), (1112, 489), (1114, 478), (1126, 474), (1126, 554), (1118, 546)]      # brick side wall of the right gable
BACK_ROOFS = [[(60, 621), (70, 636), (84, 661), (68, 655), (60, 640)], [(84, 643), (117, 634), (130, 630), (112, 641), (110, 652), (96, 662), (90, 662)], [(180, 658), (197, 646), (198, 692), (190, 684), (182, 668)], [(228, 666), (274, 670), (262, 684), (250, 690), (244, 706), (240, 690), (230, 680)], [(284, 671), (300, 682), (300, 700), (292, 682)],
              [(1384, 684), (1398, 674), (1398, 684), (1384, 694)], [(1446, 687), (1478, 673), (1474, 688), (1460, 698), (1448, 700)], [(1507, 674), (1557, 652), (1548, 668), (1546, 682), (1530, 696), (1518, 694), (1509, 684)], [(1600, 648), (1626, 639), (1625, 692), (1614, 678), (1606, 662)], [(1618, 637), (1640, 621), (1672, 604), (1672, 619)]]
LEDGES = [  # top edge, depth, how far the snow hangs below it
    ([(726, 107), (794, 74.5)], 2, .5), ([(823, 74.5), (889, 107)], 2, .5), ([(733, 132), (784, 110)], 1.8, .4), ([(832, 110), (882, 132)], 1.8, .4), ([(725, 224), (793, 199)], 1.7, .4), ([(824, 199), (890, 224)], 1.7, .4), ([(794, 137), (808, 133), (823, 137)], 1.8, .4), ([(794, 192), (808, 187.5), (823, 192)], 1.6, .4), ([(710, 176), (726, 172)], 1.6, .4), ([(888, 172), (903, 176)], 1.6, .4), ([(715, 331), (806, 304)], 1.8, .4), ([(853, 318), (900, 334)], 1.8, .4),
    ([(823, 291), (838, 291)], 1.6, .4), ([(809, 319), (824, 315), (839, 315), (852, 321)], 1.8, .5), ([(811, 360), (821, 358), (839, 358), (850, 361)], 1.7, .4), ([(800, 437), (818, 433), (845, 433), (862, 438)], 2, .5), ([(801, 472), (820, 468), (842, 468), (862, 473)], 1.8, .4),
    ([(447, 497), (480, 484), (520, 469), (556, 460)], 2.6, .6), ([(470, 422), (492, 396.5), (526, 408)], 2.6, .5), ([(448, 515), (479, 503)], 1.4, .3), ([(1122, 463.5), (1160, 478), (1200, 494), (1229, 505)], 2.6, .6), ([(1143, 412), (1158, 409), (1177, 401), (1200, 429)], 2.6, .5), ([(1124, 459), (1140, 456), (1149, 449)], 2.4, .6), ([(447, 560), (478, 550), (540, 531)], 1.4, .3),
    ([(471, 755), (523, 751)], 2, .5), ([(1140, 751), (1206, 755)], 2.4, .6), ([(631, 787), (660, 781.5)], 2.4, .4), ([(1016, 782), (1045, 787.5)], 2.4, .4), ([(1157, 802.5), (1175, 802.5)], 1.2, .3),
    ([(547, 843.5), (574, 842.5)], 1.8, .5), ([(587, 843.5), (610, 842.5)], 1.8, .5), ([(667, 845), (707, 845)], 1.9, .5), ([(716, 847.5), (756, 846.5)], 1.9, .5), ([(764, 848.5), (806, 847)], 1.9, .5), ([(856, 847), (904, 848.5)], 1.9, .5), ([(912, 846), (956, 847.5)], 1.9, .5), ([(966, 844), (1007, 843.5)], 1.9, .5), ([(1068, 843), (1092, 843.5)], 1.8, .5), ([(1106, 843), (1130, 843)], 1.8, .5),
    ([(0, 623), (59, 633)], 2, .5), ([(0, 660), (97, 675)], 2.2, .5), ([(0, 798.5), (92, 801)], 1.6, .4), ([(108, 650), (180, 659.5)], 2, .5), ([(98, 675.5), (192, 688)], 2.2, .5), ([(94, 801), (188, 804.5)], 1.6, .4), ([(198, 692), (243, 697)], 1.8, .4), ([(200, 717.5), (245, 721)], 1.8, .4), ([(248, 716.5), (299, 722)], 2, .5), ([(246, 804.5), (299, 805)], 1.5, .4),
    ([(1385, 707), (1460, 707)], 2, .5), ([(1385, 801), (1460, 801)], 1.6, .4), ([(1461, 705.5), (1530, 705.5)], 2, .5), ([(1461, 802.5), (1530, 802.5)], 1.6, .4), ([(1530, 701.5), (1624, 701.5)], 2.2, .5), ([(1546, 668), (1609, 668)], 1.8, .4), ([(1558, 649), (1600, 649)], 1.6, .4), ([(1530, 802.5), (1624, 802.5)], 1.6, .4), ([(1625, 798.5), (1672, 795.5)], 1.7, .4), ([(1638, 654), (1662, 645)], 1.5, .4), ([(1636, 705), (1663, 698.5)], 1.5, .4)]
DOORS = [[(482, 858), (482, 800), (487, 787), (495, 780), (503, 785), (509, 797), (510, 858)], [(636, 862), (636, 803), (648, 797), (660, 803), (660, 862)], [(1014, 863), (1014, 803), (1028, 798), (1041, 803), (1038, 863)], [(1157, 859), (1157, 800), (1162, 785), (1175, 777), (1186, 790), (1187, 859)], [(380, 854), (380, 808), (385, 805), (391, 809), (391, 854)], [(1293, 853), (1293, 811), (1299, 807), (1304, 811), (1304, 853)]]
PATHS = [([(1174, 859), (1150, 890), (1080, 941)], 1.1), ([(0, 905), (420, 890), (836, 896), (1260, 888), (1672, 906)], 1.2), ([(495, 858), (520, 892), (600, 941)], 1.)]


def slopes(c, back, main):
    """Tiles of the hall: everything of its plane that is no wall, gable, tower or turret. Tiles of the tenements inside measured outlines."""
    z = zones(main); used = np.maximum.reduce([z[k] for k in ('turret', 'gable', 'wall', 'tower')] + [area(CHEEK)]); far = ((X < 336) & (Y < np.interp(X, [290, 300, 336], [640, 622, 590]))) | ((X > 1346) & (Y < np.interp(X, [1346, 1372, 1392], [592, 620, 640]))); edge = np.interp(X, *EAVES) - np.interp(X, *GUTTER)
    hall = main * (1 - used) * ~far * ss(.7, -.7, Y - edge) * (Y > 340); lab, _ = ndi.label(hall > .5); sz = np.bincount(lab.ravel()); sz[0] = 0; hall = hall * ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz > 300)), np.ones((3, 3)))
    warm = ndi.gaussian_filter(c[..., 0] - c[..., 2], .9); out = [(hall, .95, 0)]
    for i, p in enumerate(BACK_ROOFS): m = area(p) * back; out.append((m * (ndi.binary_closing(warm > 30, np.ones((3, 5))) if i else 1), .92, 0))
    return out


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; solid = np.maximum(ob, om); lip = ndi.grey_dilation(solid, (3, 1))
    hp = lu - ndi.gaussian_filter(lu, (3, 3)); wind = noise((H, W), (13, 24), 2701) + .5 * noise((H, W), (4, 7), 2702)
    for i, (m, cov, sh) in enumerate(slopes(c, ob, om)):
        k = .6 if i == 0 else 1.; m = ndi.gaussian_filter(m, .5) * (solid > 0); joint = ss(-9, -26, hp) * k; bare = ss(1.0, 2.4, wind) * .5; A = merge(A, m * np.clip(cov - .11 * joint - bare * (.3 + .6 * joint), 0, 1), .93 + sh - .05 * (X > 850) * (i == 0) + .0026 * k * np.clip(hp, -18, 8) + .018 * wind)
    sky = np.maximum(solid, of); A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(sky, 3, 1), .4), 0, 1) * ob * (Y < 720) * .95, .96 * one); A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(sky, 2, 1), .4), 0, 1) * om * (Y < 645) * ((Y > 40) | (abs(X - 808) > 8)) * .92, .96 * one)
    # sheet metal of the corner turret: dome and skirt
    k = noise((H, W), (5, 3), 2703)
    for p, x0, x1 in (([(812, 312), (824, 306), (837, 306), (849, 311), (852, 319), (839, 314), (824, 314), (809, 319)], 809, 852), ([(811, 366), (821, 363), (839, 363), (850, 366), (872, 388), (845, 378), (819, 377), (796, 384)], 796, 872)): A = merge(A, ndi.gaussian_filter(area(p) * om, .5) * np.clip(.93 + .05 * k - .05 * ss(-4, -14, hp), 0, .97), .95 + .02 * k - .10 * ss(-.2, 1, (X - (x0 + x1) / 2) / ((x1 - x0) / 2)))
    n = 0
    for p, t, u in LEDGES: n += 1; a, s = ledge(p, t, u, 2710 + n); A = merge(A, a * lip * .96, s)
    for name, _, p in HALL:                                # the sill is the lower side of the frame
        if len(p) != 4: continue
        n += 1; (x0, _), (x1, _), (_, y1), (_, y0) = p; deep = 1.9 if name[2:5] in ('mid', 'low') else 1.5; k = 1.2 if '_up' in name or 'gable' in name else .2
        a, s = ledge([(x0 - 1, y0 + k), (x1 + 1, y1 + k)], deep, .4, 2710 + n); A = merge(A, a * .95, s)
    for name, v in HOUSES.items():
        for x0, y0, x1, y1, _ in v: n += 1; q = .06 * (x1 - x0) / 2 * (name in 'abcd') - .16 * (x1 - x0) / 2 * (name == 'h'); a, s = ledge([(x0 - 2, y1 + 1.4 - q), (x1 + 2, y1 + 1.4 + q)], 1.6, .5, 2710 + n); A = merge(A, a * lip * .94, s)
    for name, x, y0, _, a_, _, _, _ in LAMPS: n += 1; a, s = ledge([(x - a_ - 1, y0 - .4), (x, y0 - (6 if name.startswith('hall') else 4)), (x + a_ + 1, y0 - .4)], 1.5, .4, 2710 + n); A = merge(A, a * .94 * lip, s)
    dry = np.maximum.reduce([area(p) for p in DOORS[:3] + DOORS[4:] + TURRET_ARCHES]); return A[0] * (1 - glass) * (1 - of) * (1 - dry), A[1]


def front(rd):
    near = rd('terrain_near'); lu = rd('base_reference')[..., :3] @ L; tn = near[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); foot = np.interp(X, *FOOTX); depth = ss(858, 895, Y); rel = G.relief(2800, ((3.6, .055), (1.4, .035), (.6, .020)))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.75, .7, .6))]); walk = ndi.gaussian_filter(walk, (1.5, 7)); prints = ss(-.2, 1., G.field(.7, 2803) + .5 * G.field(1.4, 2804)); thin = ss(.7, 2.1, G.field(5., 2805) + .7 * G.field(1.7, 2806)); joint = ss(-3, -15, hp) * depth
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint; edge = ss(-.5, 3, Y - foot + 1.0 * noise((H, W), (1, 9), 2807)); cover = cover * (.62 + .38 * edge)
    A = merge(A, tn * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    top = ndi.gaussian_filter1d(ndi.median_filter(np.where((tn > .5).any(0), (tn > .5).argmax(0), H).astype(float), 25), 9); drift = np.clip(1.1 + .7 * ndi.gaussian_filter1d(np.random.default_rng(2808).standard_normal(W), 5) * 4.2, .3, 2.6); door = np.maximum.reduce([area(p) for p in DOORS])      # a little snow blown against the foot of the walls hides the stepped joint
    A = merge(A, np.clip(Y + 1 - (top - drift), 0, 1) * (Y < top + 2) * (X > 300) * (X < 1386) * (1 - door) * .92, .93 * np.ones((H, W)))
    tr = rd('trunks_front')[..., 3] / 255.; A = A[0] * (1 - np.clip(1.15 * tr, 0, 1)), A[1]                          # trunks stand before the square; snow stays on the upper sides of the twigs
    hold = np.clip(1.5 * np.clip(tr - .75 * np.roll(tr, 1, 0), 0, 1), 0, 1) * (1 - ndi.gaussian_filter(ndi.grey_opening(tr, (4, 4)), .5)) * ss(-.9, .5, noise((H, W), (2.2, 3), 2809)) * (Y < 760); return merge(A, .66 * hold, .97 * np.ones((H, W)))


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'brick': ((200, 80, 50), .70), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((170, 60, 90), .70), 'roof_sheet': ((90, 90, 110), .85), 'metal': ((40, 40, 40), .55)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); tn = rd('terrain_near')[..., 3] / 255.; dry = np.maximum.reduce([rd('windows_mask')[..., 3] / 255., rd('lamps_mask')[..., 3] / 255.] + [area(p) for p in DOORS + TURRET_ARCHES])
    f = lambda v, s: ndi.gaussian_filter(v, s); red = f(c[..., 0] - c[..., 1], 1.4) / np.maximum(f(c[..., 0], 1.4), 1); sl = np.maximum.reduce([v[0] for v in slopes(c, ob, om)]); clean = lambda m: ndi.binary_closing(ndi.binary_opening(m, np.ones((2, 2))), np.ones((3, 3))); gut = np.interp(X, *EAVES) - Y
    brick = om * clean(red > .20) * (sl < .5); sheet = om * ((gut > 1) & (gut < np.interp(X, *GUTTER) + 1) & (sl < .5) & (abs(X - 832) > 32) & (red < .2)); iron = om * ((Y > 53) & (Y < 104) & (abs(X - 808) > 14) & (red < .14))
    M = dict(plaster=ob, stone=om, brick=brick, roof_tile=(sl > .5) * sl, roof_sheet=sheet, metal=iron, paving=tn); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); g = rd('windows_mask')[..., 3] > 127; al = rd('base_reference')[..., 3]; up = ndi.grey_dilation(al, footprint=np.r_[np.zeros((5, 1)), np.ones((6, 1))][::-1] > 0); doors = np.maximum.reduce([area(p) for p in DOORS[:3] + DOORS[4:] + TURRET_ARCHES]) > .9; S = np.maximum(sb[..., 3], sf[..., 3] * (rd('trunks_front')[..., 3] == 0))      # snow on twigs in front of a window is not snow on the pane
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_in_doorways_px': int(((S > 25) & doors & (al > 0) & (sf[..., 3] == 0)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (al == 0)).sum())}}))
