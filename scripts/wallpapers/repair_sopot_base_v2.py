#!/usr/bin/env python3
"""Sopot, view from the pier, BASE V2: local repair of our own master (magenta original of 2026-12-05). No generation, no photo pixels.

1. Church of St George: the invented Gothic needle replaced by a gabled brick top with a small green turret.
2. Spa house: the dome replaced by a glazed clerestory under a red pyramid roof, as in the photo by worldtravelimages.net (reference only).
3. Nine large bare trees taken out of BASE; they come back as TRUNKS and seasonal crowns. The wood on the hills closes the gaps.
4. Globe lamps: one tall crook lamp on the pier and seven small twin lamps on the promenade (photos of pomorskie.travel and R. Prinzmeier, reference only).
5. True alpha computed from the chroma key, spill removed. Hard ownership: town and spa house / lighthouse and pavilion / promenade, beach, sea and pier.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly
from repair_kielce_base_v2 import sticker

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/sopot-molo-local-intake-cee3d1249fe53fdd/master.png'
# trees that leave BASE: outline of the crown, trunk polygon
CUT = [([(272, 500), (296, 428), (344, 424), (390, 452), (392, 505), (350, 548), (306, 545)], [(326, 594), (325, 520), (329, 490), (337, 490), (339, 525), (343, 594)]),
       ([(396, 500), (404, 440), (430, 420), (470, 405), (520, 405), (560, 405), (580, 440), (576, 480), (548, 545), (500, 556), (440, 548)], [(454, 566), (446, 505), (430, 480), (447, 482), (462, 540), (470, 480), (480, 440), (486, 442), (482, 500), (484, 566)]),
       ([(500, 470), (580, 440), (576, 480), (548, 545), (500, 556)], [(508, 594), (512, 530), (520, 480), (528, 480), (523, 540), (521, 594)]),
       ([(622, 482), (636, 430), (690, 405), (770, 440), (770, 480), (728, 545), (676, 552), (628, 560)], [(690, 594), (691, 550), (672, 480), (681, 480), (696, 530), (714, 480), (724, 480), (706, 552), (706, 594)]),
       ([(924, 480), (930, 425), (985, 405), (1038, 425), (1036, 470), (1006, 500), (960, 500)], [(972, 500), (970, 470), (980, 470), (986, 500)]),
       ([(1182, 505), (1186, 440), (1230, 424), (1270, 430), (1294, 470), (1292, 490), (1246, 494), (1210, 500)], [(1222, 494), (1212, 478), (1222, 474), (1232, 484), (1230, 440), (1238, 440), (1246, 478), (1252, 480), (1244, 494)]),
       ([(1460, 500), (1462, 420), (1500, 398), (1560, 392), (1640, 412), (1644, 470), (1630, 494), (1590, 514), (1520, 518), (1500, 516)], [(1524, 520), (1508, 482), (1520, 478), (1530, 494), (1534, 440), (1544, 440), (1550, 500), (1562, 470), (1568, 474), (1552, 520)]),
       ([(1540, 500), (1560, 392), (1640, 412), (1644, 470), (1630, 494), (1590, 514)], [(1570, 516), (1566, 470), (1574, 440), (1582, 442), (1580, 480), (1600, 460), (1606, 464), (1588, 516)])]
RIDGE = ([0, 60, 105, 240, 276, 344, 396, 448, 482, 551, 573, 593, 640, 693, 760, 793, 820, 890, 927, 977, 1027, 1100, 1160], [469, 467, 469, 486, 487, 487, 480, 476, 470, 465, 466, 460, 466, 467, 474, 464, 458, 455, 460, 457, 460, 466, 470])
PIER = [(1232, 745), (1236, 655), (1252, 655), (1432, 536), (1462, 517), (1575, 516), (1672, 476), (1672, 941), (1430, 941), (1430, 800), (1240, 800)]
MAIN = [(676, 590), (676, 531), (700, 528), (742, 499), (820, 499), (822, 180), (892, 180), (893, 499), (914, 497), (972, 497), (1036, 452), (1125, 448), (1206, 492), (1230, 489), (1320, 484), (1340, 494), (1404, 528), (1396, 534), (1396, 592), (1396, 606), (676, 606)]
LAMPS = [(204, 601, 60), (404, 601, 60), (606, 601, 60), (770, 602, 61), (1000, 602, 61), (1166, 602, 61), (1310, 602, 61)]
BIG = (1592, 588, 366)                                                    # pier lamp: pole x, hidden foot y, height


def tiles(c, seed):
    """Red roof texture of our own spa house, mirrored to any size."""
    t = c[386:402, 1268:1352]; t = np.concatenate([t, t[::-1]], 0); t = np.concatenate([t, t[:, ::-1]], 1); return t[(Y.astype(int)) % t.shape[0], (X.astype(int) + seed) % t.shape[1]]


def church(c, al):
    z = poly([(100, 300), (152, 300), (152, 437), (100, 437)], 0); al = al * (1 - z); br, sd, dk = (158, 92, 66), (112, 66, 54), (74, 44, 38); cr, gr, gd = (206, 186, 160), (92, 140, 118), (58, 98, 86)
    it = [('p', [(118, 412), (126, 404), (140, 409), (143, 437), (132, 437)], (150, 72, 50)), ('p', [(132.6, 438), (132.6, 431), (137.8, 409), (143, 431), (143, 438)], sd), ('p', [(107.6, 438), (107.6, 431), (120, 402), (132.6, 431), (132.6, 438)], br)]
    it += [('p', [(107, 431.6), (120, 401), (120, 403.6), (108.2, 432)], cr), ('p', [(133.2, 431.6), (120, 401), (120, 403.6), (132.2, 432)], (176, 150, 126)), ('p', [(132.4, 431.6), (137.8, 408), (137.8, 410.4), (133.2, 432)], (150, 118, 100)), ('p', [(143.4, 431.6), (137.8, 408), (137.8, 410.4), (142.6, 432)], (120, 90, 78))]
    for x, t in ((113.6, 424), (118.3, 415), (122.2, 415), (126.6, 424)): it += [('r', (x - 1.1, t, x + 1.1, 434), cr), ('r', (x - .45, t + 3, x + .45, 434), dk)]
    it += [('r', (136, 420, 137.3, 434), (150, 124, 106)), ('r', (138.8, 420, 140, 434), (150, 124, 106)), ('r', (107.4, 435.4, 143, 437.4), (184, 158, 132))]
    it += [('r', (122.6, 396, 129.4, 406), gd), ('r', (123.4, 397.4, 125.2, 404), (40, 52, 50)), ('r', (126.4, 397.4, 128.2, 404), (36, 46, 46)), ('p', [(121.4, 396.6), (126, 378), (130.6, 396.6)], gd), ('p', [(121.4, 396.6), (126, 378), (125.4, 396.6)], gr), ('r', (125.6, 370, 126.4, 380), (52, 60, 58)), ('r', (124.2, 373, 127.8, 373.8), (52, 60, 58))]
    return sticker(c, al, 100, 366, 150, 439, it, seed=41)


def spa(c, al):
    t = tiles(c, 0); keep = poly([(1360, 400), (1368, 394), (1380, 383), (1392, 373), (1412, 364), (1434, 360), (1456, 363), (1473, 368), (1490, 380), (1500, 386), (1521, 391), (1530, 400)], 0)      # curved front gable stays
    z = poly([(1376, 290), (1524, 290), (1524, 384), (1498, 384), (1376, 384)], 0) * (1 - keep); al = al * (1 - z); g = lum(t) / lum(t).mean()
    def face(p, col): nonlocal c, al; a = poly(p, .3) * (1 - keep); v = np.array(col, np.float32) * (.55 + .45 * g) * (1 + .03 * noise(1.2, 45))[..., None]; c = np.where((a > 0)[..., None], (v * a[..., None] + c * (al * (1 - a))[..., None]) / np.maximum(a + al * (1 - a), 1e-3)[..., None], c); al = a + al * (1 - a)
    face([(1488, 356), (1530, 356), (1530, 396), (1498, 396)], (138, 62, 44)); face([(1379, 387), (1412, 342), (1470, 342), (1488, 387)], (166, 76, 50)); face([(1470, 342), (1496, 342), (1522, 392), (1488, 387)], (136, 62, 44))
    wl, ws, gl = (232, 224, 206), (190, 184, 172), (78, 92, 104); it = [('r', (1413, 326, 1471, 343), wl), ('p', [(1471, 326), (1495, 327), (1495, 343), (1471, 343)], ws), ('r', (1411, 341.6, 1497, 343.6), (206, 198, 182))]
    for i in range(8): x = 1415.4 + 7 * i; it += [('r', (x, 329, x + 5, 339.6), gl), ('r', (x, 329, x + 5, 331.4), (52, 62, 72)), ('r', (x + 2.2, 329, x + 2.8, 339.6), wl)]
    for i in range(4): x = 1473.4 + 5.4 * i; it += [('r', (x, 329.4, x + 3.6, 339.8), (62, 74, 86))]
    c, al = sticker(c, al, 1405, 322, 1505, 346, it, seed=42)
    face([(1404, 327), (1450, 284), (1473, 327)], (176, 82, 54)); face([(1450, 284), (1504, 328), (1473, 327)], (140, 64, 46))
    it = [('p', [(1403, 326.4), (1504.6, 327.2), (1504.6, 328.8), (1403, 328.4)], (120, 112, 100)), ('r', (1449.2, 266, 1450.6, 286), (88, 94, 92)), ('e', (1447.8, 277, 1452, 281), (120, 150, 132)), ('p', [(1449.6, 284), (1450.8, 284), (1474, 327), (1472, 327)], (196, 108, 78))]; return sticker(c, al, 1400, 264, 1508, 330, it, seed=43)


def lamp(c, al, x, f, h, seed):
    """Promenade lamp: white post with two hanging globes."""
    k = h / 60.; t = f - h; w, s, d = (226, 227, 222), (166, 170, 170), (86, 92, 94); it = [('r', (x - 1.1 * k, t + 5 * k, x + 1.1 * k, f), s), ('r', (x - 1.1 * k, t + 5 * k, x + .1 * k, f), w), ('r', (x - 1.8 * k, f - 9 * k, x + 1.8 * k, f), w), ('e', (x - 1.5 * k, t + 2.4 * k, x + 1.5 * k, t + 5.6 * k), w)]
    for m in (-1, 1):
        a = np.linspace(0, np.pi, 14); o = [(x + m * (4 - 4 * np.cos(q)) * k, t + 5 * k - 5 * np.sin(q) * k) for q in a]; i = [(x + m * (4 - 3.1 * np.cos(q)) * k, t + 5 * k - 4.1 * np.sin(q) * k) for q in a]; gx = x + m * 8 * k
        it += [('p', o + i[::-1], w if m < 0 else s), ('r', (gx - 1.5 * k, t + 4.6 * k, gx + 1.5 * k, t + 6.2 * k), d), ('e', (gx - 3 * k, t + 5.6 * k, gx + 3 * k, t + 11.6 * k), (196, 202, 202)), ('e', (gx - 2.2 * k, t + 6 * k, gx + 1 * k, t + 9.4 * k), (228, 231, 228))]
    return sticker(c, al, x - 13 * k, t - 2, x + 13 * k, f + 1, it, seed=seed)


def globes():
    o = []
    for x, f, h in LAMPS: k = h / 60.; o += [(x + m * 8 * k, f - h + 8.6 * k, 3 * k) for m in (-1, 1)]
    return o + [(BIG[0] - 50, BIG[1] - BIG[2] + 49, 14.)]


def pier_lamp(c, al):
    """Tall grey-blue crook lamp of the pier with a hanging glass globe. It stands on the deck behind the near rail."""
    x, f, h = BIG; t = f - h; lt, md, dk = (206, 212, 214), (150, 160, 166), (92, 102, 110); a = np.linspace(0, np.pi, 40); R, r = 27.4, 22.6; cx = x - 25; top = t + 28
    tube = lambda p, q, col: ('p', [(cx + p * np.cos(z), top - p * np.sin(z)) for z in a] + [(cx + q * np.cos(z), top - q * np.sin(z)) for z in a[::-1]], col); gx, gy, gr = globes()[-1]
    it = [('r', (x - 2.4, top - .5, x + 2.4, f), dk), ('r', (x - 2.4, top - .5, x + 1.2, f), md), ('r', (x - 1.8, top - .5, x - .2, f), lt), tube(R, r, dk), tube(R - .6, r + 1.2, md), tube(R - 1.2, r + 2.6, lt)]
    it += [('r', (x - 4.6, f - 170, x + 4.6, f), dk), ('r', (x - 4.6, f - 170, x + 2.4, f), md), ('r', (x - 3.4, f - 170, x - .6, f), lt), ('r', (x - 5.6, f - 173, x + 5.6, f - 169), md), ('r', (x - 3.6, top + 18, x + 3.6, top + 20.6), md)]
    it += [('p', [(gx - 7, gy - gr + 2.6), (gx - 4, gy - gr - 6), (gx + 4, gy - gr - 6), (gx + 7, gy - gr + 2.6)], dk), ('p', [(gx - 6, gy - gr + 1.8), (gx - 3.4, gy - gr - 5.4), (gx, gy - gr - 5.4), (gx + 1, gy - gr + 1.8)], md), ('e', (gx - gr, gy - gr, gx + gr, gy + gr), (150, 158, 160)), ('e', (gx - gr + .9, gy - gr + .9, gx + gr - .9, gy + gr - .9), (190, 197, 197)), ('e', (gx - 11, gy - 11.4, gx + 6, gy + 6), (208, 213, 211)), ('e', (gx - 8, gy - 9, gx - 1, gy - 2), (232, 234, 230)), ('p', [(gx - 6.4, gy - gr + 1.4), (gx + 6.4, gy - gr + 1.4), (gx + 5, gy - gr + 4), (gx - 5, gy - gr + 4)], dk)]
    return sticker(np.zeros_like(c), np.zeros_like(al), x - 72, t - 4, x + 10, f, it, seed=60)


def patcher(c):
    """Copy whole clean pieces of the same master: target box, then shift or mirror axis of the source."""
    def put(x0, x1, y0, y1, dx=0, dy=0., flip=None, f=1.5, mask=1.):
        xs, ys = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); sx = 2 * flip - xs if flip else xs + dx; v = np.dstack([ndi.map_coordinates(c[..., i], [ys + dy, sx], order=1) for i in range(3)])
        w = np.minimum(np.clip((np.minimum(xs - x0, x1 - 1 - xs) + 1) / f, 0, 1), np.clip((np.minimum(ys - y0, y1 - 1 - ys) + 1) / f, 0, 1))[..., None]; w = w * (mask if np.isscalar(mask) else mask[y0:y1, x0:x1, None]); c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - w) + v * w
    return put


def wings(c):
    """Spa house behind the taken-out trees: whole window bays repeated from the clean part of the same wing."""
    o = c.copy(); put = patcher(o); rng = np.random.default_rng(5)
    def wall(x0, x1, y0, y1, u0, u1, k=1.): o[y0:y1, x0:x1] = o[y0:y1, u0:u1].mean(1)[:, None] * k + 1.6 * rng.normal(0, 1, (y1 - y0, x1 - x0, 1))
    wall(1187, 1292, 437, 468, 1167, 1171); o[466:498, 1187:1292] = o[462:466, 1187:1292].mean(0) + 1.6 * rng.normal(0, 1, (32, 105, 1))
    for x in (1202, 1226, 1252): put(x - 9, x + 9, 437, 468, 1179 - x); put(x - 9, x + 9, 471, 496, 0, -32)
    put(1262, 1292, 432, 496, 27, -.6); o[437:496, 1243:1261] *= .95
    put(1462, 1506, 396, 457, flip=1436.6); put(1447, 1481, 456, 500, -33); put(1481, 1498, 456, 517, flip=1432.5); put(1447, 1481, 498, 517, -33); wall(1497, 1520, 457, 517, 1493, 1496, .92); wall(1505, 1520, 395, 457, 1501, 1504, .92)
    wall(1628, 1642, 412, 484, 1664, 1669)
    for x in (1612, 1573, 1535): d = (1650 - x) * .022; put(x - 20, x + 19, 388, 486, 1650 - x, -d); put(x - 20, x + 19, 484, 519, 0, -33.)
    keep = np.maximum(poly(MAIN, 0), poly(PIER, 0))[..., None]; return o * (1 - keep) + c * keep


def town(c, al):
    """Villas and park behind the taken-out trees: clean halves mirrored, bare thicket of the same park between them."""
    put = patcher(c); low = (Y > np.interp(X[0], *RIDGE)[None] + 5) * (1 - poly([(432, 610), (432, 575), (458, 565), (484, 575), (484, 610)], 0)); free = low * (1 - poly(MAIN, 0))
    put(687, 748, 474, 520, flip=747.5, f=5, mask=free); put(272, 306, 474, 580, 330, f=6, mask=low); put(302, 340, 474, 580, 297, f=6, mask=low); put(337, 384, 482, 580, flip=386, f=5, mask=low); put(438, 480, 470, 580, flip=534.5, f=6, mask=low); put(474, 508, 470, 580, 126, f=6, mask=low); put(502, 553, 478, 580, flip=553, f=4, mask=low); put(628, 656, 470, 580, flip=629, f=5, mask=low); put(650, 690, 470, 580, -48, f=6, mask=free)
    put(681, 711, 531, 591, 30.4); t = tiles(c, 9); g = lum(t) / lum(t).mean(); c[:] = mix(c, np.array([176, 80, 54], np.float32) * (.55 + .45 * g), poly([(677, 530.5), (741, 499.6), (748, 499.6), (746, 511), (738, 530.5)], .5)); c[:] = mix(c, (206, 122, 92), poly([(677, 530), (741, 499.2), (742, 500.6), (680, 530)], .3) * .7); return c


def untree(c, al):
    """Take the large trees out: sky opens again, wood closes the ridge, thin boughs before walls are filled from the wall beside them."""
    lu = lum(c)[..., 0]; crown = np.maximum.reduce([poly(p, 0) for p, _ in CUT]) > .5; stem = np.maximum.reduce([poly(q, 0) for _, q in CUT]) > .5; ry = np.interp(X[0], *RIDGE)[None] + 1.7 * noise(3.2, 51)[300][None] + .7 * noise(1.3, 52)[300][None]
    solid = np.maximum(poly([(503, 480), (513, 446), (522, 480)], 0), poly([(1036, 452), (1125, 448), (1206, 492), (972, 500)], 0)) > .3; hotel = X > 1158
    sky = crown & (Y < ry) & ~solid & ~hotel; al = np.where(sky, 0, al); c0 = c.copy()
    hat = cv2.morphologyEx(lu.astype(np.float32), cv2.MORPH_CLOSE, np.ones((7, 7))) - lu
    win = c[..., 2] > c[..., 0] - 3                                                                  # blue window glass stays
    m = (crown & (hat > 17) & (lu < 130) & ~win & ~hotel) | (stem & ~hotel); m = ndi.binary_dilation(m, np.ones((2, 2))) & ~sky; f = cv2.inpaint(c.clip(0, 255).astype(np.uint8), m.astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32); f += (noise(.8, 53) * 3)[..., None] * m[..., None]
    band = crown & ~hotel & (Y >= ry) & ~solid & (Y < ry + 24); wood = np.array([84, 86, 90]) + (noise(1.2, 54) * 5 + noise(3, 55) * 6)[..., None] * [1, 1, 1.05]; hole = band & ((al < .97) | (Y < ry + 6)); f = mix(f, wood, cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.2) * (Y >= ry - 1)); al = np.where(band, np.maximum(al, np.clip((Y - ry) / 2.2, 0, 1)), al)
    f = np.where(hotel[..., None], wings(c0), town(f, al)); return f, al, crown


def build():
    c = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32); f, al = matte(c); al = np.where(Y > 560, 1, al); f = np.where((Y > 560)[..., None], c, f); f, al, crown = untree(f, al); f, al = church(f, al); f, al = spa(f, al)
    # colour casts of the key: magenta in the cupola and the wood, green on chimneys and the tower edge; copper roofs stay green
    ex = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1] - 3, 0, None) * (Y < 560); f[..., 0] -= ex; f[..., 2] -= ex; copper = np.maximum(poly([(812, 335), (846, 215), (866, 215), (900, 335)], 0), poly([(118, 366), (134, 366), (134, 410), (118, 410)], 0)) > .5; gx = np.clip(f[..., 1] - np.maximum(f[..., 0], f[..., 2]) - 2, 0, None) * (Y < 540) * ~copper; f[..., 1] -= gx
    cup = poly([(850, 229), (862.6, 229), (862.6, 245), (850, 245)], .4) * np.clip((lum(f)[..., 0] - 40) / 60, 0, 1); f = mix(f, lum(f) * np.array([.52, .60, .58]), cup * .8)
    pier = poly(PIER, 0) > .5; own = np.where(al > 0, 1, 0); main = (poly(MAIN, 0) > .5) | ((al > 0) & (X > 816) & (X < 896) & (Y < 500)); g0 = lum(f)[..., 0]; main &= ~((Y > 440) & (Y < 499) & ((X < 826) | (X > 889)) & (X > 810) & (X < 900) & (g0 < 118) & (f[..., 0] - f[..., 2] < 34)); own[main & (al > 0)] = 2; low = Y > np.where((X > 676) & (X < 1396), 592, 588); own[low | pier] = 3
    # fence posts, shrubs and the kiosk rise above that line
    lu = lum(f)[..., 0]; bush = (Y > 566) & (Y < 612) & (f[..., 0] - f[..., 2] > 34) & (lu < 128) & (Y > np.where((X > 520) & (X < 640), 578, np.where(X < 676, 581, 580))); bush = ndi.binary_opening(ndi.binary_closing(bush, np.ones((3, 5))), np.ones((3, 3))); lab, _ = ndi.label(bush); sz = np.bincount(lab.ravel()); sz[0] = 0; bush = np.isin(lab, np.flatnonzero(sz > 110)) & (poly([(432, 612), (432, 574), (458, 564), (486, 574), (486, 612)], 0) < .5) & (Y < 610); bush &= ~pier & ~((X > 676) & (X < 690) & (Y < 584)); own[bush] = 3; own[(poly([(434, 607), (434, 576), (458, 566), (482, 576), (482, 607)], 0) > .5)] = 3
    for i, v in enumerate(LAMPS): e, z = lamp(np.zeros_like(f), np.zeros_like(al), *v, 61 + i); f = np.where((z > 0)[..., None], (e * z[..., None] + f * (al * (1 - z))[..., None]) / np.maximum(z + al * (1 - z), 1e-3)[..., None], f); al = z + al * (1 - z); own[(z > .3)] = 3
    e, z = pier_lamp(f, al); rail = pier & (Y > np.interp(X, [1462, 1575, 1672], [516, 516, 477])); z = z * ~rail; f = np.where((z > 0)[..., None], (e * z[..., None] + f * (al * (1 - z))[..., None]) / np.maximum(z + al * (1 - z), 1e-3)[..., None], f); al = z + al * (1 - z); own[(z > .3) | ((z > 0) & (own == 0))] = 3
    al = np.where(al < .06, 0, np.where(al > .96, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); own[(al > 0) & (own == 0)] = 1
    m = np.dstack([f, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0
    b = m[..., :3].astype(np.float32); d = b[..., 2] - b[..., 0]; line = np.interp(X, [0, 830, 1240, 1430, 1672], [684, 692, 704, 706, 706]); dry = (Y < line) | (pier & ((d < -5) | (b.mean(2) > 142) | (Y < np.interp(X, [1300, 1432, 1672], [690, 662, 662])))) | poly([(1440, 662), (1672, 662), (1672, 720), (1600, 726), (1520, 690)], 0).astype(bool)
    dry = ndi.binary_opening(np.pad(ndi.binary_closing(np.pad(dry, 6, mode='edge'), np.ones((3, 3))), 0), np.ones((6, 3)))[6:-6, 6:-6]; lab, _ = ndi.label(dry); sz = np.bincount(lab.ravel()); sz[0] = 0; dry = np.isin(lab, np.flatnonzero(sz > 5000)) | (np.isin(lab, np.flatnonzero(sz > 700)) & (Y < 800)); sea = ~dry & (own == 3); sand = pier & (Y > 586) & (Y < 704) & (X < 1442) & (b[..., 0] - b[..., 2] > 44) & (b.mean(2) > 112)
    return m, own.astype(np.uint8), dict(pier=pier, sea=sea, bush=bush, lamp=z, deck=(own == 3) & ((pier & ~sea & ~sand) | (z > 0)))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    v = np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]; v[ex['sea']] = [20, 60, 200]; v[ex['bush']] = [255, 255, 0]; Image.fromarray(v).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
