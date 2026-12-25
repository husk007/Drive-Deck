#!/usr/bin/env python3
"""Czestochowa, Jasna Gora SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, crowns_<season>_back, BASE main, snow_cover_back, BASE front (square, bed), ground_<season>, snow_cover_front. snow_cover_back holds the snow on roofs, cornices, statues, wall caps,
the courtyard seen through the arch and the boughs behind the wall. Panes stay free of snow. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_czestochowa_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim

G = Ground(775., 1.7, 1400.)
FOOT = np.interp(X, *R.FOOT); g = ndi.gaussian_filter
z1, z2, z3, z5 = (lambda ox, oy, k: lambda *p: [(ox + a / k, oy + b / k) for a, b in p])(740, 520, 4), (lambda *p: [(1080 + a / 3, 550 + b / 3) for a, b in p]), (lambda *p: [(370 + a / 4, 570 + b / 4) for a, b in p]), (lambda *p: [(a / 4, 580 + b / 4) for a, b in p])
ROOFS = [(z1((70, 130), (240, 140), (270, 145), (320, 180), (355, 180), (355, 160), (900, 208), (930, 235), (985, 245), (1225, 316), (820, 288), (75, 232)), .90), (z1((75, 237), (820, 293), (1225, 322), (1265, 400), (1325, 460), (880, 428), (75, 383)), .46), (z1((1240, 360), (1290, 360), (1325, 378), (1350, 370), (1565, 378), (1600, 400), (1715, 480), (1330, 466)), .90), (z1((1330, 472), (1720, 487), (1835, 552), (1310, 535)), .55),
         (z2((495, 258), (780, 270), (1020, 280), (1035, 350), (1090, 422), (720, 412), (330, 408), (360, 330)), .88), (z2((1040, 270), (1080, 258), (1185, 262), (1330, 346), (1030, 350)), .85), (z2((1035, 354), (1330, 352), (1390, 414), (1090, 410)), .50), (z1((235, 716), (640, 716), (660, 744), (235, 744)), .93), (z5((258, 385), (758, 385), (760, 414), (252, 412)), .93), (z1((810, 752), (946, 796), (930, 806), (810, 804)), .85),
         (z3((105, 485), (175, 485), (190, 578), (105, 582)), .85), (z3((745, 492), (845, 492), (845, 588), (735, 588)), .85), (z3((355, 665), (400, 625), (520, 618), (560, 655), (465, 700)), .75)]
# ledges: top edge, depth
COURSES = [([(211, 503), (237, 498.5), (263, 494.5), (363, 501)], 2.6), ([(366, 505), (392, 508)], 2.0), ([(618, 513), (646, 510)], 2.0), ([(647, 508.5), (763, 513.5), (784, 518.5)], 2.6), ([(254, 461.5), (263, 458.5), (347, 460.5)], 2.4), ([(657, 477.5), (672, 470.5), (740, 475), (745, 478.5)], 2.4), ([(278, 449), (333, 448.5)], 2.0), ([(673, 460), (722, 460)], 2.0), ([(442, 341), (500, 343), (565, 347)], 2.6), ([(459, 330), (549, 333)], 1.6),
           (z1((62, 611), (275, 615)), 2.6), (z1((576, 665), (632, 650)), 2.2), (z1((797, 638), (846, 652)), 2.2), (z1((1617, 728), (1668, 708)), 2.2), (z1((1838, 700), (1893, 718)), 2.2), (z1((808, 818), (1712, 822)), 2.6), (z1((68, 1106), (262, 1106)), 1.8), (z1((264, 1102), (650, 1102)), 1.8), (z1((652, 1102), (846, 1102)), 1.8), (z1((848, 1100), (1702, 1094)), 1.8), (z1((880, 1056), (1632, 1056)), 1.6), (z1((1702, 1094), (1846, 1094)), 1.6),
           (z5((25, 296), (90, 285)), 2.2), (z5((272, 292), (322, 327)), 2.0), (z5((722, 308), (768, 296)), 2.2), (z5((915, 296), (958, 314)), 2.0), (z5((38, 880), (72, 870), (250, 870), (284, 882)), 1.8), (z5((286, 874), (732, 874)), 1.8), (z5((734, 882), (765, 870), (922, 870), (958, 880)), 1.8), (z5((0, 890), (40, 890)), 1.6), (z5((0, 402), (74, 406)), 2.0),
           (z5((1005, 900), (1050, 885), (1395, 885), (1416, 900)), 1.8), ([(652.5, 801), (662, 796), (741, 796), (748, 801)], 1.8), (z5((1435, 376), (1552, 378)), 1.8), (z3((962, 427), (1110, 425)), 1.8), (z2((340, 795), (1776, 822)), 2.6),
           ([(1150, 401.5), (1217, 404)], 1.3), ([(1105, 431), (1148, 416.5), (1224, 419)], 1.6), ([(1104, 473), (1148, 461.5), (1222, 464)], 1.6), ([(1142.5, 607), (1233, 610.5)], 1.5), ([(1133, 207), (1156, 198.5), (1186, 199.5)], 1.8), ([(1142, 154), (1156, 149), (1174, 150)], 1.6), ([(1108, 350), (1150, 333), (1216, 336)], 1.8),
           (z3((165, 487), (755, 490)), 1.4), (z3((365, 372), (468, 330), (566, 372)), 1.4), (z3((240, 480), (400, 402)), 1.4), (z3((540, 402), (700, 484)), 1.4), (z3((280, 725), (330, 725)), 1.0), (z3((605, 725), (650, 725)), 1.0)]
COURSES += [([(a, y), (b, y)], 1.7) for a, b in ((261, 301), (307.5, 346.5)) for y in (604.5, 652.8, 700.2, 748)] + [([(a, y), (b, y)], 1.7) for a, b in ((660, 699), (705, 740.5)) for y in (609.6, 654.6, 700, 746.2)]
COURSES += [(z1((a, y), (b, y)), 1.3) for a, b, y in ((377, 495, 562), (888, 1000, 762), (1132, 1242, 768), (1396, 1500, 778))]
PATHS = [([(497, 852), (480, 880), (420, 965)], 1.5), ([(-5, 884), (500, 890), (1000, 882), (1680, 926)], 1.0), ([(560, 853), (700, 872), (1010, 960)], .7)]
KERB = [(1074, 853), (1672, 886), (1672, 908.5), (1074, 865)]


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); al = np.maximum.reduce([ob, om, of]); _, own, zz = R.build(); mono = ob
    patch = noise((H, W), (7, 16), 9901); fine = noise((H, W), (1.2, 2.4), 9902)
    for n, (p, k) in enumerate(ROOFS):
        m = poly(p); on = ob if n not in (7, 8) else om; cov = k + (1 - k) * .30 * np.clip(patch, -1.5, 1) - (.26 if k > .8 else .55) * ss(-3, -14, hp) - (0 if k > .8 else .30) * ss(-.2, 1.4, patch + .5 * fine); A = merge(A, m * on * np.clip(cov, 0, .97), .92 + .006 * np.clip(hp, -10, 8) + .02 * patch)
    court = ob * zz['hole'] * ss(799, 804, Y) * ((X > 397) & (lu < 215)); tr = np.exp(-((X - 487) / (6 + .55 * (Y - 795))) ** 2); A = merge(A, court * poly([(396, 852), (397, 812), (452, 811), (460, 802), (517, 802), (522, 811), (590, 812), (612, 852)]) * (.92 - .45 * tr - .10 * ss(-2, -10, hp)), .90 + .03 * patch)
    lip = np.maximum(ndi.grey_dilation(np.maximum(om, ob), (5, 1)), 0)
    for n, (p, t) in enumerate(COURSES): a, s = ledge(p, 1.35 * t, .5, 9920 + n); A = merge(A, a * lip * .95, s)
    r = rim(ndi.grey_opening(al, (1, 2)), 2) * (Y < 700); r = np.maximum(r, rim(om * (1 - zz['bars']), 2) * (Y < 706) * ~zz['hole']); r = r * ~((X > 380) & (X < 610) & (Y > 595) & (om > 0)); A = merge(A, np.clip(1.25 * g(r, .45), 0, 1) * al * ss(-1.7, -.6, fine) * .92, .96 * one)
    st = om * zz['gate'] * (Y < 455) * ((Y < 332) | (abs(X - 314) < 32) | (abs(X - 696) < 30)); up = np.clip(lu - np.roll(lu, 2, 0), 0, 60) / 34.; A = merge(A, st * np.clip(g(up, .5) - .45, 0, 1) * .70, .96 * one)      # folds and shoulders of the figures
    bars = zz['bars'].astype(float); A = merge(A, bars * np.clip(rim(bars, 2), 0, 1) * ((abs(Y - 797) < 3) * 1. + (Y < 745)) * .55, .96 * one); tb = boughs(rd('trunks_back'), 9950)[0]; A = merge(A, tb * (1 - om) * .85, .95 * one); twig = rd('trunks_back')[..., 3] / 255. * (1 - om)
    cover = twig * (tb < .04) * (Y < 806); S = A[0] * (1 - np.minimum(1.5 * glass, 1)) * (1 - of) * (1 - .9 * cover); return S, A[1]


def front(rd):
    near = rd('terrain_near')[..., 3] / 255.; lu = rd('base_reference')[..., :3] @ L; hp = lu - g(lu, (2.0, 7)); depth = ss(858, 905, Y); rel = G.relief(9960, ((3.6, .055), (1.4, .035), (.6, .020))); A = np.zeros((H, W)), np.ones((H, W)); d = Y - FOOT; bed = near * poly([(1090, 852), (1107, 846), (1190, 834), (1313, 835), (1447, 843), (1672, 851), (1672, 885), (1074, 852)])
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.85, .7, .5))]) * (1 - bed); prints = ss(-.2, 1., G.field(.7, 9963) + .5 * G.field(1.4, 9964)); thin = ss(.7, 2.1, G.field(5., 9965) + .7 * G.field(1.7, 9966)) * (1 - bed); joint = ss(-3, -15, hp) * depth * (1 - bed)
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint; edge = ss(-.5, 3, d + 1.0 * noise((H, W), (1, 9), 9967)); A = merge(A, near * (.62 + .38 * edge) * cover.clip(0, 1) * (1 - .88 * poly(KERB)), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) * (1 - bed) - .03 * thin)
    ev = rd('ground_winter'); a = ev[..., 3] / 255. * ((ev[..., :3] @ L) > 20); c, s = clumps(ev, -.55, .75); top = np.clip(1.4 * g(rim(ev[..., 3] / 255., 3), .8), 0, 1); hold = np.clip(.92 * c + top * a, 0, .95) * ss(-1.9, -.6, noise((H, W), (4, 9), 9970)); A = A[0] * (1 - ev[..., 3] / 255.), A[1]; return merge(A, hold, s)


TYPES = {'paving': ((0, 120, 255), .85), 'grass': ((60, 170, 60), .55), 'stone': ((90, 160, 220), .60), 'plaster': ((220, 205, 150), .55), 'metal': ((40, 40, 40), .55)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); near = rd('terrain_near')[..., 3] / 255.; dry = rd('windows_mask')[..., 3] / 255.; _, own, zz = R.build(); roof = np.maximum.reduce([poly(p) for p, _ in ROOFS]) * np.maximum(ob, om); copper = zz['tower'] * ob * (Y < 337); court = ob * zz['hole'] * poly([(396, 852), (397, 812), (452, 811), (460, 802), (517, 802), (522, 811), (590, 812), (612, 852)])
    kerb = near * poly([(1074, 850), (1672, 882), (1672, 908.5), (1074, 865)]); bed = near * poly([(1090, 852), (1107, 846), (1190, 834), (1313, 835), (1447, 843), (1672, 851), (1672, 883), (1074, 851)]); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('plaster', ob), ('stone', om), ('metal', np.maximum(roof, copper)), ('metal', zz['bars'] * om), ('paving', np.maximum(near, court)), ('grass', bed), ('stone', kerb)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/czestochowa-jasna-gora')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    sb, sf = paint(back(rd)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); gl = rd('windows_mask')[..., 3] > 127; al = np.maximum.reduce([rd(k)[..., 3] for k in ('base_reference', 'trunks_back', 'ground_winter')]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3] * (rd('trunks_back')[..., 3] == 0), sf[..., 3])
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & gl).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}))
