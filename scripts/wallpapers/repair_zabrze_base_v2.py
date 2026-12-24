#!/usr/bin/env python3
"""Zabrze, water tower in Zamoyskiego Street, BASE V2. The generated master had a wrong roof, plinth and lift, so the tower itself is cut out of an openly licensed photograph.

Photo: Gabriel Wilk, "Zabrze Zamoyskiego wieza cisnien 02", 2022, CC BY-SA 4.0, https://commons.wikimedia.org/wiki/File:Zabrze_Zamoyskiego_wie%C5%BCa_ci%C5%9Bnie%C5%84_02.jpg
Changes: sky and surroundings removed (true alpha, also under the tank), young tree, stakes, lamp post, people, signs, papers and grasses in front of the walls taken out,
hidden wall feet rebuilt from the brick beside them, sky-blue reflections in the glass toned down, side face of the lift shaft repainted, shadows opened slightly, scaled to 80 %.
Lawn: our own Gliwice BASE. Gravel paths, bed edging, lamps, hedge and distant town: project material. BASE architecture and everything composed from it is therefore CC BY-SA 4.0.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, mix, noise, poly
from repair_kielce_base_v2 import sticker

REPO = Path(__file__).resolve().parents[2]
PHOTO = REPO / 'assets/wallpapers/candidates/zabrze-base-v2-20261224/source-tower-gabriel-wilk-cc-by-sa-4.0-960.jpg'
LAWN = REPO / 'assets/wallpapers/scenes/gliwice-radiostacja/terrain_near.png'
HEDGE = REPO / 'assets/wallpapers/scenes/mszczonow-kosciol/terrain_far.png'
S, OX, OY, HZ, HB = .8, 372, -78, 814., 841.                          # photo -> frame, horizon, foot of the hedge
PW, PH = 960, 1280
PY, PX = np.mgrid[0:PH, 0:PW].astype(np.float32)
P = lambda x, y: (x * S + OX, y * S + OY)                             # photo point in the frame
SHAFT = [(709.5, 316), (908, 257), (925, 367), (924, 500), (921, 640), (918.5, 800), (915.5, 1000), (912.5, 1158), (640, 1158), (628, 1100), (627, 862), (637, 859), (706, 852), (706.5, 590)]
LINK = [(622, 372), (709.5, 345), (708, 541), (660, 551), (679, 534), (640, 465)]          # glazed bridge at the tank
OUT = [(181, 246), (187, 246), (226, 231), (300, 202), (310, 204), (312, 206), (365, 179), (370, 171), (375, 176), (385, 168), (412, 164), (437, 171), (456, 187), (463, 197), (560, 228), (584, 239), (588, 232), (592, 240), (596, 254), (610, 284), (629, 295), (643, 321), (722.5, 297.5), (722.5, 270.5), (901, 214.5), (906, 255), (908, 257), (925, 367), (924, 500), (921, 640), (918.5, 800), (915.5, 1000), (912.5, 1158),
       (128.5, 1158), (132, 1120), (134.5, 1100), (136.5, 1080), (138.7, 1060), (140.5, 1040), (146, 1000), (149, 980), (150, 972), (145, 967), (144.5, 961), (151, 957), (153, 900), (160, 862), (163, 820), (166, 780), (169, 740), (172, 700), (172.7, 660), (172, 614), (118, 583), (118, 574), (127, 458.5), (150, 441)]
LOUVRE = [(645, 321), (722.5, 297.5), (722.5, 270.5), (901, 214.5), (906, 255), (712, 315), (709, 343), (622, 372), (624, 335)]
GAP = [(643.3, 620), (662, 603), (706.3, 591), (706.3, 851.5), (656.5, 855), (655, 836), (647, 740)]   # sky between the pier and the lift
HOLES = [(257, 678, 270, 832), (319, 694, 336, 822), (488, 690, 523, 822)]


def pp(p, k=4):
    im = Image.new('L', (PW * k, PH * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in p], fill=255); return np.asarray(im.resize((PW, PH), Image.BOX), np.float32) / 255


def clean(c):
    """Everything that stands in front of the walls is taken out at photo scale."""
    c = c.copy()
    def paint(m, r=3):
        m = ndi.binary_dilation(m).astype(np.uint8); return cv2.inpaint(c.clip(0, 255).astype(np.uint8), m * 255, r, cv2.INPAINT_TELEA).astype(np.float32)
    def move(x0, y0, x1, y1, dx, dy, f=3):
        n, k = np.arange(x1 - x0), np.arange(y1 - y0); w = np.minimum(np.clip((np.minimum(n, n[::-1]) + 1) / f, 0, 1)[None], np.clip((np.minimum(k, k[::-1]) + 1) / f, 0, 1)[:, None])[..., None]; c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - w) + src[y0 + dy:y1 + dy, x0 + dx:x1 + dx] * w
    def mirror(x0, x1, y0, y1=1160):
        for y in range(y0, y1): c[y, x0:x1] = c[2 * y0 - 1 - y, x0:x1]
    g = lum(c)[..., 0]; r = lambda x0, y0, x1, y1: (PX >= x0) & (PX < x1) & (PY >= y0) & (PY < y1)
    # bright papers in the windows, signs, cameras, house number
    m = (r(228, 950, 280, 1100) & (g > 128) & ((c[..., 0] - c[..., 2]) < 42) & (r(257, 985, 272, 1009) | r(260, 1076, 273, 1094))) | r(428, 1043, 435, 1054) | r(319, 1045, 326, 1054) | r(542, 1048, 549, 1057) | r(461, 1103, 469, 1116) | r(485, 1122, 491, 1131) | r(538, 1109, 548, 1117) | (r(507, 1111, 519, 1131) & (g > 90)) | r(511, 1077, 521, 1084) | r(188, 655, 195, 668)
    c = paint(m)
    # young tree in front of the left face: wall between the windows laid anew from the clean brick beside them, cornice from the columns next to each branch
    src = c.copy(); move(208, 910, 219, 944, 12, -1); move(254, 908, 264, 944, 13, -1); tile = c[986:1042, 313:344]; up = c[852:906, 318:343]
    def lay(t, x0, y0, x1, y1, f=2):
        t = np.concatenate([t, t[:, ::-1]], 1); t = np.concatenate([t, t[::-1]], 0); yy, xx = np.mgrid[y0:y1, x0:x1]; v = t[yy % t.shape[0], (xx + 9 * (yy // t.shape[0] % 3)) % t.shape[1]] * (1 + .025 * wide[y0:y1, x0:x1, None]); n, k = np.arange(x1 - x0), np.arange(y1 - y0); w = np.minimum(np.clip((np.minimum(n, n[::-1]) + 1) / f, 0, 1)[None], np.clip((np.minimum(k, k[::-1]) + 1) / f, 0, 1)[:, None])[..., None]; c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - w) + v * w
    wide = ndi.gaussian_filter(np.random.default_rng(97).normal(0, 1, (PH, PW)), 9); wide /= wide.std()
    lay(up, 197, 852, 226, 910); lay(tile, 197, 944, 225, 1104); lay(tile, 223, 1012, 296, 1044); lay(tile, 246, 960, 254, 1014); lay(tile, 281, 980, 287, 1014); lay(tile, 243, 1052, 251, 1100); lay(tile, 312, 1050, 320, 1100)
    src = c.copy(); move(224, 949, 249, 1015, 62, -5); move(218, 1044, 246, 1100, 32, -1); src = c.copy(); move(285, 1042, 313, 1098, -33, 1)
    src = c.copy(); move(296, 1006, 316, 1042, 22, 0); move(309, 1040, 317, 1100, 12, 0)
    cellar = src[1132:1158, 252:277].copy(); lay(tile, 197, 1099, 346, 1163, 1)
    for x in (220, 252, 285): c[1132:1158, x:x + 25] = cellar
    # left pier and its rain pipe: the rows 70 px higher, following the batter of the pier
    d = np.interp(PX, [130, 187], [7.3, 0]); q = np.dstack([ndi.map_coordinates(src[..., i], [PY[1086:1160, 120:200] - 71, PX[1086:1160, 120:200] + d[1086:1160, 120:200]], order=1) for i in range(3)]); w = np.clip((PY[1086:1160, 120:200] - 1086) / 3, 0, 1)[..., None]; c[1086:1160, 120:200] = c[1086:1160, 120:200] * (1 - w) + q * w
    src = c.copy(); move(345, 1112, 392, 1162, 0, -48); mirror(392, 495, 1133); mirror(495, 530, 1139); mirror(530, 606, 1150); mirror(606, 640, 1111); mirror(640, 718, 1108); mirror(718, 772, 1106); mirror(772, 785, 1106); mirror(785, 820, 1134); mirror(820, 846, 1110); src = c.copy(); move(844, 1118, 858, 1160, 0, -42)
    red = r(715, 1060, 760, 1160) & (c[..., 0] > c[..., 1] + 12); c[red] = lum(c)[red] * [.8, .84, .8]; dark = np.clip((PY - 1104) / 12, 0, 1) * ((PX > 640) & (PX < 846)); c = c * (1 - .42 * dark)[..., None]
    c[1157:1162] = c[1155:1156]; pl = np.clip((PY - 1151.5), 0, 1) * (((PX > 128) & (PX < 192)) | ((PX > 197) & (PX < 392)) | ((PX > 408) & (PX < 495)) | ((PX > 531) & (PX < 632))); return mix(c, lum(c) * np.array([.62, .61, .60]), pl * .85)


def tower():
    """RGB and alpha of the tower in the frame."""
    p = np.asarray(Image.open(PHOTO).convert('RGB')).astype(np.float32); sky = np.array([np.median(p[y, 5:100], 0) if y < 840 else np.median(p[835, 5:100], 0) for y in range(PH)]); sky = ndi.gaussian_filter1d(sky, 6, axis=0)[:, None]
    c = clean(p); full, inn = pp(OUT), pp(OUT) - 0; gl = np.maximum(pp(SHAFT), pp(LINK)); lv = pp(LOUVRE); gap = pp(GAP); a = full * (1 - gap)
    k = np.clip((p[..., 2] - p[..., 0]) / (sky[..., 2] - sky[..., 0]), 0, 1.2); far = np.abs(p - sky).max(2); key = np.where(p[..., 2] > p[..., 1] + 18, np.clip((k - .10) / .74, 0, 1), 0); edge = ndi.distance_transform_edt(a > .5) < 7; hole = np.zeros_like(a)
    for x0, y0, x1, y1 in HOLES: hole[y0:y1, x0:x1] = 1
    z = ((edge & (gl < .01) & (lv < .01) & (PY < 840)) | (hole > 0)); a = np.where(z, a * (1 - key), a); a = np.where(a < .06, 0, np.where(a > .94, 1, a))
    b = np.where(z & (a < 1), a, 1)[..., None]; f = np.where(b < 1, np.clip((c - (1 - b) * sky) / np.maximum(b, .15), 0, 255), c); ex = np.clip(f[..., 2] - np.maximum(f[..., 0], f[..., 1]) - 4, 0, None) * ndi.binary_dilation(z & (a < 1), iterations=2); f = f - ex[..., None] * np.array([0, .3, 1])
    ng = 1 - np.clip(gl, 0, 1); f = mix(f, lum(f) * np.array([.96, 1.0, 1.02]), lv * .85); top = np.maximum(f[..., 0], f[..., 1]) + 12; f[..., 2] = np.where(f[..., 2] > top, f[..., 2] * (1 - ng) + (top + .25 * (f[..., 2] - top)) * ng, f[..., 2])
    # glass: less of that day's blue sky; side face of the shaft repainted
    f = mix(f, lum(f) * np.array([.93, 1.0, 1.045]) * .93, np.clip(gl * 1.0, 0, 1) * .68 * (np.clip((f[..., 2] - f[..., 0]) / 25, 0, 1))); side = pp([(907.3, 257), (925, 367), (924, 500), (921, 640), (918.5, 800), (915.5, 1000), (912.5, 1160), (903, 1160), (902, 860), (904, 560)])
    t = np.clip((PY - 260) / 900, 0, 1)[..., None]; v = np.array([84, 104, 122.]) * (1 - t) + np.array([62, 74, 80.]) * t; v = v * (1 + .10 * np.sin(PY / 47.)[..., None])
    for i in range(19):
        y0 = 285 + i * 47.4; ln = np.clip(1.3 - np.abs(PY - y0 - (PX - 905) * (4.4 - .20 * i)) / 1.5, 0, 1); v = mix(v, (34, 40, 48), ln * .8)
    f = mix(f, v, side); f = mix(f, (40, 46, 54), np.clip(1.4 - np.abs(PX - np.interp(PY, [257, 560, 860, 1160], [907.6, 904, 902, 902.5])), 0, 1) * (PY > 257) * .8)
    # open the blocked shadows, calm the noon contrast
    g = lum(f); f = f + np.array([15, 13.5, 13.]) * np.clip(1 - g / 70, 0, 1); f = np.where(g > 150, 150 + (f - 150) * .88, f); g = lum(f); brick = np.clip((f[..., 0] - f[..., 2] - 30) / 30, 0, 1); f = mix(f, g * .16 + f * .84, brick); f = f * .97
    a = a * (PY < 1159); q = np.dstack([f * a[..., None], a]); w, h = round(PW * S), round(PH * S); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA); o = np.zeros((H, W, 4), np.float32); y0 = -OY; n = min(h - y0, H); o[0:n, OX:OX + w] = q[y0:y0 + n]
    al = np.clip(o[..., 3], 0, 1); al = np.where(al < .06, 0, np.where(al > .96, 1, al)); return o[..., :3] / np.maximum(o[..., 3], 1e-3)[..., None], al


# --- ground -----------------------------------------------------------------------------------------------------------------
E = lambda cx, cy, rx, ry, n=60: [(cx + rx * np.cos(t), cy + ry * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
PATH = [[(-600, 851), (300, 850), (470, 849), (1120, 849), (1300, 851), (2300, 852), (2300, 860), (1390, 861.5), (1180, 862), (1040, 863.5), (930, 867), (884, 876), (876, 896), (920, 960), (570, 960), (736, 908), (786, 888), (796, 876), (742, 868), (600, 865.5), (430, 864), (200, 863), (-600, 862)]]
BEDS = [[P(128, 1163.5), P(150, 1160.5), P(355, 1159.5), P(377, 1162.5), P(376, 1166.5), P(330, 1168.5), P(140, 1173.5), P(128, 1171)], [P(392, 1163), P(420, 1160.5), P(505, 1160.5), P(527, 1163), P(528, 1169.5), P(505, 1172), P(400, 1172.5), P(391, 1170)],
        [P(572, 1164), P(600, 1160.5), P(850, 1160.5), P(850, 1166), P(720, 1168.5), P(620, 1172), P(580, 1172), P(572, 1169.5)], [P(906, 1161), P(1090, 1161), P(1150, 1162.5), P(1155, 1165.5), P(1090, 1168), P(920, 1167.5), P(905, 1165)]]
LAMPS = [(236, 866, 119), (402, 866, 119), (1212, 865, 117), (1452, 867, 121), (1590, 905, 212)]                              # foot x, foot y, height


def soft(p, n=3):
    for _ in range(n): p = [q for a, b in zip(p, p[1:] + p[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return p


def ground():
    g = np.asarray(Image.open(LAWN).convert('RGBA')).astype(np.float32)[..., :3]; tri = lambda x, a, n: a + n - np.abs((x - a) % (2 * n) - n); u = tri(X + 6 * noise(24, 901), 20, 900); v = np.where(Y > 884, Y, tri(Y, 884, 14) + 0); v = np.where(Y > 884, Y, 884 + (884 - Y) % 24)
    c = cv2.remap(g, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR); k = np.clip((884 - Y) / 40, 0, 1)[..., None]; bl = cv2.GaussianBlur(c, (0, 0), 1.6); c = c * (1 - .7 * k) + bl * .7 * k; c = c * (1 - .06 * k) + 5 * k; d = np.clip((Y - HZ) / 60, .1, 2.2)
    m = np.maximum.reduce([poly(soft(p), .35) for p in PATH]); fine = noise(.7, 902) * 4.2 * np.clip(d, .4, 1.4) + noise(2.4, 903) * 2.4 + noise(30, 904) * 2.6; gr = np.array([186, 180, 168.]) + fine[..., None] * np.array([1, .98, .92]); e = np.clip(cv2.GaussianBlur(m, (0, 0), 1.6) * 2 - 1, 0, 1); gr = gr * (.90 + .10 * e)[..., None]
    kerb = np.clip(cv2.GaussianBlur(m, (0, 0), 1.1) - m, 0, 1); c = c * (1 - .5 * np.clip(kerb * 2, 0, 1))[..., None]; c = mix(c, gr, m)
    bed = np.zeros((H, W), np.float32)
    for i, b in enumerate(BEDS):                                       # soil with a low rust-coloured steel edge, as in the photo
        z = poly(b, .3); dn = np.roll(z, -1, 0) * 0 + z; edge = np.clip(z - np.roll(z, -3, 0), 0, 1); up = np.clip(np.roll(z, 2, 0) - z, 0, 1); c = c * (1 - .30 * np.roll(up, 1, 0))[..., None]; soil = np.array([82, 66, 52.]) + (noise(.8, 910 + i) * 7 + noise(2, 915 + i) * 5)[..., None]; c = mix(c, soil, z); c = mix(c, np.array([136, 74, 52.]) + (noise(3, 920 + i) * 5)[..., None], edge * z); bed = np.maximum(bed, z)
    sh = np.clip(1 - np.abs(Y - 849) / 3.2, 0, 1) * ((X > 470) & (X < 1106)); return c * (1 - .30 * sh)[..., None], m, bed


def lamp(c, al, x, f, h, seed):
    """Slim black post, glass cylinder under a flat disc, as in the photo."""
    k = h / 212.; t = f - h; dk, md, lt = (36, 40, 43), (62, 69, 73), (112, 120, 124); w = max(2.3 * k, .85); r = lambda y0, y1, q: [('r', (x - q, y0, x + q, y1), dk), ('r', (x - q * .7, y0, x - q * .05, y1), md), ('r', (x - q * .5, y0, x - q * .2, y1), lt)]
    it = r(t + 26 * k, f, w) + r(f - 40 * k, f - 1, max(3.8 * k, 1.2)) + r(f - 2 * k, f + .6, max(6 * k, 1.8)) + [('r', (x - 6.4 * k, t + 4 * k, x + 6.4 * k, t + 27 * k), dk), ('r', (x - 5.4 * k, t + 5 * k, x - .4 * k, t + 25 * k), (208, 212, 209)), ('r', (x + .4 * k, t + 5 * k, x + 5.4 * k, t + 25 * k), (182, 188, 188))]
    it += [('p', [(x - 18 * k, t + 4.6 * k), (x + 18 * k, t + 4.6 * k), (x + 9 * k, t + .8 * k), (x - 9 * k, t + .8 * k)], dk), ('p', [(x - 14 * k, t + 3 * k), (x + 6 * k, t + 3 * k), (x + 3 * k, t + 1.2 * k), (x - 8 * k, t + 1.2 * k)], md)]; return sticker(c, al, x - 20 * k - 2, t - 2, x + 20 * k + 2, f + 3, it, seed=seed)


def glass(i): x, f, h = LAMPS[i]; k = h / 212.; t = f - h; return [(x - 5.4 * k, t + 5 * k), (x + 5.4 * k, t + 5 * k), (x + 5.4 * k, t + 25 * k), (x - 5.4 * k, t + 25 * k)]


HOUSES = [(78, 838, 74, 44, (128, 78, 62), (188, 128, 100), 1), (170, 838, 58, 60, (98, 96, 98), (206, 200, 188), 2), (330, 838, 62, 40, (132, 80, 64), (212, 202, 182), 3), (1232, 838, 60, 46, (96, 92, 94), (190, 132, 104), 4), (1330, 838, 86, 66, (112, 110, 110), (210, 206, 196), 5), (1500, 838, 64, 42, (134, 80, 64), (208, 198, 178), 6), (1598, 838, 70, 52, (102, 98, 98), (192, 134, 106), 7)]


def house(x, y, w, h, roof, wall, seed):
    e = y - .68 * h; R = np.array(roof); it = [('r', (x - w / 2, e - 1, x + w / 2, y), wall), ('p', [(x - w * .53, e), (x - w * .36, y - h), (x + w * .36, y - h), (x + w * .53, e)], R), ('r', (x - w * .5, e, x + w * .5, e + .9), np.array(wall) * .72)] + [('r', (x + w * q, y - h - 3, x + w * q + 3.4, y - h + 3), R * .7) for q in (-.22, .18)]
    n = max(4, int(w / 11))
    for r in (.10, .34):
        for i in range(n): q = x - w * .5 + w * (i + .5) / n; it.append(('r', (q - 1.6, e + r * h, q + 1.6, e + (r + .15) * h), (74, 82, 92)))
    return it


def far():
    e, z = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); n = noise(20, 931)[300] * 3.4 + noise(5, 932)[300] * 1.8 + noise(1.3, 933)[300] * .8; t = 811 - n - 4 * np.sin(X[0] / 170); tex = noise(1.2, 934) * 5 + noise(3.5, 935) * 6; a = np.clip(Y + .5 - t, 0, 1) * (Y < HB); e = mix(e, np.array([110, 119, 116.]) + tex[..., None] - (np.clip((Y - t) / 28, 0, 1) * 10)[..., None], a); z = np.maximum(z, a)
    for q in HOUSES:
        x, y, w0, h0, roof, wall, sd = q; b, m = sticker(np.zeros_like(e), np.zeros_like(z), x - w0, y - h0 - 6, x + w0, y + 1, house(*q), seed=940 + sd); b = b * .68 + np.array([140, 148, 150]) * .32; e = mix(e, b, m); z = np.maximum(z, m)
    D = np.asarray(Image.open(HEDGE).convert('RGBA')).astype(np.float32); ys, xs = np.nonzero((D[..., 3] > 250) & (D[..., 1] > D[..., 2] * 1.2) & (D[..., 1] > D[..., 0])); y0 = int(np.percentile(ys, 4)); sel = xs[(ys > y0) & (ys < y0 + 14)]; x0 = int(np.median(sel[sel < W // 2])) - 60; tx = D[y0:y0 + 34, x0:x0 + 120, :3]; tx = np.concatenate([tx, tx[:, ::-1]], 1); hh, ww = tx.shape[:2]
    ht = hedge_top(); a = np.clip(Y + .5 - ht, 0, 1) * (Y < HB); v = np.dstack([ndi.map_coordinates(tx[..., i], [np.clip((Y - ht) / (HB - ht), 0, 1) * (hh - 1), (X * 1.35 + 60) % (ww - 1)], order=1) for i in range(3)]); v = v * (.88 + .05 * noise(14, 936))[..., None] + 10; e = mix(e, v, a); return e, np.maximum(z, a), a


def hedge_top(): return (np.interp(X[0], [0, 500, 1100, 1671], [821, 823, 823, 820]) + .7 * noise(3, 937)[300])[None, :] * np.ones((H, 1), np.float32)


def build():
    e, z, hd = far(); g, path, bed = ground(); own = np.where(z > 0, 1, 0); c, al = e, z
    gm = np.clip(Y - HB + 1, 0, 1); c = mix(c, g * (1 - .26 * np.exp(-np.clip(Y - HB, 0, None) / 2.2))[..., None], gm); al = np.maximum(al, gm); own = np.where(gm > .5, 3, own)
    t, a = tower(); n = a + al * (1 - a); c = np.where((a > 0)[..., None], (t * a[..., None] + c * (al * (1 - a))[..., None]) / np.maximum(n, 1e-4)[..., None], c); al = n; own = np.where((a > .30) | ((a > 0) & (own == 0)), 2, own)
    for i, (x, y, h) in enumerate(LAMPS):
        s = np.clip(1.2 - np.hypot((X - x - 3) / (4 + .05 * h), (Y - y) / (1 + .010 * h)), 0, 1) * (Y > HB); c = c * (1 - .35 * s)[..., None]; e0, z0 = lamp(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), x, y, h, 950 + i); n = z0 + al * (1 - z0); c = np.where((z0 > 0)[..., None], (e0 * z0[..., None] + c * (al * (1 - z0))[..., None]) / np.maximum(n, 1e-4)[..., None], c); al = n; own = np.where((z0 > .3) | ((z0 > 0) & (own == 0)), 3, own)
    al = np.where(al < .06, 0, np.where(al > .97, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0; return m, own.astype(np.uint8), dict(hedge=hd * (own == 1), tower=a, path=path * (own == 3), bed=bed * (own == 3))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, _ = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
