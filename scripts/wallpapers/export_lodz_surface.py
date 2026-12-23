#!/usr/bin/env python3
"""Lodz Manufaktura SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, trunks and crowns of the planters, BASE front, snow_cover_front.
The three basins carry no snow and no ice: their water has its own mask. The paving under the glass canopy stays almost free of snow.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_lodz_light import FOOT, LAMPS, LOWER, VX
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim
from repair_lodz_base_v2 import HR, POOLS, RIM, SS, UW, face

G = Ground(713., 1.31, 1100., VX)                        # the paving camera of repair_lodz_base_v2.py
ROOFS = [('back', [(1317, 583), (1326, 575), (1341, 566), (1440, 564), (1550, 561.5), (1672, 559), (1672, 571.5), (1562, 572), (1540, 573.5), (1440, 575.5), (1334, 578.5)], .95), ('back', [(1220, 597), (1317, 595), (1317, 603.5), (1220, 605)], .94)]
UPSILL = [(625, 489, 659, 500), (669.5, 503, 705, 514), (715, 516, 747, 527), (755, 529, 780, 537), (788, 539, 815, 547), (823, 549, 848, 557), (855, 558, 878, 565), (886, 566, 907, 573), (920, 577, 938, 583), (943, 583, 958, 588.5), (963, 589, 976, 593), (981, 595, 995, 599.5), (1006, 603, 1019, 608), (1025, 608.5, 1038, 613), (1043, 613.5, 1054, 617.5), (1058, 617.5, 1068, 621), (1072, 621.5, 1081, 624.5), (1086, 625, 1094, 628)]
LEDGES = [([(0, 349), (84, 372.5)], 3.6, .8), ([(138, 385), (262, 420.5)], 3.4, .8), ([(341, 452.5), (409, 471)], 3.2, .6), ([(341, 483), (440, 470.5)], 2.6, .8), ([(440, 470.5), (704, 543)], 3.4, .9),          # sills and the canopy
          ([(905, 446.5), (1003, 494.5)], 4.0, .8), ([(1003, 495.5), (1103, 547)], 3.4, .7), ([(1142, 566), (1186, 588)], 2.4, .6), ([(1186, 588.5), (1219, 603.5)], 1.6, .4),                                       # lower roofs in front of walls
          ([(704, 554), (786, 576), (915, 607.5), (1000, 628.5), (1100, 650.5), (1142, 657.5)], 1.7, .5), ([(1145, 661.5), (1176, 669), (1200, 673), (1218, 677.5)], 1.3, .4),
          ([(991, 405.5), (1116, 398)], 2.0, .6), ([(1116, 398), (1143, 417.5)], 1.6, .5), ([(991, 476.5), (1116, 470)], 1.8, .5), ([(1116, 470), (1142, 486.5)], 1.5, .4), ([(1003, 494.5), (1116, 488.5)], 2.0, .6), ([(1116, 488.5), (1142, 503.5)], 1.6, .5), ([(1142, 517.5), (1190, 515.5)], 2.0, .5),
          ([(1118, 556.5), (1136, 562)], 1.3, .4), ([(1118, 630.5), (1134, 635)], 1.3, .4), ([(1222, 667), (1312, 666)], 1.5, .4), ([(1220, 678.5), (1317, 678)], 1.4, .4),
          ([(48, 754), (147, 753)], 2.0, .6), ([(0, 777), (66, 777.5)], 5.5, .6), ([(149, 772), (231, 770)], 5.5, .6), ([(232, 761), (280, 761)], 1.8, .5), ([(568, 746), (623, 745)], 1.8, .5)] + [([(a, b), (c, d)], max(3.4 * (VX - a) / 780, 1.2), .6) for a, b, c, d in UPSILL]
HOODS = [([(275, 392.5), (284, 387.5), (291, 381), (307, 381), (314, 387.5), (323, 396.5)], 2.5), ([(290, 370), (299, 365.5), (308, 370.5)], 1.8), ([(348.5, 411), (357, 405.5), (363.5, 398.5), (378, 398.5), (384.5, 405), (394, 413.5)], 2.5), ([(361, 390), (370.5, 385.5), (380, 390.5)], 1.8),
         ([(754.5, 533), (761, 529.5), (764, 525), (773, 525), (776, 529.5), (780, 534)], 1.8), ([(787, 540.5), (792, 536), (795, 532), (803, 532), (805.5, 536.5), (809.5, 541)], 1.8), ([(957, 602), (963, 598), (967, 598), (973, 602.5)], 1.4), ([(976, 604.5), (981, 600.5), (985, 600.5), (991, 606)], 1.4),
         ([(314, 821), (356, 821)], 2.6), ([(319, 743), (350, 743)], 1.6), ([(773, 781), (795, 781)], 1.8), ([(965, 770.5), (980.5, 770.5)], 1.4)]
FAR_HOODS = [([(1091, 637), (1095.5, 634), (1101, 637)], 1.3), ([(1103.5, 638.5), (1108, 635), (1113, 639)], 1.3), ([(1169, 658), (1172.5, 655.5), (1176, 658)], 1.1), ([(1180.5, 659), (1184, 656.5), (1187.5, 659.5)], 1.1), ([(1211.5, 667.5), (1215, 665), (1218, 668)], 1.1), ([(1220.5, 668.5), (1223.5, 666), (1226.5, 669)], 1.1), ([(1252.5, 679), (1255, 677), (1257.5, 679)], 1.), ([(1260.5, 679.5), (1263, 677.5), (1265, 679.5)], 1.)]
PLANTERS = [([(209, 784), (306.5, 784)], 3.0), ([(683, 762.8), (736, 762.8)], 2.2), ([(839.5, 758), (882, 758)], 1.9), ([(1046, 748.8), (1074.5, 748.8)], 1.5)]
CANOPY = [(338, 783), (568, 774), (700, 771), (640, 790), (520, 803), (352, 812)]                    # paving sheltered by the glass roof
TRACKS = [([(1672, 800), (1240, 800), (1050, 850), (700, 925), (560, 941)], 1.1), ([(455, 786), (400, 850), (300, 941)], 1.0), ([(1370, 747), (1290, 790), (1180, 860), (1100, 941)], .9), ([(120, 860), (460, 806), (800, 779), (1040, 763), (1200, 752)], .8)]


def tops():
    """Upper faces of the brick kerbs, from the geometry that drew them."""
    m = np.zeros((H * SS, W * SS))
    for v0, v1 in POOLS:
        for p, e1, l1, e2, l2 in (((0, v1 - RIM, HR), (1, 0, 0), UW, (0, 1, 0), RIM), ((UW - RIM, v0, HR), (0, 1, 0), v1 - v0, (1, 0, 0), RIM), ((0, v0, HR), (0, 1, 0), v1 - v0, (1, 0, 0), RIM), ((0, v0, HR), (1, 0, 0), UW, (0, 1, 0), RIM)):
            sl, k, *_ = face(p, e1, l1, e2, l2); m[sl] = np.maximum(m[sl], k)
    return m.reshape(H, SS, W, SS).mean((1, 3))


def back(rd):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; solid = np.maximum(ob, om); alls = np.maximum(solid, of); lip = ndi.grey_dilation(solid, (5, 3))
    hp = lu - ndi.gaussian_filter(lu, (3, 3)); wind = noise((H, W), (6, 26), 2701) + .5 * noise((H, W), (3, 8), 2702)
    for k, p, cov in ROOFS: m = ndi.gaussian_filter(poly(p), .5) * dict(back=ob, main=om)[k]; A = merge(A, m * np.clip(cov - .14 * ss(-4, -16, hp) - .30 * ss(1.1, 2.4, wind), 0, 1), .92 + .004 * np.clip(hp, -14, 8) + .018 * wind)
    cut = (np.maximum(alls[0], alls[1]) > 0)[None] & (Y < 14)      # the wall that leaves the frame at the top has no edge there
    spire = (X > 1072) & (X < 1086) & (Y < 326)
    for t, zone in ((4, (X < 640) | (X > 918)), (8, (X >= 640) & (X <= 918))): A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(alls, t, 1), .45), 0, 1) * solid * zone * (Y < 606) * ~spire * ~cut * .95, .97 - .05 * ss(0, 1, noise((H, W), (2, 9), 2703 + t)))
    n = 0
    for p, t, u in LEDGES: n += 1; a, s = ledge(p, t, u, 2710 + n); A = merge(A, a * lip * .96, s)
    for x0, x1, _, _, sill, _ in LOWER: n += 1; k = (VX - x0) / 780; a, s = ledge([(x0 + 1, sill + 9 * k), (x1 + 11 * k, sill + 11 * k)], max(5.5 * k, 1.3), .5, 2710 + n); A = merge(A, a * om * .95, s)
    for p, t in FAR_HOODS: n += 1; a, s = ledge(p, t, .4, 2710 + n); A = merge(A, a * .95, s)
    glass = np.where(Y < 510, glass, np.maximum(glass, poly([(341, 572), (398, 527), (568, 558), (568, 775), (341, 782)]))); return A[0] * (1 - np.minimum(1.6 * glass, 1)) * (1 - of), A[1]


def front(rd, channel, water):
    base = rd('base_reference'); lu = base[..., :3] @ L; tn = rd('terrain_near')[..., 3] / 255.; of = rd('occlusion_front')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W)); hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); foot = np.interp(X, *FOOT); depth = ss(748, 790, Y); rel = G.relief(2800, ((3.6, .055), (1.4, .035), (.6, .020)))
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(TRACKS, (1., .9, .8, .8))]); prints = ss(-.2, 1., G.field(.7, 2803) + .5 * G.field(1.4, 2804)); thin = ss(.7, 2.1, G.field(5., 2805) + .7 * G.field(1.7, 2806)); joint = ss(-3, -15, hp) * depth
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.18 + .30 * joint) - .10 * joint; edge = ss(-.5, 3, Y - foot + noise((H, W), (1, 9), 2807)); cover *= .62 + .38 * edge; dry = np.clip(ndi.gaussian_filter(poly(CANOPY), (3, 9)) * 1.15 + .10 * noise((H, W), (1.5, 7), 2808) * ss(.02, .3, ndi.gaussian_filter(poly(CANOPY), (3, 9))), 0, 1); cover *= 1 - .90 * dry
    A = merge(A, tn * (1 - channel) * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    k = tops(); lift = np.maximum(k, np.roll(k, -1, 0) * .9); A = merge(A, np.clip(lift, 0, 1) * (1 - water) * tn * (.95 - .10 * ss(.8, 2, noise((H, W), (1.2, 6), 2809))), .965 - .05 * ss(0, 1.5, noise((H, W), (1.5, 8), 2810)))
    post = ndi.grey_dilation(of * (1 - tn), (5, 3)); n = 0
    for p, t in HOODS + PLANTERS: n += 1; a, s = ledge(p, t, .6, 2820 + n); A = merge(A, a * .95 * post, s)
    tw = rd('trunks_front')[..., 3] / 255.; up = np.clip(tw - .75 * np.roll(tw, 1, 0), 0, 1); hold = np.clip(1.5 * up, 0, 1) * ss(-.9, .5, noise((H, W), (2, 2.6), 2811)) * (1 - of); return merge(A, .62 * hold, .97 * np.ones((H, W)))


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'brick': ((200, 80, 50), .70), 'roof_sheet': ((90, 90, 110), .85), 'wood': ((160, 110, 60), .50), 'metal': ((40, 40, 40), .55)}


def wet(rd, channel):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); tn = rd('terrain_near')[..., 3] / 255.; f = ndi.gaussian_filter; rb = f(c[..., 0] - c[..., 2], 1.4); lu = f(c @ L, 1.4); solid = np.maximum(ob, om); clean = lambda m: ndi.binary_closing(ndi.binary_opening(np.pad(m, 4, mode='edge'), np.ones((3, 3))), np.ones((3, 3)))[4:-4, 4:-4]
    roof = np.maximum.reduce([poly(p) for _, p, _ in ROOFS]) * ob; strip = solid * (rim(np.maximum(solid, of), 12, 1) > 0) * (Y < 610); sheet = np.maximum(roof, strip * clean(rb < 40)); plinth = solid * (Y > 728) * clean((rb < 46) & (lu > 88)); grey = np.maximum(solid * clean((rb < 34) & (lu < 105)), om * (rb < 60) * poly([(340, 451), (409, 470), (440, 470), (704, 543), (704, 553), (585, 560), (340, 520)])); k = tops()
    wood = of * (1 - tn) * np.maximum.reduce([poly([(x0, y - 1), (x1, y - 1), (x1, y + 40), (x0, y + 40)]) for ((x0, y), (x1, _)), _ in PLANTERS]); walls = channel * ss(6, 26, f(c[..., 0] - c[..., 2], .8))
    M = dict(brick=np.maximum(solid, walls), stone=plinth, metal=np.maximum(np.maximum(grey, of * (1 - tn)) * (1 - plinth), 0), roof_sheet=sheet, wood=wood, paving=tn * (1 - channel)); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for n, m in M.items(): m = np.clip(m, 0, 1); col, w = TYPES[n]; o[m > .5] = col; a = a * (1 - m) + w * m
    dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; dry = np.maximum(dry, poly([(341, 520), (568, 556), (568, 775), (341, 782)]) * om); pool = channel * (1 - np.clip(walls, 0, 1)); a *= al * (1 - (dry > .1)) * (1 - pool) * (1 - .8 * np.clip(f(poly(CANOPY), (3, 9)) * 1.1, 0, 1)); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['brick'][0]
    return np.dstack([o, a * 255]), {n: int((np.all(o == TYPES[n][0], axis=2) & (a > 0)).sum()) for n in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--water', type=Path, required=True); ap.add_argument('--channel', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); m = lambda p: np.asarray(Image.open(p).convert('L')) / 255.
    wm, ch = (m(a.water) > .5) * 1., m(a.channel); sb, sf = paint(back(rd)), paint(front(rd, ch, wm)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ch); w[wm > 0] = 0; save(w, o / 'wetness_mask.png'); save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    g = rd('windows_mask')[..., 3] > 127; al = rd('base_reference')[..., 3]; sn = np.maximum(sb[..., 3], sf[..., 3]); tn = rd('terrain_near')[..., 3]
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_on_water_px': int(((sn > 0) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'water_outside_terrain_near_px': int(((wm > 0) & (tn == 0)).sum()), 'snow_over_3px_above_base_px': int(((sn > 25) & (ndi.maximum_filter(al, (7, 7)) == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 2) & (al == 0)).sum())}}))
