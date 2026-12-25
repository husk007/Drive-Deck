#!/usr/bin/env python3
"""Bialystok, Branicki Palace SURFACE: wetness_mask, snow_cover_back, snow_cover_front, water_mask (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, crowns_<season>_back, BASE main, snow_cover_back, BASE front, ground_<season>, snow_cover_front. Snow lies on the tops of the clipped box, its upright faces stay green.
The basin carries no snow and no ice: its water has its own mask. The paving class marks only the puddles in the gravel, because gravel itself does not mirror.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_bialystok_light import ARCHES, PEDIMENT
from export_bialystok_plants import BASIN, mulch
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim
from repair_bialystok_base_v2 import CONE_L, CONE_R, STAT_L, STAT_R, build as v2, lawn_mask
from repair_bialystok_base_v3 import DRUMS, ROOF

G = Ground(540., 2.2, 1400.)
CONES = [CONE_L, CONE_R, [(473, 626), (478, 604), (508, 518), (538, 604), (544, 626)], [(1047, 601), (1050, 588), (1074, 520), (1098, 588), (1102, 601)]]
STATUES = [STAT_L, STAT_R, [(420, 611), (420, 515), (455, 515), (455, 611)], [(689, 605), (689, 522), (716, 522), (716, 605)], [(1235, 607), (1235, 515), (1267, 515), (1267, 607)]]
hood = lambda x0, x1, y, r: ([(x0, y), (x0 + .28 * (x1 - x0), y - .3 * r), ((x0 + x1) / 2, y - r), (x1 - .28 * (x1 - x0), y - .3 * r), (x1, y)], 1.7, .5)
row = lambda y, t, u, *xs: [([(a, y), (b, y)], t, u) for a, b in zip(xs[::2], xs[1::2])]
LEDGES = [*row(342.4, 2.6, .6, 526.5, 688), *row(348.2, 2.4, .6, 690, 779), *row(348.3, 2.4, .6, 933, 1022), *row(345.6, 2.6, .6, 1024, 1176),                                       # balustrades
          *row(360.2, 2., .6, 523, 690), *row(364.6, 1.8, .5, 693, 778), *row(365.6, 1.8, .5, 934, 1017), *row(361.8, 2., .6, 1019, 1178.5), ([(774.5, 350.4), (856.6, 304.4), (937, 350.6)], 2.6, .7), *row(355.2, 1.4, .4, 781, 932),
          *row(489.4, 1.8, .5, 523.5, 690), *row(490.3, 1.6, .5, 692, 778), *row(490.3, 1.6, .5, 934, 1018), *row(489.8, 1.8, .5, 1020, 1178), *row(470.8, 1.5, .4, 787, 925),
          *[hood(a, b, y, r) for a, b, y, r in [(563, 598, 433, 5), (618, 652, 433, 5), (688.5, 721, 436, 5), (734.5, 768, 436, 5), (795, 828, 429, 5), (837, 873.5, 429, 8.5), (884, 916, 429.6, 5.5), (941, 973.5, 436.8, 5.5), (988, 1019, 436.8, 5.5), (1053, 1085.5, 435, 5.5), (1106, 1139.5, 435, 5.5)]],
          *row(410.8, 1.4, .3, 566.7, 594.5, 621.5, 649), *row(414.8, 1.4, .3, 692, 717.6, 737.6, 764), *row(406.3, 1.4, .3, 798.5, 825.5, 841.8, 869, 886.7, 912.8), *row(415.6, 1.4, .3, 944.7, 970, 991, 1016), *row(412.9, 1.4, .3, 1056.7, 1082, 1109.5, 1135.6),
          *row(557.8, 1.4, .3, 566.7, 594.5, 621.5, 649, 692, 717.6, 737.6, 764, 944.5, 970, 990.5, 1017, 1056, 1082, 1109, 1135.6), *row(478.6, 2.4, .6, 388.6, 523.5, 1178.5, 1329.5), *row(494.2, 1.6, .5, 389, 523, 1179, 1329), *row(325.4, 1.6, .5, 614, 677, 1021, 1084)]
MIR = lambda p: [(2408 - x, y) for x, y in p][::-1]
RIMS = [([(1082, 675.6), (1326, 675.6)], 3.0, 2.2), ([(1326, 675.6), (1444, 667.4), (1478, 665.2)], 2.9, 2.0), (MIR([(1326, 675.6), (1444, 667.4), (1478, 665.2)]), 2.9, 2.0), ([(1479, 665), (1500, 653.5), (1521, 642.4)], 2.4, 1.6), (MIR([(1479, 665), (1500, 653.5), (1521, 642.4)]), 2.4, 1.6), ([(1012, 631), (1396, 631)], 2., 1.2), ([(1396, 631.4), (1458, 635), (1519, 641.4)], 2., 1.2), (MIR([(1396, 631.4), (1458, 635), (1519, 641.4)]), 2., 1.2)]
PATHS = [([(860, 582), (840, 640), (800, 760)], 1.5), ([(250, 640), (820, 636)], 1.1), ([(820, 745), (1300, 752), (1640, 750)], 1.0), ([(1370, 780), (1672, 930)], .8)]
PUDDLES = [(812, 628, 46, 4.6), (640, 644, 58, 4.4), (330, 652, 44, 4.0), (1010, 756, 74, 6.4), (1420, 752, 62, 6.0), (772, 700, 26, 5.2), (1632, 668, 26, 5.4), (1500, 846, 26, 7.5), (1010, 612, 50, 3.0), (90, 640, 40, 3.6)]

# upright faces of the clipped box, measured on 3-3.6x crops; whatever is box and not a face is its top
FACES = [[(0, 668), (95, 668), (60, 680), (0, 686)], [(196, 671), (480, 671), (575, 672), (605, 676), (705, 678), (705, 697), (645, 693), (610, 691), (575, 687), (480, 688), (200, 687)], [(35, 682), (130, 681), (158, 690), (140, 694), (100, 694)], [(28, 699), (125, 699), (110, 703), (40, 707)],
         [(0, 716), (80, 712), (130, 706), (200, 702), (340, 702), (420, 704), (560, 708), (600, 707), (612, 702), (613, 722), (605, 729), (560, 728), (420, 722), (230, 722), (140, 727), (100, 739), (0, 742)], [(0, 768), (60, 763), (120, 755), (160, 740), (160, 760), (110, 775), (60, 786), (0, 794)],
         [(274, 737), (300, 740), (400, 741), (490, 743), (440, 748), (400, 756), (354, 757), (335, 749), (295, 747)], [(560, 749), (700, 748), (780, 752), (850, 756), (900, 761), (960, 768), (1000, 773), (1050, 779), (1095, 784), (1115, 793), (1160, 788), (1270, 786), (1300, 795), (1350, 826), (1400, 851), (1432, 880), (1374, 880), (1338, 856), (1290, 824), (1260, 817), (1160, 818), (1130, 819), (1100, 808), (1050, 797), (1000, 788), (960, 780), (900, 772), (840, 766), (780, 761), (700, 755), (560, 752)],
         [(290, 800), (296, 789), (312, 781), (340, 775), (380, 770), (400, 767), (450, 762), (500, 761), (600, 761), (680, 764), (730, 768), (780, 773), (860, 780), (905, 786), (950, 793), (985, 800), (1010, 807), (1045, 818), (1095, 837), (1150, 850), (1175, 862), (1178, 881), (1122, 881), (1085, 862), (1030, 845), (1000, 840), (960, 827), (905, 817), (840, 805), (780, 799), (740, 795), (690, 788), (600, 785), (500, 784), (440, 787), (390, 793), (340, 800), (298, 812)],
         [(217, 812), (240, 820), (290, 828), (340, 827), (380, 824), (400, 816), (400, 840), (385, 850), (350, 853), (290, 849), (240, 843), (222, 836), (216, 826)], [(112, 800), (122, 790), (160, 780), (210, 768), (260, 758), (330, 752), (350, 754), (320, 765), (290, 773), (245, 786), (215, 792), (180, 798), (150, 806), (124, 818)],
         [(50, 818), (60, 825), (90, 835), (140, 845), (190, 856), (240, 862), (300, 866), (400, 870), (440, 868), (500, 867), (540, 862), (580, 857), (610, 848), (632, 838), (640, 828), (640, 855), (630, 866), (600, 882), (560, 891), (500, 899), (440, 902), (400, 904), (300, 901), (240, 896), (190, 886), (140, 878), (90, 862), (60, 853), (50, 845)],
         [(0, 921), (40, 905), (80, 892), (105, 880), (112, 876), (112, 915), (90, 925), (60, 938), (45, 941), (0, 941)], [(685, 901), (800, 901), (1280, 899), (1440, 898), (1528, 896), (1530, 935), (1520, 941), (702, 941), (692, 915)], [(574, 893), (580, 900), (597, 941), (573, 941)],
         [(1369, 775), (1385, 780), (1410, 790), (1440, 805), (1500, 828), (1540, 843), (1600, 865), (1672, 893), (1672, 930), (1600, 898), (1540, 873), (1500, 855), (1440, 825), (1400, 812), (1370, 796)], [(1450, 780), (1560, 781), (1672, 780), (1672, 804), (1510, 805), (1480, 795)], [(668, 736), (710, 731), (752, 725), (752, 741), (690, 741), (668, 741)]]


def garden(rd):
    """Material zones of the garden plane; every pixel has one owner."""
    near = rd('terrain_near'); c = near[..., :3]; tn = near[..., 3] / 255.; g = lambda v, s=1.2: ndi.gaussian_filter(v, s); water = (v2()[2] > .5) * tn; cones = np.maximum.reduce([poly(p) for p in CONES]) * tn; stat = np.maximum.reduce([poly(p) for p in STATUES]) * tn; stat = stat * (1 - cones); basin = poly(BASIN) * tn * (1 - water)
    turf = lawn_mask(0, .8) * tn * (1 - np.maximum.reduce([poly(BASIN), stat, cones])); own = np.maximum.reduce([water, cones, stat, basin, turf]); bed = mulch(near) * (1 - own); r, gr, b = (g(c[..., i]) for i in range(3)); lu = g(c @ L)
    box = ((gr > r - 1) | (lu < 62) | (gr - b > 34)) & (tn > .5) & (own < .5) & (bed < .5) & (lu < 150); box = ndi.binary_closing(np.pad(box, 9, mode='edge'), np.ones((5, 7)))[9:-9, 9:-9]; box = ndi.binary_opening(np.pad(box, 9, mode='edge'), np.ones((3, 5)))[9:-9, 9:-9] & (own < .5) & (bed < .5) & (tn > .5); lab, _ = ndi.label(box); sz = np.bincount(lab.ravel()); sz[0] = 0; box = np.isin(lab, np.flatnonzero(sz > 260))
    yy, xx = Y + .9 * noise((H, W), (1.0, 2.2), 9921), X + .8 * noise((H, W), 1.4, 9922); face = np.maximum.reduce([poly(p) for p in FACES]); face = ndi.map_coordinates(face, [yy, xx], order=1, mode='nearest') * (own < .5) * tn; bed = bed * (face < .5); box = box | (face > .5); top = box * (1 - face)      # leafy, not ruled edge
    gravel = np.clip(tn - np.maximum.reduce([own, bed * 1., box * 1.]), 0, 1) * (tn > .5); return dict(water=water, cones=cones, statues=stat, basin=basin, turf=turf, bed=bed * 1., box=box * 1., top=top, face=face, gravel=gravel, tn=tn)


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; hp = lu - ndi.gaussian_filter(lu, (3, 3)); lip = ndi.grey_dilation(om, (3, 1))
    drum = np.maximum(poly(DRUMS[0]), poly(DRUMS[1])); ped = np.maximum.reduce([poly(p) for p in PEDIMENT]); lim = np.interp(X, [560, 690, 691, 1020, 1021, 1150], [341.5, 341.5, 347.5, 347.5, 344.5, 344.5]); slope = poly(ROOF) * (1 - drum) * (1 - ped) * ss(1, -1, Y - lim) * om; bright = ss(150, 170, ndi.gaussian_filter(lu, .8)); wind = noise((H, W), (6, 20), 9801)
    A = merge(A, slope * (1 - bright) * np.clip(.96 - .16 * ss(-6, -22, hp) - .30 * ss(1.1, 2.4, wind), 0, 1), .94 + .003 * np.clip(hp, -18, 8) + .015 * wind)
    for cx, y0 in ((645, 291), (1052.5, 294)):                                 # snow holds on the flatter crown of each cupola and thins out on its steep side
        u = (X - cx) / 27.; m = om * (np.hypot(u, (Y - y0 - 26) / 27) < 1.02) * (Y > y0) * (Y < y0 + 28); A = merge(A, ndi.gaussian_filter(m * 1., .5) * om * ss(.62, .20, (Y - y0) / 27 + .32 * u ** 2 + .07 * noise((H, W), (1.4, 2.4), 9803)) * .95, .97 - .12 * ss(-.2, .9, u) + .003 * np.clip(hp, -16, 8))
    r = rim(om, 3, 2) * (Y < 478) * (Y > 246); A = merge(A, np.clip(1.25 * ndi.gaussian_filter(r, .4), 0, 1) * om * .93, .97 * one)
    for i, (p, t, u) in enumerate(LEDGES): a, s = ledge(p, t, u, 9810 + i); A = merge(A, a * lip * .96, s)
    hw = ndi.gaussian_filter(rim(np.maximum(ob, (Y > 565) * 1.) * (Y < 575), 7, 1), .6) * ob; A = merge(A, np.clip(hw * 1.2, 0, 1) * .95, .96 + .02 * wind); cl, cs = clumps(np.dstack([base[..., :3], ob * 255]), .5, 1.6, 2.); A = merge(A, cl * .45 * ss(585, 548, Y), cs)
    dry = np.maximum.reduce([poly(p) for p in ARCHES]); return A[0] * (1 - glass) * (1 - of) * (1 - dry), A[1]


def front(rd, z):
    base = rd('base_reference'); lu = base[..., :3] @ L; hp = lu - ndi.gaussian_filter(lu, (1.6, 4)); one = np.ones((H, W)); rel = G.relief(9900, ((3.0, .055), (1.2, .035), (.45, .02))); near = ss(585, 640, Y); depth = ss(620, 760, Y)
    walk = np.maximum.reduce([G.track(p, h) for p, h in PATHS]) * z['gravel'] * ss(100, 128, ndi.gaussian_filter(lu, 2.)); prints = ss(-.2, 1., G.field(.7, 9903) + .5 * G.field(1.4, 9904)); thin = ss(.9, 2.2, G.field(4.5, 9905) + .7 * G.field(1.6, 9906))
    c = base[..., :3]; tuft = z['basin'] * ss(8, 18, ndi.gaussian_filter(c[..., 1] - c[..., 2], .8)) * ss(-4, 2, ndi.gaussian_filter(c[..., 1] - c[..., 0], .8)); flat = np.maximum.reduce([z['gravel'], z['turf'], z['bed'], tuft]); grain = ss(4, 15, abs(hp)) * depth * ss(80, 110, ndi.gaussian_filter(lu, 2.)); cov = .975 - walk * (.22 + .34 * prints) - thin * (.16 + .25 * grain) - z['turf'] * .10 * ss(.2, 1.4, noise((H, W), (1.4, 1.1), 9907)) - z['bed'] * .16 * ss(.3, 1.6, noise((H, W), (1.2, 4), 9908)); far = (Y < 616) * (1 - np.maximum(z['turf'], 0))
    cov = np.where(far, cov - .55 * ss(118, 60, ndi.gaussian_filter(lu, .5)), cov); foot = ndi.gaussian_filter(np.clip(np.roll(z['box'], 5, 0) - z['box'], 0, 1), 1.6) + .75 * ndi.gaussian_filter(np.clip(np.roll(z['box'], -3, 0) - z['box'], 0, 1), 1.1); A = merge((np.zeros((H, W)), one), flat * cov.clip(0, 1), .93 + .10 * rel * near - walk * (.05 + .10 * prints) - .16 * foot)
    # far parterre is a stack of thin hedges: snow on every light stripe, dark faces between them
    A = merge(A, z['box'] * (Y < 616) * ss(-3, 5, lu - ndi.gaussian_filter(lu, (2.2, 7))) * .88, .95 * one); lump = noise((H, W), (1.3, 2.6), 9910); A = merge(A, z['top'] * (Y >= 616) * np.clip(.95 - .22 * ss(.9, 2., lump), 0, 1), .955 + .035 * lump * depth + .0022 * np.clip(hp, -14, 8))
    faces = np.dstack([base[..., :3], z['face'] * (Y >= 616) * 255]); a, s = clumps(faces, .9, 2.2, 2.4); A = merge(A, a * .34, s); a, s = clumps(np.dstack([base[..., :3], z['cones'] * 255]), .15, 1.3, 2.2); A = merge(A, a * .78 * (1 - .25 * ss(570, 626, Y)), s); r = rim(z['cones'], 4, 1); A = merge(A, np.clip(1.2 * ndi.gaussian_filter(r, .6), 0, 1) * z['cones'] * .38 * ss(-.6, .9, noise((H, W), 2.4, 9925)), .97 * one)
    st = z['statues']
    for p in STATUES:                                                          # up-facing edges of each statue and its pedestal
        m = poly(p) * z['tn']; box = p in STATUES[2:]; light = ss(120, 150, ndi.gaussian_filter(lu, .8)) if box else 1; m = m * light; k = 3 if not box else 2; q = ndi.grey_closing(np.pad(m, 4), (3, 3))[4:-4, 4:-4]; r = rim(q, k, 2) * m; A = merge(A, np.clip(1.25 * ndi.gaussian_filter(r, .45), 0, 1) * m * .95, .975 * one)
    for x0, x1, y, t in ((198, 263, 592, 2.6), (198, 265, 648, 2.2), (1433, 1479, 578, 2.2), (1435, 1477, 616, 1.6), (424, 450, 570.5, 1.6), (691, 714, 565.5, 1.4), (1238, 1264, 567, 1.6)): a, s = ledge([(x0, y), (x1, y)], t, .8, int(9950 + x0)); A = merge(A, a * np.maximum(st, ndi.grey_dilation(st, (5, 1))) * .95, s)
    for i, (p, t, u) in enumerate(RIMS): a, s = ledge(p, t, u, 9930 + i); A = merge(A, a * .96, s)
    return A[0] * (1 - z['water']) * z['tn'], A[1]


TYPES = {'plaster': ((220, 205, 150), .50), 'stone': ((90, 160, 220), .60), 'roof_sheet': ((90, 90, 110), .85), 'gravel': ((200, 180, 140), .70), 'turf': ((60, 170, 60), .45), 'foliage': ((40, 110, 60), .45), 'soil': ((120, 80, 40), .80), 'paving': ((0, 120, 255), .95)}


def wet(rd, z):
    base = rd('base_reference'); al = base[..., 3] / 255.; lu = base[..., :3] @ L; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); glass = rd('windows_mask')[..., 3] / 255.; drum = np.maximum(poly(DRUMS[0]), poly(DRUMS[1])); ped = np.maximum.reduce([poly(p) for p in PEDIMENT]); lim = np.interp(X, [560, 690, 691, 1020, 1021, 1150], [342, 342, 348, 348, 345, 345])
    roof = np.maximum(poly(ROOF) * (1 - ped) * (Y < lim), drum * (Y < 345)) * om; stone = om * np.maximum.reduce([(Y < lim) * (1 - roof), (Y > 566) * 1., (Y > 476) * (Y < 494) * ((X < 523) | (X > 1179))]); pud = np.zeros((H, W))
    for i, (x, y, a, b) in enumerate(PUDDLES): e = np.hypot((X - x) / a, (Y - y) / b) + .16 * noise((H, W), (2.2, 13), 9960 + i); pud = np.maximum(pud, ss(1.02, .92, e))
    pud = (pud * z['gravel'] > .5) * 1.; o, a = np.zeros((H, W, 3)), np.zeros((H, W)); dry = np.maximum(glass, np.maximum.reduce([poly(p) for p in ARCHES]) * om)
    for k, m in [('plaster', om), ('stone', stone), ('roof_sheet', roof), ('foliage', ob), ('gravel', z['gravel']), ('soil', z['bed']), ('foliage', np.maximum(z['box'], z['cones'])), ('turf', z['turf']), ('stone', np.maximum(z['basin'], z['statues'])), ('paving', pud)]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry) * (1 - z['water']); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/bialystok-palac-branickich')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open((o if (o / f'{n}.png').exists() else a.scene) / f'{n}.png').convert('RGBA')).astype(float)
    z = garden(rd); sb, sf = paint(back(rd)), paint(front(rd, z)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, z); save(w, o / 'wetness_mask.png'); wm = (z['water'] > .5) * 1.; save(np.dstack([np.full((H, W, 3), 255.) * wm[..., None], wm * 255]), o / 'water_mask.png')
    al = rd('base_reference')[..., 3]; g = rd('windows_mask')[..., 3]; S = np.maximum(sb[..., 3], sf[..., 3]); up = ndi.grey_dilation(al, footprint=np.r_[np.zeros((5, 1)), np.ones((6, 1))][::-1] > 0)
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((S > 25) & (g > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (g > 250)).sum()), 'snow_on_water_px': int(((S > 0) & (wm > 0)).sum()), 'wetness_on_water_px': int(((w[..., 3] > 0) & (wm > 0)).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (al == 0)).sum())}}))
