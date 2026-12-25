#!/usr/bin/env python3
"""Tarnow: town hall and the two rows of houses taken from an openly licensed photograph, straightened, cleaned and evenly lit.

Photo: MOs810, "Tarnow, Ratusz, 2023", CC BY 4.0, https://commons.wikimedia.org/wiki/File:Tarn%C3%B3w,_Ratusz,_2023.jpg
Changes: camera tilt removed (pure rotation, verticals upright), sky cut out, flag, posters, shop signs, plaques, trees, person, car, bin and lightning rods taken out, hidden walls rebuilt from the same photo,
low sun and long shadows of 6 November turned into even light, panes calmed. All coordinates here are pixels of the straightened picture at twice the frame size.
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

PHOTO = Path(__file__).resolve().parents[2] / 'assets/wallpapers/candidates/tarnow-base-v2-20261225/source-town-hall-mos810-cc-by-4.0-1920.jpg'
W2, H2 = 3344, 1882
Y2, X2 = np.mgrid[0:H2, 0:W2].astype(np.float32)
LUM = np.array([.299, .587, .114], np.float32)
GS, GL = np.array([1.75, 1.39, 1.23], np.float32), np.array([.865, .895, 1.36], np.float32)                # open shade -> even light, low sun -> even light (both measured on the same plaster)


def camera():
    f, th, ro = 1750., .23848967, -.00573262; K = np.array([[f, 0, 960], [0, f, 720], [0, 0, 1.]]); c, s, a, b = np.cos(th), np.sin(th), np.cos(ro), np.sin(ro)
    M = K @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) @ np.array([[a, -b, 0], [b, a, 0], [0, 0, 1]]) @ np.linalg.inv(K); S, ox, oy = .6450414555, 231.8271605533, 310.787174044
    return np.array([[2 * S, 0, 2 * ox], [0, 2 * S, 2 * oy], [0, 0, 1.]]) @ M


def pp(p, f=0., k=3):
    x0, y0 = max(int(min(q[0] for q in p)) - 4, 0), max(int(min(q[1] for q in p)) - 4, 0); x1, y1 = min(int(max(q[0] for q in p)) + 5, W2), min(int(max(q[1] for q in p)) + 5, H2); im = Image.new('L', ((x1 - x0) * k, (y1 - y0) * k)); ImageDraw.Draw(im).polygon([((x - x0) * k, (y - y0) * k) for x, y in p], fill=255)
    o = np.zeros((H2, W2), np.float32); o[y0:y1, x0:x1] = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255; return cv2.GaussianBlur(o, (0, 0), f) if f else o


rect = lambda x0, y0, x1, y1, f=.8: pp([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], f)
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
lum = lambda c: (c @ LUM)[..., None]
mix = lambda o, c, m: o * (1 - m[..., None]) + np.asarray(c, np.float32) * m[..., None]
take = lambda c, sx, sy: cv2.remap(c, np.float32(sx), np.float32(sy), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def straight(): return cv2.warpPerspective(np.asarray(Image.open(PHOTO).convert('RGB')).astype(np.float32), camera(), (W2, H2), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0)).clip(0, 255)


# the last bit of low sun on the hall: right part of its long side, brick and plaster; shadow of the finials on the tower
SUN = [[(1949, 700), (2330, 700), (2330, 1215), (2300, 1200), (2212, 1163), (2200, 1132), (2183, 1100), (2170, 1066), (2161, 1040), (2160, 966), (2150, 940), (2142, 914), (2137, 897), (2114, 890), (2113, 925), (2080, 915), (2040, 896), (2000, 884), (1960, 860), (1949, 846)],
       [(2219, 1169), (2330, 1215), (2330, 1388), (2312, 1378), (2250, 1353), (2232, 1338), (2219, 1300), (2219, 1205), (2238, 1192)]]
CAST = [(1508, 873), (1520, 885), (1542, 878), (1542, 856), (1532, 855), (1548, 846), (1559, 838), (1558, 823), (1562, 819), (1580, 819), (1583, 825), (1584, 845), (1590, 854), (1598, 857), (1600, 864), (1604, 856), (1618, 854), (1620, 848), (1614, 841), (1623, 838), (1626, 820), (1622, 808), (1628, 796), (1630, 778), (1632, 765), (1635, 778), (1636, 796), (1640, 808), (1636, 820), (1640, 835), (1650, 840), (1650, 920), (1500, 920)]


def unflag(p):
    """Flag: the other side of the gallery, turned over and moved to the slope of this side; darker, because this side is in the shade."""
    f = pp([(1386, 350), (1402, 350), (1460, 384), (1464, 404), (1440, 410), (1430, 472), (1412, 476), (1386, 450)], 1.); v = take(p, 2 * 1553 - X2, Y2 + (1553 - X2) * .122); sky = (v[..., 2] > v[..., 0] + 30)[..., None]; return mix(p, np.where(sky, v, v * np.array([.40, .36, .48], np.float32)), f)


def clean(p):
    c = p.copy()
    def lay(m, sx, sy, g=1.): nonlocal c; c = mix(c, take(c, sx, sy) * g, m)
    def inp(m, r=5): nonlocal c; ys, xs = np.nonzero(m > .02); s = np.s_[max(ys.min() - 20, 0):ys.max() + 20, max(xs.min() - 20, 0):xs.max() + 20]; q = c[s].clip(0, 255).astype(np.uint8); c[s] = mix(c[s], cv2.inpaint(q, ((m[s] > .02) * 255).astype(np.uint8), r, cv2.INPAINT_TELEA).astype(np.float32), np.clip(m[s] * 2, 0, 1))
    # first ground-floor window behind the tree: the second one; wall beside it from higher up
    lay(rect(1141, 1572, 1214, 1667, 2.), X2, Y2 - 96); wl = lambda x0, x1, y0, y1: np.median(c[y0:y1, x0:x1].reshape(-1, 3), 0); k = wl(1072, 1090, 1540, 1620) / wl(1196, 1212, 1540, 1580); lay(rect(1092, 1522, 1143, 1634, 1.), (X2 - 1097) / 41 * 48 + 1218, (Y2 - 1538) / 90 * 94 + 1538, k)
    lay(rect(1092, 1634, 1143, 1663, 1.), 1146 + (X2 - 1092), Y2); lay(rect(1210, 1637, 1232, 1666, 1.), X2 + 34, Y2)
    lay(rect(1106, 1660, 1236, 1692, .6), 1042 + np.abs((X2 - 1042) % 120 - 60), Y2 - (X2 - 1072) * .034)
    lay(rect(1361, 1550, 1396, 1630, .6) * (X2 < 1395), X2 - 146, Y2 - 1.); inp(rect(1299, 1604, 1326, 1632, .5)); inp(rect(1589, 1590, 1604, 1610, .5))
    # red maple before the front: wall from above, corner of the tower brick by brick, plinth from the right
    m = rect(1623.5, 1540, 1777, 1700, 1.) * ss(1541, 1572, Y2); lay(m, 1779 + (1777 - X2) * .66, Y2 + (1777 - X2) * .04, wl(1640, 1760, 1530, 1556) / wl(1780, 1870, 1530, 1556)); lay(rect(1590, 1618, 1622.5, 1664, 1.), X2, Y2 - 62)
    lay(rect(1632, 1676, 1752, 1712, .5), 1756 + (X2 - 1632), Y2 + 8.2)
    # square: cobbles behind the planter instead of trunk and bollard; bin before the house on the right; stickers in the shop windows
    lay(rect(1610, 1701, 1752, 1734, 1.) * (Y2 > 1701.5 + (X2 - 1640) * .075), X2 + 150, Y2 + 9); lay(rect(2492, 1640, 2526, 1668, .8), X2 - 44, Y2 - 1.6)
    for q in ((2396, 1600, 2434, 1630), (2796, 1598, 2846, 1650)): c = mix(c, np.minimum(c, [40, 50, 56]), rect(*q, .5))
    c = mix(c, np.median(c[1560:1580, 2852:2888].reshape(-1, 3), 0), rect(2849, 1590, 2890, 1636, .8)); inp(rect(2798, 1598, 2862, 1612, .5) * (lum(c)[..., 0] > 90))
    # restaurant: lettering, stars, planter shrub, chairs
    lamp = (rect(994, 1484, 1015, 1536, 0) + rect(1003, 1521, 1040, 1562, 0) > .5) & (lum(p)[..., 0] < 105); yel = wl(900, 926, 1435, 1490); n = cv2.GaussianBlur(np.random.default_rng(43).normal(0, 1, (H2, W2)).astype(np.float32), (0, 0), 1.5)[..., None]
    for q in ((899, 1500, 1036, 1528), (922, 1398, 948, 1421), (985, 1400, 1014, 1427), (962, 1410, 979, 1494), (1024, 1410, 1038, 1494), (893, 1536, 916, 1562), (893, 1590, 931, 1642), (1017, 1562, 1033, 1642)): c = mix(c, yel * (1 + .05 * n), rect(*q, .8))
    c = mix(c, yel * .72, rect(897, 1528, 1036, 1530, .5)); c = mix(c, yel * .62, rect(897, 1622, 928, 1642, .5)); c = mix(c, yel * .62, rect(1017, 1622, 1032, 1642, .5)); lay(rect(926, 1592, 973, 1642, 1.), 2 * 972 - X2, Y2); c = np.where(lamp[..., None], p, c)
    return c


def shop_row(c):
    """Ground floor of the orange house, hidden by signs, a tree and shrubs: its own wall and its own clean window, doors drawn."""
    x0, x1, t, b = 584, 893, 1519, 1636; wall = np.median(c[1400:1500, 592:608].reshape(-1, 3), 0); n = cv2.GaussianBlur(np.random.default_rng(41).normal(0, 1, (H2, W2)).astype(np.float32), (0, 0), 1.2); y = Y2 - t; g = 1 + .10 * n - .24 * ((y % 11.5) < 1.6) * (y > 6) + .06 * ((y % 11.5) > 9.8); v = wall * g[..., None]; m = rect(x0, t, x1, b, .5); win = c[1556:1622, 629:657].copy(); D = lambda *q: np.array(q) / GS; c = mix(c, v, m)
    c = mix(c, D(176, 166, 146) * (1 + .1 * n[..., None]), rect(x0, 1614, x1, b + 6, .5)); c = mix(c, D(120, 112, 98), rect(x0, 1612.5, x1, 1614.5, .4))
    for x in (602, 730, 850): c[1556:1622, x:x + 28] = win
    for x, w in ((662, 34), (780, 36)):
        c = mix(c, D(186, 176, 156), rect(x - 5, 1549, x + w + 5, b + 6, .5)); c = mix(c, D(60, 36, 28), rect(x, 1554, x + w, b + 6, .4)); c = mix(c, D(52, 58, 62), rect(x + 3, 1557, x + w - 3, 1570, .4)); c = mix(c, D(44, 40, 40), rect(x + 4, 1575, x + w / 2 - 2, 1608, .4)); c = mix(c, D(44, 40, 40), rect(x + w / 2 + 2, 1575, x + w - 4, 1608, .4)); c = mix(c, D(84, 54, 40), rect(x + w / 2 - .8, 1571, x + w / 2 + .8, b + 6, .3))
    return c


PANES = {'orange_upper': [(621, 1323, 652, 1383), (668, 1323, 698, 1383), (741, 1333, 773, 1387), (811, 1337, 840, 1390), (850, 1340, 878, 1391)], 'orange_middle': [(622, 1431, 653, 1489), (665, 1433, 695, 1490), (738, 1437, 770, 1497), (809, 1438, 838, 1492), (848, 1440, 873, 1492)], 'orange_ground': [(603, 1557, 629, 1618), (731, 1557, 757, 1618), (851, 1557, 877, 1618)],
         'restaurant': [(928, 1336, 955, 1380), (993, 1340, 1018, 1386), (925, 1425, 951, 1475), (990, 1428, 1014, 1476)], 'yellow': [(2311, 1364, 2332, 1410), (2311, 1463, 2334, 1514), (2314, 1580, 2334, 1629)],
         'white_upper': [(2392, 1361, 2420, 1404), (2480, 1355, 2508, 1400), (2551, 1350, 2581, 1396), (2640, 1345, 2673, 1393), (2727, 1337, 2761, 1387), (2818, 1331, 2855, 1383)], 'white_middle': [(2393, 1453, 2420, 1502), (2482, 1451, 2510, 1501), (2552, 1450, 2582, 1500), (2643, 1446, 2675, 1498), (2728, 1443, 2761, 1498), (2820, 1438, 2855, 1497)], 'white_shop': [(2394, 1600, 2434, 1646), (2501, 1583, 2539, 1632), (2546, 1583, 2570, 1644), (2800, 1595, 2846, 1668)],
         'hall_front': [(1236, 1333, 1265, 1425), (1380, 1318, 1396, 1417), (1100, 1545, 1137, 1620), (1221, 1545, 1264, 1623), (1368, 1550, 1395, 1625), (1902, 1150, 1923, 1192)], 'hall_side': [(2052, 1298, 2077, 1413), (2211, 1322, 2233, 1427), (2058, 1548, 2102, 1655), (2214, 1550, 2249, 1646)], 'tower': [(1464, 1375, 1475, 1408), (1464, 1595, 1475, 1632)]}
ARCH = [(931, 1636), (931, 1575), (938, 1550), (953, 1533), (972, 1527), (991, 1533), (1006, 1550), (1013, 1575), (1013, 1636)]


def panes(v):
    """Low sun mirrored in the glass taken out: every pane dark and neutral, glazing bars stay."""
    m = np.maximum.reduce([rect(*q, .6) for w in PANES.values() for q in w] + [pp(ARCH, .6)]); g = lum(v); d = np.where(g > 62, 62 + (g - 62) * .20, g) * np.array([.92, 1.0, 1.08], np.float32); return mix(v, d + (v - g) * .10, m)


def light(c):
    """Low sun and open shade brought to the same even light; brick, tile and stone keep their own colour."""
    g = lum(c)[..., 0]; rb = c[..., 0] - c[..., 2]; t = ss(96, 142, g) * ss(8, 34, rb); t = cv2.GaussianBlur(t, (0, 0), 1.6); hall = (X2 > 1040) & (X2 < 2312); sun = [pp(q, 2.4) for q in SUN]
    t = np.where((X2 > 1945) & hall, np.maximum(*sun), np.where(hall & (Y2 > 905), 0, t)); t = np.where((X2 >= 2312) & (Y2 > 1290), 0, t); t = t * (1 - rect(580, 1519, 897, 1650))
    tower = pp([(1400, 60), (1720, 60), (1720, 470), (1662, 640), (1657, 750), (1648, 800), (1652, 825), (1636, 848), (1650, 920), (1550, 900), (1430, 925), (1430, 640), (1380, 420)]) > .5; cast = pp(CAST, .7) * tower; med = lambda x0, y0, x1, y1: np.median(c[y0:y1, x0:x1].reshape(-1, 3), 0)
    tl = np.maximum(ss(1486, 1512, X2), t * (Y2 < 600) * (X2 > 1436)); gt = np.array([.84, .80, 1.16], np.float32); lit = med(1520, 780, 1620, 812) * gt; gc = lit * .86 / med(1572, 866, 1616, 888); gd = lit * .74 / med(1455, 650, 1490, 800)
    t = np.where(tower, tl, t); gs = np.where(tower[..., None], gd, GS); gl = np.where((tower & (X2 > 1486))[..., None], gt * (1 - cast[..., None]) + gc * cast[..., None], GL)
    attic = (sun[0] > sun[1]) & hall & (X2 > 1945); warm = ss(40, 75, rb)[..., None]; gl = np.where(attic[..., None], GL * (1 - warm) + np.array([.80, .67, .96], np.float32) * warm, gl)
    orange = (X2 > 583) * (X2 < 897) * (Y2 > 1270) * ss(95, 150, rb); gl = gl * (1 - orange[..., None]) + np.array([.74, .49, 3.2], np.float32) * orange[..., None]; t = t[..., None]; v = c * (gs * (1 - t) + gl * t)
    rest = (X2 > 893) & (X2 < 1036) & (Y2 > 1288) & (Y2 < 1645); v = np.where(rest[..., None], lum(v) * np.array([1.03, 1.0, .86], np.float32), v); v = np.where(((X2 > 2314) & (Y2 > 1290))[..., None], v * np.array([.965, 1.0, .975], np.float32), v)
    cool = (hall | (X2 < 1040) & (Y2 < 1645)) & ~((X2 > 1424) & (X2 < 1530) & (Y2 > 1045) & (Y2 < 1212)) & (Y2 < np.interp(X2, [1030, 1393, 1622, 1955, 2316], [1674, 1666, 1667, 1721, 1709])); v[..., 1] = np.where(cool & (v[..., 1] > v[..., 0]), v[..., 0] * .5 + v[..., 1] * .5, v[..., 1]); v[..., 2] = np.where(cool, np.minimum(v[..., 2], np.maximum(v[..., 0], v[..., 1]) * .97), v[..., 2])
    side = pp([(2170, 1196), (2222, 1186), (2308, 1222), (2311, 1500), (2170, 1500)], 1.) * ss(150, 172, lum(v)[..., 0]); w = np.median(v[1420:1500, 2175:2200].reshape(-1, 3), 0); fine = lum(v) / np.maximum(cv2.GaussianBlur(lum(v)[..., 0], (0, 0), 5)[..., None], 1); v = mix(v, w * np.clip(fine, .94, 1.05), side)
    stone = hall & (Y2 < np.interp(X2, [1040, 1080, 1400, 1430], [1035, 1022, 955, 905])) & (X2 < 1432); v = np.where(stone[..., None], mix(v, lum(v) * np.array([1.03, 1.0, .92], np.float32), ss(85, 130, lum(v)[..., 0]) * .85), v)
    q = lum(v); ch = v - q; m = np.abs(ch).max(2, keepdims=True); k = np.where(m > 34, (34 + (m - 34) * .62) / np.maximum(m, 1), 1.) * .92; q = np.where(q > 205, 205 + (q - 205) * .45, q); return q + ch * k, t[..., 0]


RODS = [((1093, 948), (1094, 1018)), ((1140, 958), (1142, 976)), ((1212, 903), (1211, 982)), ((1275, 920), (1277, 948)), ((1351, 862), (1352, 940)), ((2050, 720), (2043, 762)), ((2104, 732), (2115, 828)), ((2210, 812), (2212, 834)), ((2254, 818), (2261, 905)), ((2290, 948), (2312, 944)), ((672, 1140), (673, 1202)), ((545, 1165), (605, 1176)), ((566, 1160), (566, 1212))]


def key(p):
    """Coverage of everything before the sky and its colour without the blue rim. Sky: smooth surface through the clear pixels; edge pixels are split between it and the nearest solid colour."""
    frame = cv2.warpPerspective(np.ones((1440, 1920), np.float32), camera(), (W2, H2), flags=cv2.INTER_LINEAR) > .999; d = p[..., 2] - p[..., 0]; ok = (d > 52) & (p[..., 2] > 128); cloud = (X2 < 1062) & (Y2 < 1262) & (d > 4) & (p[..., 2] > 84) & (p[..., 2] >= p[..., 1] - 3); ok = (ok | cloud) & (Y2 < 1262) | ~frame
    lab, _ = ndi.label(ok); sz = np.bincount(lab.ravel()); sz[0] = 0; sky = sz[lab] > 1500; solid = ~sky; lab, _ = ndi.label(solid, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; solid = lab == sz.argmax(); thin = np.zeros((H2, W2), np.uint8)
    for a, b in RODS: cv2.line(thin, a, b, 1, 5)
    solid &= ~((thin > 0) & ~ndi.binary_opening(solid, np.ones((7, 7)))); sky = ~solid; sure = ndi.binary_erosion(sky, iterations=3); w = sure.astype(np.float32); s = 4; sm = lambda v: cv2.resize(cv2.GaussianBlur(cv2.resize(v, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA), (0, 0), 5), (W2, H2)); bw = sm(w); B = np.dstack([sm(p[..., i] * w) / np.maximum(bw, 1e-4) for i in range(3)])
    core = ndi.binary_erosion(solid, iterations=3); i = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True); F = p[i[0], i[1]]; band = (ndi.distance_transform_edt(~sure) > 0) & ~core & (bw > 1e-3); a = np.where(core, 1., 0).astype(np.float32); r = F - B; q = ((p - B) * r).sum(2) / np.maximum((r * r).sum(2), 900.); a = np.where(band, np.clip((q - .08) / .84, 0, 1), a)
    a = np.where((X2 > 836) & (X2 < 1050) & (Y2 < 1173 + np.abs(X2 - 844) * np.where(X2 < 844, 1.4, .155)) & ~((X2 > 951) & (X2 < 988) & (Y2 > 1180)), 0, a)
    vane = (X2 > 1495) & (X2 < 1572) & (Y2 < 176); dv = np.sqrt(((p - B) ** 2).sum(2)); a = np.where(vane, np.clip((dv - 14) / 70, 0, 1), a); a = np.where((thin > 0) & sky, 0, a); a = np.where(Y2 > 1262, 1, a); a = np.where(frame, a, 0)
    e = (p - B * (1 - a[..., None])) / np.maximum(a, .15)[..., None]; e = np.where((band & ~vane)[..., None], np.where((a > .75)[..., None], e, F), p); e = np.where(vane[..., None], np.minimum(p, [44, 62, 60]), e)
    rim = (ndi.distance_transform_edt(~sure) < 9) & ~vane & (bw > 1e-3); far = ndi.distance_transform_edt(ndi.distance_transform_edt(~sure) < 9, return_distances=False, return_indices=True); G = cv2.GaussianBlur(p[far[0], far[1]], (0, 0), 1.5); blue = np.clip((e[..., 2] - e[..., 0] - (G[..., 2] - G[..., 0]) - 6) / 16, 0, 1) * rim; e = mix(e, G * np.clip(lum(e) / np.maximum(lum(G), 1), .5, 1.25), blue); return e.clip(0, 255).astype(np.float32), a


def build():
    p, a = key(unflag(straight())); c = shop_row(clean(p)); return panes(light(c)[0]), a
