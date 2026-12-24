#!/usr/bin/env python3
"""Kalisz, Town Hall BASE V2. The generated master had a wrong attic, tower and helm, so the town hall itself is cut out of an openly licensed photograph.

Photos: Pezot, "Kalisz ratusz 2018" and "Kalisz ratusz 2024", CC BY-SA 4.0, https://commons.wikimedia.org/wiki/File:Kalisz_ratusz_2018.jpg and .../File:Kalisz_ratusz_2024.jpg
Changes: sky and surroundings removed (true alpha, also in the lantern and the gallery rail), people, benches, flag, flowers, barriers, trees, parasols and aerials taken out;
hidden walls rebuilt in the plane of each facade from the bays beside them, highlights calmed, scaled to 46 %. Six neighbouring houses (the two outermost used twice, mirrored and tinted) and the church spire come from the same photos, their ground floors are drawn.
Green and pink houses, paving, planters, benches and lamps: our own master of 2026-12-05, bare trees taken out. BASE and everything composed from it is therefore CC BY-SA 4.0.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly
from repair_kielce_base_v2 import sticker

REPO = Path(__file__).resolve().parents[2]
C = REPO / 'assets/wallpapers/candidates'
PHOTO = C / 'kalisz-base-v2-20261224/source-town-hall-pezot-cc-by-sa-4.0-1920.jpg'
TOWN = C / 'kalisz-base-v2-20261224/source-houses-pezot-cc-by-sa-4.0-crop.png'
SRC = C / 'kalisz-ratusz-local-intake-07af6a629b7bdca7/master.png'
S, OX, OY, HZ, N = .46, 360., 32., 821., 1920                        # photo -> frame, horizon
F = lambda x, y: (x * S + OX, y * S + OY)
PY, PX = np.mgrid[0:N, 0:N].astype(np.float32)
A, B = (lambda x, y: (x / 2 + 230, y / 2 + 1000)), (lambda x, y: (x / 2 + 950, y / 2 + 1000))      # enlargements the hidden parts were measured on
HALL = [(250, 1791), (252, 1640), (252, 1632), (255, 1615), (267, 1400), (268, 1395), (258, 1380), (240, 1365), (272, 1355), (273, 1303), (262, 1296.5), (371.5, 1272), (372.5, 1163), (361, 1160), (353, 1151), (392, 1141), (380, 1137), (394, 1134), (394, 1120), (389, 1113.5), (560, 1069), (749.5, 1018), (751, 900), (752.5, 754), (741, 749), (739, 740), (720.5, 732.5), (754, 720), (753, 698), (750.5, 695.5), (757.5, 693), (757.5, 671), (792, 656),
        (792, 571), (790, 564), (774, 551.5), (781, 542), (789, 538), (789.5, 527), (791.5, 520), (789, 512), (793, 507), (795, 503), (796.5, 494), (798.5, 503), (801, 507), (804.5, 511), (802, 518), (804.5, 525), (800.5, 534), (873, 500), (876, 487), (882, 481), (884, 420), (882, 408), (874, 401), (878, 376), (888, 370), (890, 362), (892, 352), (893, 338), (899, 330), (907, 324), (907.5, 315), (912, 308), (911, 270), (907.5, 263), (909, 253), (911.5, 247), (912, 240), (920, 236), (921, 229), (925, 222), (925, 215), (923, 212), (921, 206), (919, 201), (915.5, 196), (915, 189), (919, 182), (924, 176),
        (927.6, 172), (927.6, 122), (926.5, 117), (925, 88), (921.5, 79), (917.5, 70), (915.5, 60), (917, 45), (919.8, 45), (921.5, 56), (925.5, 61), (927.5, 75), (930.8, 83), (930.8, 90), (929.5, 93), (931, 117), (932, 122), (932.4, 172), (936, 176), (941, 182), (944, 189), (943, 196), (940, 202), (938, 206), (936, 210), (934, 216), (934, 223), (937.5, 229), (938.5, 235), (946, 240), (946.5, 247), (950, 254), (949, 264), (946, 271), (945.5, 307), (950, 316), (950, 325), (956, 331), (967, 344), (967.5, 360), (965, 369), (982, 383), (977, 410), (972, 413), (971.5, 483), (1049, 541), (1046.5, 532), (1050, 526), (1049, 522), (1053.5, 519), (1055, 512), (1056.8, 519), (1061.5, 525), (1059.5, 531), (1062, 538), (1059, 548), (1075, 563.5), (1070.5, 575), (1057.5, 583),
        (1057.5, 662), (1088.5, 690), (1088.5, 711), (1098.5, 718), (1096, 721.5), (1094, 733), (1124.5, 755), (1108, 762), (1101, 770), (1095, 773), (1096, 900), (1097.5, 1103), (1127, 1119), (1350, 1070), (1364, 1072), (1392, 1090), (1465, 1127), (1489, 1138.5), (1486.5, 1136), (1502, 1136), (1497, 1149), (1590, 1198), (1700, 1253), (1729, 1268), (1731, 1264), (1742, 1264), (1738, 1271), (1760, 1283), (1802, 1305), (1796.5, 1309), (1796, 1355), (1821, 1368), (1813, 1376), (1803, 1384), (1799, 1398), (1802.5, 1404), (1803, 1415), (1800.5, 1433), (1800.5, 1580), (1807, 1586), (1802, 1592), (1802, 1767), (1367.5, 1795), (985, 1794), (912, 1798)]
RAILS = [[(757, 670), (792, 655), (792, 681), (757, 696)], [(1057.5, 661), (1090, 688), (1090, 713), (1057.5, 692)]]
BAYS = [[(895, 424), (905, 424), (905, 482), (895, 482)], [(920.5, 433), (934.5, 433), (934.5, 466), (920.5, 474)], [(951.5, 427), (959.5, 427), (959.5, 470), (951.5, 470)]]            # sky between the columns of the lantern
LEFT = [(-8, 1336), (12, 1337), (12.5, 1347), (22, 1346), (30, 1344), (45, 1346.5), (45, 1337), (65, 1340), (65.5, 1350), (81, 1352.5), (90, 1354), (104, 1357), (104.5, 1368), (113, 1376), (134.5, 1378), (135.5, 1389), (150, 1391), (196, 1397.5), (197, 1398), (215, 1400), (243, 1400), (256, 1415), (257, 1395), (275, 1393), (275, 1800), (-8, 1800)]
RIGHT = [(1790, 1301), (1833, 1296), (1833.5, 1312), (1932, 1302), (1932, 1800), (1790, 1800)]
SKY_L = [(0, 580), (17, 582), (17, 575), (48, 574), (49, 590), (71, 594), (71, 586), (101, 585), (102, 602), (132, 607), (137, 601), (200, 613), (200, 607), (225, 607), (225, 622), (244, 626), (244, 614), (268, 614), (268, 632), (311, 640), (311, 632), (334, 632), (334, 646), (362, 652), (366, 653), (366, 860), (0, 860)]
SKY_R = [(1342, 697.5), (1371, 695), (1371, 685), (1390, 685), (1390, 692.5), (1460, 684), (1461, 674), (1475, 673), (1482, 671), (1498, 671), (1498, 679), (1534, 675), (1534, 671), (1549, 668), (1549, 657), (1575, 657), (1575, 664), (1600, 663), (1600, 649), (1620, 649), (1621, 657), (1672, 653), (1672, 870), (1342, 870)]
HL = [(x, y - 1.2) for x, y in (F(250, 1791), F(912, 1798), F(985, 1794), F(1367.5, 1795), F(1802, 1767))]
FOOT = [(0, 851.5), (222, 849), (360, 845), (474, 846)] + HL + [(1189.5, 848), (1243, 849), (1342, 851), (1456, 853.5), (1672, 859.5)]                                                   # where street meets the walls
GX = sorted(FOOT); foot = np.interp(np.arange(W), [p[0] for p in GX], [p[1] for p in GX])[None] * np.ones((H, 1))
LAMPS = {'left': [(243, 648), (257, 643), (270, 655), (276, 676), (282, 655), (294, 643), (308, 648), (306, 684), (298, 694), (287, 702), (281, 706), (281, 818), (285, 838), (284, 878), (266, 878), (266, 838), (272, 818), (271, 706), (264, 702), (255, 694), (245, 684)], 'right': [(1436, 612), (1454, 593), (1472, 612), (1476, 640), (1482, 640), (1484, 618), (1500, 599), (1518, 619), (1508, 650), (1498, 662), (1482, 672), (1484, 820), (1488, 848), (1492, 894), (1469, 894), (1473, 848), (1474, 820), (1475, 672), (1448, 660)]}
GLASS = {'left_1': [(246, 661.5), (268, 661.5), (263.5, 681), (251, 681)], 'left_2': [(283.5, 661.5), (305.5, 661.5), (301, 681), (288, 681)], 'right_1': [(1441.5, 617.5), (1467.5, 617.5), (1462.5, 641.5), (1446.5, 641.5)], 'right_2': [(1487.5, 622), (1513, 622), (1508, 646), (1492.5, 646)]}
WALL_LAMPS = {'corner_front': F(*B(722, 1192)), 'corner_side': F(*B(937, 1182))}
ridge = lambda p: np.interp(np.arange(W), *zip(*p))[None] * np.ones((H, 1))


def pp(p, k=4):
    im = Image.new('L', (N * k, N * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in p], fill=255); return np.asarray(im.resize((N, N), Image.BOX), np.float32) / 255


def soft(m, f): return np.clip(cv2.GaussianBlur(m, (0, 0), f) * 2 - 1, 0, 1) if f else m


def hall_clean(p):
    """Everything in front of the walls is taken out at photo scale, plane by plane."""
    c = p.copy(); take = lambda sx, sy, src=None: np.dstack([ndi.map_coordinates((c if src is None else src)[..., i], [sy, sx], order=1, mode='nearest') for i in range(3)])
    def lay(m, sx, sy, f=1.2): nonlocal c; m = soft(m, f)[..., None]; c = c * (1 - m) + take(sx, sy) * m
    rect = lambda q, x0, y0, x1, y1: pp([q(x0, y0), q(x1, y0), q(x1, y1), q(x0, y1)], 2); inp = lambda m, r=3: cv2.inpaint(c.clip(0, 255).astype(np.uint8), (ndi.binary_dilation(m, iterations=1) * 255).astype(np.uint8), r, cv2.INPAINT_TELEA).astype(np.float32)
    g = lum(c)[..., 0]; box = lambda x0, y0, x1, y1: (PX >= x0) & (PX < x1) & (PY >= y0) & (PY < y1)
    # tower: loudspeaker, rods, camera, bolt
    c = inp((box(840, 604, 862, 638) & (g > 70)) | (box(938, 528, 946, 574) & (g > 105)) | (box(933, 602, 950, 616) & (g > 95)) | box(899, 828, 908, 837)); c = inp(box(851, 640, 874, 656) & (g > 90) & (PY < 652 - (PX - 851) * .2))
    # wing towards the square: flag, pole and their shadow, copied from the neighbouring window axis of the same plane
    M = cv2.getPerspectiveTransform(np.float32([B(433, 750), B(600, 735), B(610, 1083), B(425, 1097)]), np.float32([B(140, 795), B(288, 777), B(300, 1106), B(132, 1120)])); q = M @ np.stack([PX.ravel(), PY.ravel(), np.ones(N * N, np.float32)]); hx, hy = (q[0] / q[2]).reshape(N, N).astype(np.float32), (q[1] / q[2]).reshape(N, N).astype(np.float32)
    lay(pp([B(470, 560), B(470, 470), B(566, 385), B(600, 380), B(600, 540)], 2), PX + 66, PY - 66 * .168); lay(pp([B(424, 556), B(612, 524), B(612, 1602), B(424, 1602)], 2), hx, hy); lay(pp([B(600, 1330), B(722, 1300), B(722, 1500), B(612, 1602), B(600, 1602)], 2), hx, hy)
    lay(pp([B(572, 340), B(598, 340), B(598, 420), B(572, 420)], 2), PX + 14, PY - 14 * .165)
    # side wall: bays repeat evenly in 1 / (vanishing point - x)
    xv, yv = 2591.5, 1715.; u = lambda xb: 1e4 / (xv - (xb / 2 + 950)); T = .4412
    def side(m, du, f=1.2): sx = xv - 1e4 / (1e4 / (xv - PX) - du); lay(m, sx, yv + (PY - yv) * (xv - sx) / (xv - PX), f)
    side(pp([B(1424, 1010), B(1582, 1005), B(1582, 1212), B(1424, 1206)], 2), 3 * T); side(pp([B(1576, 985), B(1718, 1000), B(1718, 1220), B(1576, 1214)], 2), u(1640) - u(950))
    side(pp([B(1345, 1190), B(1466, 1202), B(1466, 1600), B(1345, 1600)], 2), 2 * T); side(pp([B(1465, 1202), B(1572, 1210), B(1572, 1600), B(1465, 1600)], 2), 2 * T); side(pp([B(1570, 1206), B(1712, 1222), B(1712, 1600), B(1570, 1600)], 2), u(1640) - u(1207))
    v, uu = (PY - yv) / (xv - PX), 1e4 / (xv - PX); fold = lambda d: np.where(np.abs(d) > .2, -.4 + (np.abs(d) - .2) % .16, d); src = c.copy()
    for ax, lo, hi in ((960, u(1008), u(1110) - .2), (1110, u(1110) - .2, u(1110) + .22), (1207, u(1207) - .222, u(1207) + .222), (1298, u(1298) - .222, u(1298) + .222), (1383, u(1383) - .222, u(1383) + .222), (1460, u(1460) - .222, u(1460) + .222), (1530, u(1530) - .222, u(1640) - .3), (1640, u(1640) - .3, u(1640) + .8)):
        w = (uu >= lo) & (uu < hi) & (v > .0145) & (PY < 1802); q = u(960) + fold(uu - u(ax)); sx = xv - 1e4 / q; c = np.where(w[..., None], take(sx, yv + (PY - yv) * (xv - sx) / (xv - PX), src), c)
    pipe = [(1571, 960), (1580, 960), (1585, 1190), (1585, 1560), (1577, 1560), (1576, 1190)]; c = mix(c, (62, 58, 56), pp([B(*z) for z in pipe]) * .92)
    # front: piers and arches behind the people and flower cones
    hue = c[1700:1722, 385:397].reshape(-1, 3).mean(0); hue = hue / (hue @ [.299, .587, .114])
    def hc(x0, x1, y0, y1, a, b): nonlocal c; t = (PX - 230) * 2; m = soft(rect(A, x0, y0, x1, y1), .8); c = mix(c, lum(take((a + np.abs((t - a) % (2 * (b - a)) - (b - a))) / 2 + 230, PY)) * hue, m)
    def down(x0, x1, y, y1, r=60): t = (PY - 1000) * 2; z = y - r + np.abs((t - y) % (2 * r) - r); lay(rect(A, x0, y, x1, y1), PX, z / 2 + 1000, .8)
    down(462, 509, 1448, 1604); down(738, 798, 1448, 1604, 24); down(998, 1108, 1392, 1604, 12); down(917, 1001, 1470, 1604, 50)
    for x0, x1, a, b in ((198, 304, 306, 330), (504, 584, 584, 604)): hc(x0, x1, 1446, 1604, a, b)
    t = (PX - 230) * 2; lay(rect(A, 868, 1440, 946, 1604), (t - 293) / 2 + 230, PY - 1, .8); hc(794, 874, 1446, 1604, 877, 899); hc(1107, 1284, 1446, 1610, 877, 899); hc(38, 110, 1436, 1475, 104, 160); hc(38, 232, 1474, 1602, 306, 330); hc(38, 100, 1283, 1362, 104, 160)
    # geraniums on the three sills: the panes above repeat, the sill is closed
    for x0, x1, sill, s0, s1 in ((374, 490, 1139, 490, 499), (646, 772, 1112, 773, 783), (944, 1090, 1086, 1091, 1101)):
        t = (PX - 230) * 2; row = c[:, int(s0 / 2 + 230):int(s1 / 2 + 230) + 1].mean(1); m = soft(rect(A, x0 + 6, sill - 8, x1, sill + 34), .6); c = mix(c, np.broadcast_to(row[:, None], c.shape), m)
    for x0, x1, sill, d in ((417, 486, 1146, 46), (688, 767, 1118, 46), (987, 1084, 1092, 50)): lay(rect(A, x0, sill - d, x1, sill), PX, PY - d / 2, .5); lay(rect(A, x0 - 34, sill - 8, x0, sill), PX, PY - 6, .5)
    for x0, x1, sill in ((417, 486, 1146), (688, 767, 1118), (987, 1084, 1092)): z = rect(A, x0 - 40, sill - 10, x1 + 14, sill + 70) * (c.max(2) - c.min(2) > 24); c = mix(c, lum(c) * hue, z)
    return c


def key(p, clean):
    """Alpha of the photo: measured outline; between bars and columns the bright or blue sky opens."""
    a = pp(HALL); g = lum(p)[..., 0]; blue = p[..., 2] - p[..., 0]; sky = np.clip(np.maximum((g - 92) / 60, (blue - 32) / 45), 0, 1); z = np.maximum.reduce([pp(q) for q in RAILS + BAYS]); r = np.maximum(pp(RAILS[0]), pp(RAILS[1])); a = a * (1 - z * np.where(r > .5, sky, np.clip(sky * 1.3, 0, 1)))
    f = np.where((z > 0)[..., None], np.minimum(clean, 62) * [.95, 1., 1.0], clean); return f, a


def to_frame(f, a):
    q = np.dstack([f * a[..., None], a]).astype(np.float32); k = 4; w, h = round(N * S * k), round(N * S * k); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA); o = np.zeros((H * k, W * k, 4), np.float32); x0, y0 = round(OX * k), round(OY * k); n, m = min(h, H * k - y0), min(w, W * k - x0); o[y0:y0 + n, x0:x0 + m] = q[:n, :m]; o = o.reshape(H, k, W, k, 4).mean((1, 3)); return o[..., :3] / np.maximum(o[..., 3:], 1e-3), o[..., 3]


def tone(f):
    """Calm the noon light: highlights compressed so that snow stays brighter than plaster, blocked shadows opened."""
    g = lum(f); f = f + 10 * np.clip(1 - g / 60, 0, 1); k = np.where(g > 150, (150 + (g - 150) * .70) / np.maximum(g, 1), 1); f = f * k; return mix(f, lum(f) * np.array([1.012, 1.0, .972]), np.full((H, W), .25)) * np.array([1.012, .995, .99]).astype(np.float32)


def over(c, al, t, a): n = a + al * (1 - a); return np.where((a > 0)[..., None], (t * a[..., None] + c * (al * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None], c), n


def shops(c, al, x0, x1, top, wall, seed, doors):
    """Plain ground floor of the houses from the photo: fascia, dark panes, doors."""
    h = 848 - top; it = [('r', (x0, top, x1, 849.5), wall), ('r', (x0, top, x1, top + 1.6), np.array(wall) * 1.12), ('r', (x0, top + 1.6, x1, top + 2.4), np.array(wall) * .7), ('r', (x0, 844, x1, 849.5), (118, 112, 106))]
    for a, b, d in doors:
        t = top + (7 if d else 8.5); it += [('r', (a - .9, t - .9, b + .9, 847 if d else 838.5), np.array(wall) * 1.15), ('r', (a, t, b, 847 if d else 837.5), (84, 60, 46) if d else (54, 60, 66)), ('r', (a, t, b, t + 4.5), (58, 64, 70)), ('r', ((a + b) / 2 - .35, t, (a + b) / 2 + .35, 847 if d else 837.5), (150, 142, 130) if not d else (56, 40, 32)), ('r', (a, t + 4.4, b, t + 5.1), (150, 142, 130) if not d else (56, 40, 32))]
    return sticker(c, al, x0, top, x1, 850, it, seed=seed)


def tall(e, z, c, x0, x1, base, flip, tint):
    """Two three-storey houses of the second photo; its ground floor, hidden there by shrubs, comes from the pink house of the master."""
    s = np.asarray(Image.open(TOWN).convert('RGB')).astype(np.float32); o = lambda x, y: (x / 3 - 270, y / 3 + 20); h, w = s.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); k = 4
    def cp(q0, q1, dx, dy, f=1.): nonlocal s; (a, b), (a1, b1) = o(*q0), o(*q1); m = np.clip((np.minimum(np.minimum(xx - a, a1 - xx), np.minimum(yy - b, b1 - yy)) + 1) / f, 0, 1)[..., None]; s = s * (1 - m) + np.dstack([ndi.map_coordinates(s[..., i], [yy + dy / 3, xx + dx / 3], order=1) for i in range(3)]) * m
    cp((1126, 868), (1226, 1096), 262, 13); cp((1222, 868), (1240, 920), 182, 6); cp((1662, 930), (1760, 1056), -150, -4)
    im = Image.new('L', (w * k, h * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in [o(*q) for q in [(1083, 590), (1163, 432), (1362, 449), (1428, 514), (1530, 463), (1700, 530), (1695, 546), (1747, 655), (1747, 1300), (1088, 1300)]]], fill=255); a = np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255; (l, _), (r, fl) = o(1086, 0), o(1748, 1050); mid = o(1505, 0)[0]
    u = (X + .5 - x0) / (x1 - x0); u = 1 - u if flip else u; sx = l + u * (r - l); q = (r - l) / (x1 - x0); top = base - 64; sy = fl + (Y - top) * q; v = np.dstack([ndi.map_coordinates(s[..., i], [sy, sx], order=1) for i in range(3)]); va = ndi.map_coordinates(a, [sy, sx], order=1) * (X >= x0 - .5) * (X < x1)
    sm = lambda a0, a1, b0, b1: np.median(s[int(o(0, b0)[1]):int(o(0, b1)[1]), int(o(a0, 0)[0]):int(o(a1, 0)[0])].reshape(-1, 3), 0); w0, w1 = sm(1320, 1400, 1062, 1085), sm(1580, 1605, 770, 800); second = sx > mid; col = lambda v, tn, m: mix(v, lum(v) * tn, np.clip(1 - (v.max(2) - v.min(2) - 26) / 14, 0, 1) * np.clip((lum(v)[..., 0] - 92) / 20, 0, 1) * np.clip((222 - lum(v)[..., 0]) / 24, .3, 1) * m)
    t0, t1 = tint; v = col(v, t0, .85 * ~second); v = col(v, t1, .9 * second); wall = np.where(second[..., None], lum(w1[None]) * t1, lum(w0[None]) * t0) * .9; d = (x1 - X if not flip else X - x0); t = (d + 18) % 212; t = np.where(t > 106, 212 - t, t); gx, gy = 1344 + t, 851.5 + (Y - base) * 1.0; f = np.dstack([ndi.map_coordinates(c[..., i], [gy, gx], order=1) for i in range(3)]); pk = np.clip((f[..., 0] - f[..., 2] - 22) / 30, 0, 1); f = mix(f, lum(f) / 168. * wall, pk); low = np.clip(Y - top, 0, 1); v = mix(v, f, low); v = mix(v, wall * 1.12, ((Y > top - 1) & (Y < top + 1.5)) * .9); v = mix(v, wall * .62, ((Y >= top + 1.5) & (Y < top + 2.5)) * .8)
    return over(e, z, v, va * (Y < base + 4))


def houses(p, c0, f, al):
    """Two rows: outer houses of the master without the bare trees, inner ones from the photo."""
    c = f.copy(); mag = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; hl, hr = poly(SKY_L, .3) * (Y < 853) * (X > 200), poly(SKY_R, .3) * (Y < 861) * (X < 1478)
    inside = (poly(SKY_L, 0) > .5) | (poly(SKY_R, 0) > .5); deep = (ndi.distance_transform_edt(inside) > 3.2) & (mag < 14); i = ndi.distance_transform_edt(~deep, return_distances=False, return_indices=True); near = ~deep & (Y < 760); c = np.where(near[..., None], c[i[0], i[1]], c)
    def trunk(x0, x1, y0, y1, flip): nonlocal c; v = np.dstack([ndi.map_coordinates(c[..., i], [Y, 2 * flip - X], order=1) for i in range(3)]); m = np.clip((np.minimum(X - x0, x1 - X) + 1) / 2, 0, 1) * ((X >= x0) & (X <= x1) & (Y >= y0) & (Y < y1)); c = mix(c, v, m)
    trunk(82, 104, 824, 870, 81.5); trunk(1558, 1580, 846, 882, 1580.5); clean = c.copy()
    # one more house on the right: the pink one again, a little farther and in another colour
    top = .925; sx, sy = 1343 + (X - 1243) * .95, 851.5 + (Y - 850.5) / top; v = np.dstack([ndi.map_coordinates(c[..., i], [sy, sx], order=1) for i in range(3)]); va = ndi.map_coordinates(hr, [sy, sx], order=1) * (X >= 1240) * (X < 1343.5) * (Y < 853); pk = np.clip((v[..., 0] - v[..., 2] - 22) / 30, 0, 1) * (Y > 745); v = mix(v, lum(v) * np.array([1.05, 1.02, .82]), pk * .85)
    e, z = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); e, z = over(e, z, c, hr); e, z = over(e, z, v, va); e, z = over(e, z, c, hl); e, z = tall(e, z, c, 0, 222, 849, False, ([1.05, 1.0, .88], [1.13, 1.0, .74])); e, z = tall(e, z, c, 1456, 1675, 856, True, ([.96, 1.005, 1.06], [1.13, .96, .88]))
    # houses of the photo
    pf = tone(to_frame(p, np.ones((N, N), np.float32))[0]); ph = p.copy(); fr = lambda q: poly([F(*w) for w in q], .3)
    a = fr(LEFT) * (X >= 360) * (Y < 812); up = np.dstack([np.roll(pf[..., i], 32, 0) for i in range(3)]); pf = mix(pf, up, ((X > 438) & (Y > 779) & (Y < 813)) * 1.); wal = lambda x0, x1: np.median(pf[795:806, x0:x1].reshape(-1, 3), 0) * .5 + np.array([128, 122, 114]) * .42; e, z = over(e, z, mix(pf, lum(pf) * .3 + pf * .7, np.full((H, W), .5)), a)
    e, z = shops(e, z, 360, 390, 811, wal(382, 389), 971, [(364, 372, 0), (376, 383, 1)]); e, z = shops(e, z, 390, 451.5, 811, wal(392, 396), 972, [(395, 408, 0), (412, 420, 1), (425, 439, 0), (443, 449, 1)]); e, z = shops(e, z, 451.5, 484, 811, wal(456, 460), 973, [(455, 463, 0), (467, 473, 1)])
    per = 73.3 * S; y = np.where(Y > 735, 735 - per + (Y - 735) % per, Y); q = np.dstack([ndi.map_coordinates(pf[..., i], [y, X], order=1) for i in range(3)]); q = np.where((Y > 836)[..., None], lum(q) * 0 + np.array([128, 122, 114.]) + noise(1.2, 975)[..., None] * 4, q); e, z = over(e, z, mix(q, lum(q) * .3 + q * .7, np.full((H, W), .5)), fr(RIGHT) * (X < 1243) * (Y < 850))
    for x, y0, y1 in ((222.5, 690, 848), (360.5, 706, 845), (1243.5, 748, 849), (1343.5, 744, 851)): d = np.clip(1.25 - np.abs(X + .5 - x), 0, 1) * (Y > y0) * (Y < y1) * (z > .9); e = mix(e, np.array([70, 64, 60.]), d * .8)
    return e, z, clean


def ground(c):
    """Paving of the master continued to the new foot line: farther rows repeat the visible ones in perspective."""
    k = 4; ys, xs = np.mgrid[0:(H - 838) * k, 0:W * k].astype(np.float32); y, x = 838 + (ys + .5) / k, (xs + .5) / k; d = 1 / np.maximum(y - HZ, 4); lo, hi = 1 / (939 - HZ), 1 / (871 - HZ); t = hi - lo; dd = lo + np.abs((d - hi) % (2 * t) - t); dd = np.where(d < hi, d, dd); sy = HZ + 1 / dd; sx = 840 + (x - 840) * (sy - HZ) / (y - HZ); sx = np.where(d < hi, x, 372 + np.abs((sx - 372) % 1960 - 980)); v = np.dstack([ndi.map_coordinates(c[..., i], [sy - .5, sx - .5], order=1, mode='nearest') for i in range(3)]).reshape(H - 838, k, W, k, 3).mean((1, 3)); g = c.copy(); w = np.clip(np.minimum((X - 366) / 28, (1372 - X) / 26), 0, 1)[838:, :, None]; far = np.clip((872 - Y[838:]) / 30, 0, 1)[..., None]; v = v * (1 - .3 * far) + (np.median(c[875:935, 420:1330].reshape(-1, 3), 0) + 4) * .3 * far; g[838:] = g[838:] * (1 - w) + v * w; return g


def spire():
    """Church tower behind the houses, from the second photo."""
    s = np.asarray(Image.open(TOWN).convert('RGB')).astype(np.float32); h, w = s.shape[:2]; o = lambda q: [(x - 270, y - 740) for x, y in q]; k = 4; im = Image.new('L', (w * k, h * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in o([(371.4, 780), (372.6, 780), (372.8, 798), (373.8, 802), (374.2, 810), (380, 850), (384.5, 853), (384.5, 859), (383, 862), (384, 880), (385.5, 890), (394.5, 892), (395, 925), (349.5, 925), (349.5, 890), (358.5, 888), (360, 862), (359, 858), (359.5, 852), (364, 850), (369.8, 810), (370.2, 802), (371.2, 798)])], fill=255); a = np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255
    f = s; f = f * .72 + np.array([150, 158, 166]) * .28; k = .62; q = cv2.resize(np.dstack([f * a[..., None], a]), (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA); e, z = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); x0, y0 = 281, 556; e[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q[..., :3] / np.maximum(q[..., 3:], 1e-3); z[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q[..., 3]; return e, z


def build():
    c0 = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32); f0, a0 = matte(c0); p = np.asarray(Image.open(PHOTO).convert('RGB')).astype(np.float32)
    e, z = spire(); own = np.where(z > 0, 1, 0); h, hz, clean = houses(p, c0, f0, a0); c, al = over(e, z, h, hz); own = np.where(hz > .4, 2, own)
    f, a = key(p, hall_clean(p)); f, a = to_frame(f, a); f = tone(f); base = np.where((X > 235) & (X < 1372), 1., 1.); c, al = over(c, al, f, a * base); own = np.where((a > .3) | ((a > 0) & (own == 0)), 2, own); hall = a
    st = np.clip(Y + .5 - foot, 0, 1); g = ground(clean); con = np.exp(-np.clip(Y - foot, 0, None) / 2.6); inner = (X > 474) & (X < 1190); g = g * (1 - np.where(inner, .34, .16) * con)[..., None]; g = np.where(((np.minimum(g[..., 0], g[..., 2]) - g[..., 1]) > 14)[..., None], lum(g), g); c = mix(c, g, st); al = np.maximum(al, st); own = np.where(st > .5, 3, own)
    # shrubs and furniture of the planters rise above the foot line; lamps with their own alpha
    dk = lum(clean)[..., 0]; sat = clean.max(2) - clean.min(2); rl = ridge([(0, 838), (24, 838), (50, 836), (90, 841), (120, 838), (160, 838), (182, 843), (186, 850), (206, 850), (230, 852), (300, 852)]); rr = ridge([(1485, 858), (1500, 853), (1520, 848), (1560, 846), (1590, 851), (1615, 845), (1640, 847), (1672, 853)]); bush = ((X < 240) & (Y > rl - 2) | (X > 1488) & (Y > rr - 2)) & (Y < 862) & (sat > 38) & (dk < 140); bush = ndi.binary_opening(bush | ((X < 240) & (Y > rl + 13)) | ((X > 1488) & (Y > rr + 9)), np.ones((2, 2))) & (((X < 240) & (Y < 870)) | ((X > 1488) & (Y < 870)))
    bush &= ~((X > 100) & (X < 116) & (Y < 846)); lab, _ = ndi.label(bush, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; bush = np.isin(lab, np.flatnonzero(sz > 400))
    c = np.where((bush & (own != 3))[..., None], clean, c); c = np.where((((X < 366) | (X > 1372)) & (Y > 860))[..., None], clean, c); own[bush] = 3; al = np.where(bush, 1, al)
    lamp = np.zeros((H, W), bool); glass = np.maximum.reduce([poly(q, .3) for q in GLASS.values()])
    for n, q in LAMPS.items():
        m = poly(q, 0) > .5; iron = m & (lum(f0)[..., 0] < 92) & (f0.max(2) - f0.min(2) < 34) & (a0 > .05); iron = ndi.binary_closing(iron, np.ones((3, 3))) & m; lab, _ = ndi.label(iron | (glass > .5) & m, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; keep = np.isin(lab, np.flatnonzero(sz > 60)); la = np.where(keep, np.where(glass > .5, 1, a0), 0); v = np.where((((np.minimum(f0[..., 0], f0[..., 2]) - f0[..., 1]) > 5) & (glass > .3))[..., None], np.array([188, 190, 182.]), np.where((glass > .3)[..., None], lum(f0) * np.array([1.0, 1.0, .94]), f0)); c, al = over(c, al, v, la.astype(np.float32)); lamp |= keep
    green = (((X < 262) & (Y < 900)) | ((X > 1448) & (Y < 912))) & (own == 3) & ~lamp & (sat > 34) & ~((X > 188) & (X < 296) & (Y > 862)) & ~((X > 1390) & (X < 1474)); c = mix(c, lum(c) * np.array([1.02, 1.03, .74]), ndi.gaussian_filter(green * .72, .5)); own[lamp] = 3; edge = ndi.binary_dilation(al < .5, iterations=4); ex = np.clip(np.minimum(c[..., 0], c[..., 2]) - c[..., 1] - 3, 0, None) * edge; c[..., 0] -= ex; c[..., 2] -= ex
    al = np.where(al < .06, 0, np.where(al > .96, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); own[(al > 0) & (own == 0)] = 2
    m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0; planter = (own == 3) & ~lamp & ((X < 360) & (Y < np.interp(X, [0, 70, 180, 300, 359], [920, 920, 912, 905, 900])) & (Y > np.interp(X, [0, 235, 240, 262, 292, 320, 321, 359], [830, 855, 860, 861, 861, 862, 882, 882])) | (X > 1366) & (Y < np.interp(X, [1366, 1460, 1552, 1672], [901, 920, 936, 937])) & (Y > np.interp(X, [1366, 1380, 1381, 1410, 1420, 1470, 1490, 1500], [885, 885, 866, 866, 866, 868, 858, 838]))); street = (own == 3) & ~lamp & ~planter
    bed = np.maximum(poly([(0, 830), (240, 846), (240, 860), (190, 861), (193, 887), (70, 895), (0, 893)], 0), poly([(1489, 846), (1672, 838), (1672, 907), (1552, 906), (1489, 897)], 0)) > .5; shrub = bed & (own == 3) & (lum(clean)[..., 0] < 150) & ~lamp & ~(((X > 252) & (X < 300)) | ((X > 1465) & (X < 1492) & (Y > 840)))
    return m, own.astype(np.uint8), dict(shrub=shrub, street=street, lamp=lamp, planter=planter, hall=hall * (own == 2), spire=z * (own == 1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    v = np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]; v[ex['street']] = [150, 150, 150]; v[ex['lamp']] = [250, 230, 60]; Image.fromarray(v).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
