#!/usr/bin/env python3
"""Gorzow Wielkopolski, Cathedral BASE V2. The generated master had a wrong tower (short clock block, bulbous helm, too many equal blind arches), so the cathedral is cut out of an openly licensed photograph.

Photo: MOs810, "Katedra Gorzow 2022", CC BY-SA 4.0, https://commons.wikimedia.org/wiki/File:Katedra_Gorzow_2022.jpg
Changes: sky and surroundings removed (true alpha), tram wires, poles, signs, people, trees, kiosk and planters taken out; walls hidden behind them rebuilt in the plane of each wall
from plain brickwork of the same photo, evening light calmed, scaled to 44 %. Corner house, street, paving, planters, shrubs, tram poles and signal mast: our own master of 2026-12-05;
rows of houses rebuilt from one clean bay of that master, bare trees taken out. Overhead wires and street lamps are drawn. BASE and everything composed from it is therefore CC BY-SA 4.0.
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
PHOTO = C / 'gorzow-base-v2-20261224/source-cathedral-mos810-cc-by-sa-4.0-1920.jpg'
SRC = C / 'gorzow-katedra-local-intake-9ce09192769fd546/master.png'
S, OX, OY, PW, PH = .4425, 370., 36., 1920, 2059
F = lambda x, y: (x * S + OX, y * S + OY)
PY, PX = np.mgrid[0:PH, 0:PW].astype(np.float32)
CHURCH = [(366, 1856), (366, 1575), (362, 1568), (371, 1553), (373, 1540), (377, 1535.5), (382, 1545), (384, 1555), (398, 1549), (450, 1501), (558, 1401), (600, 1363), (622, 1342), (663, 1305), (672, 1295), (693, 1264), (694, 1249.5), (700, 1247.5), (717, 1249.5), (720, 1251), (772, 1221.5), (776, 1050), (784, 859), (781, 855), (768, 854), (776, 845), (797, 821), (800, 816), (840, 752), (880, 690), (893, 657), (904, 636), (918, 600), (929, 570), (965, 576),
          (965, 538), (958, 534), (962, 500), (962, 479), (966, 474), (982, 463), (990, 448), (996, 424), (1000, 403), (1008, 390), (1022, 375), (1042, 364), (1052, 357), (1053, 338), (1055, 331), (1060, 322), (1059, 318), (1057, 275), (1053, 264), (1052, 249), (1056, 244), (1071, 237), (1073, 226), (1076, 215), (1085, 206), (1096, 201), (1100, 190), (1102.5, 170), (1104.3, 134.5), (1100, 132), (1098, 126), (1100, 119), (1104.3, 117), (1104.6, 66), (1106.8, 66), (1106.8, 117), (1111, 119), (1113.5, 126), (1111, 132), (1107, 134.5),
          (1108.5, 170), (1111, 190), (1115.5, 200), (1124, 203), (1134, 212), (1140, 222), (1142, 236), (1161, 246), (1161, 252), (1157, 272), (1156, 318), (1163, 332), (1162, 350), (1165, 358), (1176, 364), (1200, 377), (1214, 392), (1223, 412), (1229, 440), (1236, 456), (1243, 467), (1264, 479), (1262, 487), (1257.5, 500), (1257, 637), (1279, 639.5), (1283, 645), (1300, 668), (1316, 692), (1338, 723), (1353, 742), (1380, 767), (1400, 786), (1430, 813), (1441, 822), (1454, 827), (1441, 835), (1437, 837), (1447, 1050), (1455.7, 1214), (1464, 1383), (1468.5, 1462), (1489, 1862), (893, 1863), (748, 1854), (500, 1857)]


def pp(p, k=3):
    im = Image.new('L', (PW * k, PH * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in p], fill=255); return np.asarray(im.resize((PW, PH), Image.BOX), np.float32) / 255


def plane(q, w, h=1100):
    """Wall plane: photo -> (u, v) and back."""
    M = cv2.getPerspectiveTransform(np.float32(q), np.float32([(0, 0), (w, 0), (w, h), (0, h)])); I = np.linalg.inv(M); f = lambda M, x, y: (lambda d: ((M[0, 0] * x + M[0, 1] * y + M[0, 2]) / d, (M[1, 0] * x + M[1, 1] * y + M[1, 2]) / d))(M[2, 0] * x + M[2, 1] * y + M[2, 2]); return (lambda x, y: f(M, x, y)), (lambda u, v: f(I, u, v))


FU, FI = plane([(903, 740), (1440, 830), (1491, 1862), (893, 1862)], 600); SU, SI = plane([(783, 857), (903, 740), (893, 1862), (748, 1852)], 130)
WIRES = [([(740, 663), (880, 679), (1000, 686), (1200, 691), (1480, 698)], 11), ([(1250, 20), (1120, 252), (1000, 465), (905, 638)], 9), ([(882, 688), (838, 760), (800, 820), (755, 895)], 9), ([(750, 1059), (960, 1063), (1160, 1066), (1470, 1068)], 7), ([(912, 1055), (1040, 1068), (1200, 1090), (1330, 1104), (1440, 1116)], 6), ([(740, 1133), (860, 1168), (960, 1188), (1040, 1207), (1180, 1238), (1340, 1268), (1480, 1298)], 7),
         ([(640, 1212), (720, 1251), (835, 1298)], 7), ([(835, 1298), (895, 1291), (1100, 1271), (1250, 1251), (1490, 1234)], 7), ([(620, 1484), (755, 1468), (890, 1450), (1060, 1422), (1200, 1402), (1350, 1378), (1500, 1361)], 7), ([(860, 1502), (1000, 1482), (1150, 1462), (1300, 1443), (1500, 1426)], 6), ([(1240, 1498), (1345, 1490)], 12), ([(840, 1305), (840, 1455)], 5), ([(810, 1332), (895, 1343)], 11),
         ([(395, 1535), (660, 1484), (770, 1462)], 6), ([(395, 1559), (510, 1550), (616, 1531), (770, 1504)], 6), ([(445, 1501), (540, 1502), (760, 1506), (890, 1505)], 6), ([(610, 1545), (890, 1522)], 6), ([(612, 1576), (780, 1575)], 5), ([(612, 1553), (890, 1533)], 5), ([(400, 1547), (620, 1548)], 4)]


BOXES = ((874, 632, 913, 692), (812, 1284, 874, 1308), (757, 1436, 800, 1464), (826, 1440, 852, 1462), (770, 1555, 780, 1580), (735, 1485, 772, 1518), (1100, 1450, 1130, 1470), (640, 1664, 656, 1698), (464, 1494, 498, 1508), (500, 1505, 512, 1512), (1262, 652, 1290, 675), (1075, 780, 1108, 806), (692, 1262, 708, 1284))


ROOFS = ([(610, 1546), (655, 1488), (772, 1300), (762, 1500)], [(394, 1562), (520, 1430), (772, 1215), (772, 1290), (640, 1390), (505, 1516), (504, 1540)], [(760, 860), (930, 565), (962, 572), (1065, 705), (1140, 775), (903, 736)], [(1259, 630), (1290, 640), (1460, 830), (1259, 790)])


def clean_photo(p):
    c = p.copy(); take = lambda sx, sy, s=None: np.dstack([cv2.remap((c if s is None else s)[..., i], sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for i in range(3)])
    def lay(m, v, f=1.3):
        nonlocal c; m = np.clip(cv2.GaussianBlur(pp(m, 2) if isinstance(m, list) else m, (0, 0), f), 0, 1)[..., None]; c = c * (1 - m) + v * m
    def inp(m, r=4): nonlocal c; c = cv2.inpaint(c.clip(0, 255).astype(np.uint8), (m * 255).astype(np.uint8), r, cv2.INPAINT_TELEA).astype(np.float32)
    # wires: bricks two courses lower or higher (beside the steep wire: from the side), so that joints, arches and niches run through
    al = np.zeros((PH, PW), np.uint8)
    for w, t in WIRES: cv2.polylines(al, [np.int32(np.round(w))], False, 1, t)
    for x0, y0, x1, y1 in BOXES: al[y0:y1, x0:x1] = 1
    al = al > 0; flat = ((PY < 456) | (PY < 600) & (PX < 1000)) & al | (np.maximum.reduce([pp(q, 1) for q in ROOFS]) > .5) & al; keep = al.copy(); al &= ~flat; steep = cv2.polylines(np.zeros((PH, PW), np.uint8), [np.int32(WIRES[1][0]), np.int32(WIRES[2][0]), np.int32(WIRES[11][0])], False, 1, 15) > 0; todo = al.copy(); done = c.copy(); wall = pp(CHURCH, 1) > .99
    for dx, dy in [(0, 18), (0, -18), (0, 27), (0, -27), (18, 0), (-18, 0), (0, 36), (0, -36), (26, 0), (-26, 0), (0, 54), (0, -54)]:
        src = np.roll(al | ~wall, (-dy, -dx), (0, 1)); ok = todo & ~src & (steep if dx else ~steep | (abs(dy) > 30)); done = np.where(ok[..., None], np.roll(c, (-dy, -dx), (0, 1)), done); todo &= ~ok
    c = done; inp(flat | todo & wall); al = keep; e = ndi.binary_dilation(al, iterations=1) & ~ndi.binary_erosion(al, iterations=1); c = np.where(e[..., None], cv2.GaussianBlur(c, (0, 0), .7), c)
    lay([(1068, 774), (1112, 780), (1112, 824), (1068, 818)], take(PX + 41, PY + 6), 1); lay([(1330, 1352), (1475, 1361), (1475, 1402), (1330, 1393)], take(PX - 150, PY - 9.8), 1)
    # plain brickwork of the front, laid in rows with a changing offset
    ua, va = FU(905, 1398)[0] + 6, FU(1000, 1400)[1]; vb = FU(1000, 1556)[1]; us = 216.; vs = vb - va; src = c.copy(); front = src[1400:1556, 910:1130].reshape(-1, 3).mean(0)
    def brick(u, v, tone=None): row = np.floor((v - va) / vs); z = u + row * 83.; z = ua + np.abs((z - ua) % (2 * us) - us); q = take(*FI(z, va + (v - va) % vs), s=src); return q if tone is None else (q - front) * tone[1] + np.asarray(tone[0], np.float32)
    fu, fv = FU(PX, PY); B = brick(fu, fv)
    lay([(990, 1586), (1079, 1586), (1079, 1864), (990, 1864)], B); lay([(1322, 1500), (1500, 1500), (1500, 1866), (1322, 1866)], B); lay([(1355, 1480), (1500, 1480), (1500, 1520), (1355, 1520)], B, 3); lay([(1330, 1300), (1352, 1300), (1352, 1352), (1330, 1352)], take(PX - 26, PY - 1.5)); lay([(1332, 1346), (1354, 1346), (1354, 1394), (1332, 1394)], take(PX - 28.5, PY - 1.9)); lay([(1332, 1392), (1355, 1392), (1355, 1510), (1332, 1510)], take(PX - 34, PY - 2))
    lay([(1284, 1786), (1330, 1786), (1330, 1866), (1284, 1866)], B); lay([(899, 1746), (921, 1746), (921, 1780), (899, 1780)], B); lay([(896, 1834), (1004, 1834), (1004, 1864), (896, 1864)], B); lay([(1078, 1822), (1118, 1822), (1118, 1864), (1078, 1864)], B)
    lay([(946, 1566), (1004, 1566), (1004, 1802), (946, 1802)], c) ; arch = take(PX - 448, PY + 0.); lay([(1392, 1566), (1452, 1566), (1452, 1802), (1392, 1802)], arch, 2)
    # portal: the archivolts are carried from the visible jambs over the arch, the planks of the door run through
    lay([(1140, 1604), (1246, 1604), (1246, 1800), (1140, 1800)], B); src2 = p; t = np.zeros((PH, PW), np.float32); ins = np.zeros((PH, PW), bool)
    def arch(k): l, r, ax, top = 1146 - 28 * k, 1230 + 36 * k, 1188 + 5 * k, 1733 - 41 * k; s = np.linspace(0, 1, 24); f = np.sqrt(np.clip(1 - s ** 1.75, 0, 1)); L = [(ax - (ax - l) * f[i], 1800 - (1800 - top) * s[i]) for i in range(24)]; R = [(ax + (r - ax) * f[i], 1800 - (1800 - top) * s[i]) for i in range(24)]; return L + R[::-1] + [(r, 1864), (l, 1864)]
    zone = np.s_[1680:1870, 1100:1290]
    for k in np.linspace(1, 0, 45): m = np.zeros((PH, PW), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.array(arch(k)) * 16))], 1, shift=4); t[m > 0] = k; ins |= m > 0
    left = PX < 1188 + 5 * t; q = take(np.where(left, 1146 - 28 * t, 1230 + 36 * t), np.where(PY < 1800, 1803 + (PY * .8 + PX * .55) % 17, np.where(PY > 1826, 1804 + (PY - 1804) % 18, PY)), src2); m = (ins & (t > 0)) * 1.; lay(m.astype(np.float32), q, .7)
    door = np.zeros((PH, PW, 3), np.float32); col = p[1772:1796, :].mean(0); door[:] = col[None]; b2 = np.abs((PY - 1786) % 40 - 20) < 1.6; door = door * np.where(b2, .72, 1.)[..., None]; m = np.zeros((PH, PW), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.array(arch(0)) * 16))], 1, shift=4); lay(m.astype(np.float32), door * (.72 + .28 * np.clip((PY - 1735) / 50, 0, 1))[..., None], .7)
    # side of the tower: the same brickwork, foreshortened, in the shade
    su, sv = SU(PX, PY); shade = src[1400:1510, 850:876].reshape(-1, 3).mean(0); D = brick(su / 130 * 420, sv, (shade, .62))
    lay([(864, 1352), (896, 1346), (893, 1864), (873, 1864), (873, 1600), (864, 1590)], D); lay([(838, 1512), (896, 1512), (896, 1592), (838, 1592)], D); keep = pp([(857, 1822), (857, 1746), (864, 1736), (871, 1746), (871, 1822)], 2); lay(np.clip(pp([(757, 1588), (896, 1588), (894, 1864), (747, 1856), (750, 1750)], 2) - keep, 0, 1), D)
    lay([(805, 1512), (838, 1512), (838, 1572), (805, 1572)], np.broadcast_to(c[1474:1508].mean(0)[None], c.shape)); lay([(812, 1800), (812, 1628), (818, 1606), (825, 1594), (833, 1606), (838, 1628), (838, 1800)], take(PX, np.minimum(1412 + (PY - 1594), 1500 + (PY - 1682) * .05)), .8)
    # aisle, transept and far nave wall go down to the ground
    lay([(612, 1688), (762, 1700), (757, 1770), (750, 1858), (610, 1858)], take(PX, 1626 + (PY - 1690) % 58)); lay([(700, 1782), (757, 1782), (750, 1858), (700, 1858)], brick(fu * .8, fv, (src[1640:1690, 660:688].reshape(-1, 3).mean(0), .6))); tr = src[1590:1650, 515:535].reshape(-1, 3).mean(0); lay([(497, 1660), (537, 1660), (537, 1684), (612, 1684), (612, 1860), (497, 1860)], brick(fu, fv, (tr, .8)))
    lay([(379, 1552), (401, 1552), (401, 1662), (379, 1662)], take(PX + 26, PY - 2)); lay([(360, 1650), (497, 1650), (497, 1860), (360, 1860)], np.broadcast_to(cv2.GaussianBlur(c[1606:1650].mean(0)[None], (0, 0), .6), c.shape) * np.clip(lum(brick(fu, fv)) / lum(front[None]), .75, 1.15))
    # stone foot, and glass where the evening sky shone through
    foot = np.clip((PY - 1851 + np.interp(PX, [366, 748, 893, 1491], [2, 1, 0, 0])) / 3, 0, 1) * .45; c = c * (1 - foot[..., None]) + np.array([112, 98, 88]) * foot[..., None]; return c


def glassy(c, p):
    """Panes that show the bright sky become neutral glass. Returns colour and the mask of all panes in the photo."""
    z = np.zeros((PH, PW), np.float32)
    for q in ([(1150, 1074), (1150, 988), (1196, 988), (1196, 1074)], [(1212, 822), (1246, 822), (1246, 924), (1212, 924)], [(1270, 838), (1294, 838), (1294, 936), (1270, 936)], [(1158, 1226), (1197, 1226), (1197, 1324), (1158, 1324)], [(1160, 1470), (1190, 1470), (1190, 1536), (1160, 1536)], [(822, 836), (832, 836), (832, 880), (822, 880)]): z = np.maximum(z, pp(q, 1))
    blue = np.clip((p[..., 2] - p[..., 0] + 22) / 24, 0, 1) * z; g = lum(c); return mix(c, np.array([62, 72, 82]) + (g - 150) * .16, blue), blue


def to_frame(f, a):
    q = np.dstack([f * a[..., None], a]).astype(np.float32); k = 4; q = cv2.resize(q, (round(PW * S * k), round(PH * S * k)), interpolation=cv2.INTER_AREA); o = np.zeros((H * k, W * k, 4), np.float32); x0, y0 = round(OX * k), round(OY * k); n, m = min(q.shape[0], H * k - y0), min(q.shape[1], W * k - x0); o[y0:y0 + n, x0:x0 + m] = q[:n, :m]; o = o.reshape(H, k, W, k, 4).mean((1, 3)); return o[..., :3] / np.maximum(o[..., 3:], 1e-3), o[..., 3]


def tone(f):
    """Evening light calmed: less yellow, compressed highlights, opened shade."""
    g = lum(f); f = f + 14 * np.clip(1 - g / 70, 0, 1); k = np.where(g > 120, (120 + (g - 120) * .72) / np.maximum(g, 1), 1); f = f * k; return (lum(f) * .24 + f * .76) * np.array([.985, 1.0, 1.05], np.float32)


def cathedral():
    p = np.asarray(Image.open(PHOTO).convert('RGB')).astype(np.float32); c = clean_photo(p); c, gl = glassy(c, p); a = pp(CHURCH)
    sky = np.clip((p[..., 2] - p[..., 0] - 40) / 40, 0, 1) * (PX > 1058) * (PX < 1156) * (PY > 262) * (PY < 314); a = a * (1 - sky); ins = pp(CHURCH, 1) > .99; deep = ndi.binary_erosion(ins, iterations=2); i = ndi.distance_transform_edt(~deep, return_distances=False, return_indices=True); rod = (PY < 204); c = np.where((deep | rod)[..., None], c, c[i[0], i[1]]); c = np.where((rod & (np.abs(PX - 1105.7) < 6) & (c[..., 2] > c[..., 0] + 8))[..., None], np.array([66, 48, 52.]), c)
    f, al = to_frame(c, a); g, _ = to_frame(np.dstack([gl * 255] * 3), np.ones_like(gl)); return tone(f), al, g[..., 0] / 255.


def over(c, al, t, a): n = a + al * (1 - a); return np.where((a > 0)[..., None], (t * a[..., None] + c * (al * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None], c), n


def facade(c, bays, door, tint, seed):
    """One plain three-storey house from a single clean bay of the master: roof, two floors, ground floor with a door."""
    up, low, dr = c[699:799, 1612:1652], c[799:858, 1533:1573], c[799:858, 1612:1652]; rf = np.concatenate([c[661:699, 1643:1668]] * 2, 1)[:, :40]
    v = np.concatenate([np.concatenate([up, dr if i == door else low], 0) for i in range(bays)], 1); w = np.clip((v[..., 0] - v[..., 2] - 24) / 16, 0, 1)[..., None]; t = np.array(tint, np.float32); body = np.zeros_like(v); body[:100] = 1.; body[100:] = .93; v = v * (1 - w) + (lum(v) * t * body) * w
    r = np.tile(rf, (1, bays, 1))[:, :40 * bays] * (.93 + .05 * (seed % 3)); r = lum(r) * .3 + r * .7; v = np.concatenate([r, v], 0); a = np.ones(v.shape[:2], np.float32); rng = np.random.default_rng(seed); q = np.zeros((14,) + v.shape[1:], np.float32); qa = np.zeros((14, v.shape[1]), np.float32)
    for x in rng.choice(np.arange(8, 40 * bays - 20, 13), max(1, bays // 2), replace=False): q[2:, x:x + 10] = np.array([132, 98, 82]) * (.9 + .2 * rng.random()); q[2:4, x - 1:x + 11] = 96; qa[2:, x:x + 10] = 1; qa[2:4, x - 1:x + 11] = 1
    v = np.concatenate([q, v], 0); a = np.concatenate([qa, a], 0); v[:, :1] *= .7; v[:, -1:] *= .7; return v, a


def warp(v, a, quad, k=4):
    """Facade placed on a quadrilateral (top left, top right, bottom right, bottom left; the ridge line, chimneys rise above it)."""
    h, w = a.shape; h -= 14; M = cv2.getPerspectiveTransform(np.float32([(0, 14), (w, 14), (w, 14 + h), (0, 14 + h)]), np.float32(quad) * k); q = cv2.warpPerspective(np.dstack([v * a[..., None], a]).astype(np.float32), M, (W * k, H * k), flags=cv2.INTER_LINEAR); q = q.reshape(H, k, W, k, 4).mean((1, 3)); return q[..., :3] / np.maximum(q[..., 3:], 1e-3), q[..., 3]


STREET_L = [70, 172, 238, 288, 322, 346]; STREET_R = [545, 478, 428, 392, 362]                          # house borders along both sides of the far street
hl, hr = (lambda x: 146 - (x - 84) * 84 / 262), (lambda x: 62 + (x - 362) * 82 / 183); FL = 840.
ROW = [(1012, 5, 2, (1.06, .98, .82), .78), (1168, 3, 1, (1.02, 1.0, .93), .70), (1252, 5, 4, (1.08, .95, .82), .83), (1418, 4, 0, (.99, 1.0, .90), .74), (1536, 5, 2, (1.06, 1.0, .82), .80)]      # x, bays, door, tint, scale
rowfoot = lambda x: 852.5 + (x - 1006) * .0075
CORNER = [(0, 482), (38, 503), (42, 508), (60, 507), (72, 512), (70, 526), (82, 533), (102, 573), (93, 583), (87, 588), (83, 700), (85, 773), (81, 778), (80, 870), (0, 870)]
POLE1 = [(139, 442), (153, 442), (153, 480), (152, 530), (154, 535), (154, 541), (150, 545), (148, 668), (149, 700), (146, 760), (146, 885), (147, 889), (147, 911.5), (116, 911.5), (116, 889), (121, 885), (123, 760), (128, 700), (129, 668), (134, 545), (134, 532), (137, 500)]
POLE2 = [(320, 610), (327, 610), (327, 640), (326, 700), (326, 735), (324, 800), (323, 855), (324, 862), (324, 874), (310, 874), (311, 862), (312, 855), (315, 800), (317, 735), (318, 700), (320, 640)]
MAST = [(1365, 888.5), (1365, 878), (1366.5, 876), (1363.5, 712), (1370, 684), (1384, 656), (1404, 636), (1432, 620.5), (1472, 610.5), (1578, 600), (1578, 606), (1472, 617), (1436, 627), (1412, 643), (1394, 663), (1380, 688), (1374.5, 716), (1377, 876), (1379, 878), (1379, 888.5)]
SIGNALS = [[(1576, 583), (1590, 583), (1606, 586), (1607, 598), (1603, 603), (1607, 608), (1607, 616), (1603, 620), (1607, 625), (1606, 634), (1598, 639), (1576, 638)], [(1377, 739), (1388, 739), (1398, 744), (1398, 752), (1390, 755), (1399, 759), (1399, 766), (1391, 769), (1399, 773), (1399, 781), (1390, 785), (1377, 786)], [(1356, 741), (1365, 739), (1365, 786), (1356, 784)]]
PLANTERS = [(716, 847, 754, 876), (814, 847, 852, 876), (882, 847, 919.5, 876), (1120, 848, 1157, 877)]
STREETLAMPS = {'nave': (545, 856, 664, 517), 'square': (1214, 874, 640, 1180), 'right': (1558, 878, 634, 1520)}                      # foot x, foot y, top y, x of the head
HEADS = {'pole_1': (190, 455), 'pole_2': (352, 617)} | {n: (x, t - 1.) for n, (_, _, t, x) in STREETLAMPS.items()}
GLASS = {n: [(x - 7.5, y + 1.2), (x + 7.5, y + 1.2), (x + 6.5, y + 3.4), (x - 6.5, y + 3.4)] for n, (x, y) in HEADS.items()}
BUSH = (560, 829, 640, 862)
OLD = [(0, 840), (330, 840), (360, 842), (500, 848), (700, 856), (815, 861), (890, 863), (1010, 861), (1200, 856), (1268, 853), (1330, 859), (1672, 861)]
FOOT = [(0, 840), (531.5, 840), (532, 857), (701, 856.3), (765, 860.4), (1029, 860), (1029.5, rowfoot(1030)), (1672, rowfoot(1672))]
foot = np.interp(np.arange(W), *zip(*FOOT))[None] * np.ones((H, 1))


def houses():
    """Geometry of all rebuilt houses: name, plane, bays, door bay, quadrilateral (ridge left, ridge right, foot right, foot left)."""
    o = [('end', 1, 3, 1, [(340, FL - 50), (368, FL - 50), (368, FL), (340, FL)])]
    for n in range(4, -1, -1): x0, x1 = STREET_L[n], STREET_L[n + 1]; q = 1 - .05 * (n % 2); o.append((f'street_left_{n + 1}', 1, 6, (n * 2 + 1) % 6, [(x0, FL - hl(x0) * q), (x1, FL - hl(x1) * q), (x1, FL), (x0, FL)]))
    for n in range(3, -1, -1): x1, x0 = STREET_R[n], STREET_R[n + 1]; q = 1 - .06 * (n % 2); o.append((f'street_right_{n + 1}', 1, 6, (n * 3 + 2) % 6, [(x0, FL - hr(x0) * q), (x1, FL - hr(x1) * q), (x1, FL), (x0, FL)]))
    for n, (x, b, d, t, s) in enumerate(ROW): w = b * 40 * s; y0, y1 = rowfoot(x), rowfoot(x + w); o.append((f'square_{n + 1}', 2, b, d, [(x, y0 - 197 * s), (x + w, y1 - 197 * s), (x + w, y1 + 1), (x, y0 + 1)]))
    return o


def on_house(h, bay, pts):
    """Points of the clean bay (master coordinates, bay from x 1612, height from y 661) placed on a house."""
    _, _, b, _, q = h; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (b * 40, 0), (b * 40, 197), (0, 197)]), np.float32(q)); v = cv2.perspectiveTransform(np.float32([[(x - 1612 + 40 * bay, y - 661) for x, y in pts]]), M)[0]; return [(float(x), float(y)) for x, y in v]


def lines(items, k=6):
    """Wires, arms and slim posts: (points, width, colour), antialiased."""
    a = np.zeros((H, W), np.float32); f = np.zeros((H, W, 3), np.float32)
    for pts, w, col in items: im = Image.new('L', (W * k, H * k)); ImageDraw.Draw(im).line([(x * k, y * k) for x, y in pts], fill=255, width=max(1, round(w * k)), joint='curve'); m = np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255; f, a = over(f, a, np.broadcast_to(np.float32(col), f.shape), m)
    return f, a


def paving(c):
    """Street of the master with planters, posts and grass taken out and the paving continued to the new foot line."""
    g = c.copy(); base = c.copy()
    def cl(x0, x1, y0, y1, s0, s1): nonlocal g; t = np.arange(x0, x1) - x0; w = s1 - s0; sx = s0 + t % w; v = g[y0:y1][:, sx]; e = np.clip((np.minimum(t, x1 - x0 - 1 - t) + 1) / 12, 0, 1)[None, :, None]; g[y0:y1, x0:x1] = g[y0:y1, x0:x1] * (1 - e) + v * e
    of = np.interp(np.arange(W), *zip(*OLD))[None] * np.ones((H, 1)) + 1.5; d = of - Y; sy = np.where(d > 0, of + np.abs(d % 14 - 7) * .9 + .5, Y); v = np.dstack([ndi.map_coordinates(g[..., i], [sy, X], order=1) for i in range(3)]); z = ((X > 340) | (Y < 0)) & (d > 0); g = np.where(z[..., None], v, g)
    cl(722, 802, 848, 877, 806, 880); cl(918, 1036, 852, 890, 800, 918); cl(1120, 1236, 850, 890, 1040, 1120); cl(1268, 1352, 850, 886, 1206, 1264); cl(1352, 1396, 850, 890, 1214, 1262); cl(1386, 1560, 850, 872, 1210, 1262); cl(1446, 1470, 850, 888, 1420, 1444); cl(1574, 1606, 850, 881, 1608, 1640)
    sat = (X < 300) & (Y > 824) & (Y < 902) & (g.max(2) - g.min(2) > 52); return np.where(sat[..., None], g * .3 + lum(g) * np.array([.94, 1.0, .74]) * .7, g)


def shrub_bed(c):
    """Shrubs of the bed at the corner: mask from an uneven ridge, one neutral green instead of autumn colours."""
    c = c.copy(); c[828:866, 92:112] = c[828:866, 62:82]; ridge = np.interp(np.arange(W), [0, 14, 22, 34, 46, 55, 78, 86, 120, 147, 165, 185, 190, 230, 252, 283, 287], [838, 831, 827, 838, 833, 827, 835, 833, 833, 836, 833, 838, 844, 846, 852, 862, 884])[None] + 1.4 * noise(1.1, 41)[300][None]
    low = np.interp(np.arange(W), [0, 60, 116, 150, 200, 250, 287], [903, 902, 902, 901, 896, 889, 880])[None]; a = np.clip(Y - ridge + .5, 0, 1) * np.clip(low - Y, 0, 1) * (X < 287); g = lum(c); return c * .30 + g * np.array([.94, 1.02, .66]) * .70, a


def build():
    c0 = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32); f0, a0 = matte(c0); c, al = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); own = np.zeros((H, W), int)
    def put(t, a, o): nonlocal c, al, own; c, al = over(c, al, t, a); own = np.where((a > .5) | ((a > 0) & (own == 0)), o, own)
    g = paving(c0); put(g, np.clip(Y + 5 - foot, 0, 1), 3); f0 = f0 - np.clip(np.minimum(f0[..., 0], f0[..., 2] + 30) - f0[..., 1] - 26, 0, None)[..., None] * np.array([1., 0, 1.]) * ((X > 60) & (X < 105) & (Y < 800))[..., None]
    tints = [(1.08, .98, .76), (1.0, 1.0, .92), (1.12, .93, .78), (1.04, 1.02, .80), (1.1, .96, .7)]
    for n, h in enumerate(houses()):
        name, o, b, d, q = h; tint = (1.02, 1., .9) if n == 0 else tints[5 - n] if n < 6 else tints[(11 - n) % 5] if n < 10 else ROW[n - 10][3]; v, a = facade(c0, b, d, tint, 20 + n); v = v * (.9 if 6 <= n < 10 else 1.); put(*warp(v, a, q), o)
        if n == 9: far = (own == 1)[..., None]; c = np.where(far, c * .90 + np.array([168, 172, 176]) * .10, c)
    put(f0, a0 * poly(CORNER, .3), 2); hf, ha, pane = cathedral(); g3 = hf[..., 1]; hf[..., 2] = np.where(hf[..., 2] > g3 * 1.04, g3 * 1.04 + .3 * (hf[..., 2] - g3 * 1.04), hf[..., 2]); deep = ndi.binary_erosion(ha > .99, np.ones((3, 3)), iterations=2) | (Y < 126) & (ha > .3); i = ndi.distance_transform_edt(~deep, return_distances=False, return_indices=True); hf = np.where((~deep & (Y > 120) & (Y < 852) & ~((X > 837) & (X < 885) & (Y > 142) & (Y < 178)))[..., None], hf[i[0], i[1]], hf); cap = (Y < 126) | (X > 837) & (X < 885) & (Y < 180); hf = np.where(cap[..., None], np.minimum(hf, hf[..., :1] * np.float32([1, .93, .95])), hf); put(hf, ha, 2)
    st = np.clip(Y + .5 - foot, 0, 1); con = np.exp(-np.clip(Y - foot, 0, None) / 2.8) * np.where((X > 531) & (X < 1030), .38, .12); put(g * (1 - con)[..., None], st, 3); street = st > .5
    s, sa = shrub_bed(c0); put(s, sa, 3); shrub = sa > .5
    bx0, by0, bx1, by1 = BUSH; k = 98 / (bx1 - bx0); sx, sy = 189 + (X - bx0) * k, 846 + (Y - by0) * (48 / (by1 - by0)); v = np.dstack([ndi.map_coordinates(s[..., i], [sy, sx], order=1) for i in range(3)]); va = ndi.map_coordinates(sa, [sy, sx], order=1) * (X >= bx0) * (X < bx1) * (Y >= by0) * (Y < by1); e = np.clip(np.minimum(X - bx0, bx1 - X) / 12 + (Y - by0 - 14) / 22 + .25 * noise(1.4, 43), 0, 1); va = va * np.clip(e * 2.2, 0, 1); put(v * .96, va, 3); shrub |= va > .5
    planter = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in PLANTERS:
        sx, sy = 1278.5 + (X + .5 - x0) * 59 / (x1 - x0), 855 + (Y + .5 - y0) * 19.5 / (y1 - y0); v = np.dstack([ndi.map_coordinates(c0[..., i], [sy, sx], order=1) for i in range(3)]); m = poly([(x0, y0), (x1, y0), (x1, y1 - 2.4), ((x0 + x1) / 2, y1), (x0, y1 - 1.8)], 0); v = lum(v) * np.array([1.0, .99, .95]); sh = poly([(x0 - 1, y1 - 4), (x1 + 13, y1 - 4), (x1 + 10, y1 + 1), ((x0 + x1) / 2, y1 + 2)], .9); c = c * (1 - .28 * sh[..., None] * street[..., None]); put(v, m, 3); soil = poly([(x0 + 2, y0 + .4), (x1 - 2, y0 + .4), (x1 - 3.5, y0 + 2.6), (x0 + 3.5, y0 + 2.6)], .3); put(np.broadcast_to(np.float32([62, 52, 44]), c.shape), soil * .85, 3); planter |= m > .5
    iron = np.zeros((H, W), np.float32); grey = lambda v: lum(v) * np.array([.97, 1.0, 1.03])
    for q in (POLE1, POLE2, MAST, *SIGNALS): m = poly(q, .3); put(grey(np.where((np.minimum(c0[..., 0], c0[..., 2]) - c0[..., 1] > 26)[..., None], np.float32([88, 94, 100]), c0)), m, 3); iron = np.maximum(iron, m)
    arm = poly(MAST, .3) * (Y < 716); g0 = lum(c)[..., 0]; good = (arm > .9) & (g0 > 96); wt = ndi.gaussian_filter(good * 1., 3); fill = ndi.gaussian_filter(np.where(good, g0, 0), 3) / np.maximum(wt, 1e-3); bad = np.clip((100 - g0) / 18, 0, 1) * (arm > .3) * (wt > .02) * (X < 1574); c = mix(c, fill[..., None] * np.float32([.97, 1., 1.03]), bad)      # twigs of the old tree in front of the signal arm
    dk, md, lt = (44, 47, 52), (92, 98, 104), (150, 156, 160); bz = lambda a, b, c: [tuple((1 - u) ** 2 * np.array(a) + 2 * u * (1 - u) * np.array(b) + u * u * np.array(c)) for u in np.linspace(0, 1, 20)]
    it = [(bz((0, 386), (120, 470), (232, 543)), .9, dk), (bz((232, 543), (314, 600), (392, 647)), .8, dk), (bz((392, 647), (381, 730), (360, 792)), .7, dk), (bz((0, 459), (106, 512), (206, 553)), .9, dk), (bz((206, 553), (293, 606), (376, 650)), .8, dk), (bz((376, 650), (368, 730), (356, 792)), .7, dk), ([(152, 541), (238, 541)], 2.4, md), ([(206, 542), (206, 552)], 1.2, dk), ([(232, 542), (232, 545)], 1.2, dk), ([(152, 512), (236, 540)], .8, dk), ([(326, 644), (398, 645)], 1.9, md), ([(376, 645), (376, 650)], 1., dk), ([(326, 622), (396, 644)], .7, dk)]
    for (x, y) in (HEADS['pole_1'], HEADS['pole_2']): px = 152 if x < 300 else 326; it += [([(px, y + 4), (x - 6, y - .4)], 1.8, md), ([(x - 9, y), (x + 9, y)], 2.6, md)]
    for n, (fx, fy, t, hx) in STREETLAMPS.items(): it += [([(fx, fy), (fx, fy - 20)], 5.4, md), ([(fx, fy - 18), (fx, (fy + t) / 2)], 4.2, md), ([(fx, (fy + t) / 2), (fx, t)], 3.2, md), ([(fx - .8, fy - 2), (fx - .5, t)], .9, lt), ([(fx + .8, t + .6), (hx, t - 1)], 1.7, md), ([(hx - 9, t - 1), (hx + 9, t - 1)], 2.6, md)]
    lf, la = lines(it); put(lf, la, 3); iron = np.maximum(iron, la); glass = np.maximum.reduce([poly(q, .25) for q in GLASS.values()]); put(np.broadcast_to(np.float32([196, 198, 194]), c.shape), glass, 3); iron = np.maximum(iron, glass)
    al = np.where(al < .05, 0, np.where(al > .97, 1, al)); own = np.where(al > 0, own, 0); m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0; lamp = iron > .3; street = (own == 3) & (Y > 834) & ~lamp & ~shrub & ~planter
    return m, own.astype(np.uint8), dict(street=street, lamp=lamp, iron=iron, shrub=shrub & (own == 3) & ~lamp, planter=planter & ~lamp, hall=ha * (own == 2), pane=pane)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    v = np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]; v[ex['street']] = [150, 150, 150]; v[ex['lamp']] = [250, 230, 60]; Image.fromarray(v).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
