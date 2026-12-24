#!/usr/bin/env python3
"""Legnica, Herring Houses (Kramy Sledziowe) BASE V2. Frontal frame with the real proportions of all eight houses; no photo pixels, no generation.

Geometry was measured on a frontal photograph that was only looked at: Kasa Fue, "Herringsbuden Legnica April 2025", CC BY-SA 4.0, https://commons.wikimedia.org/wiki/File:Herringsbuden_Legnica_April_2025.jpg
(500 px copy; larger ones were refused with 429). Outlines, windows, bands and arches are laid out here in the pixels of that copy and drawn at three times the frame resolution.
Material from our own generated master of 2026-12-06: plaster grain, window sashes, sgraffito of both middle houses, vaults behind the arches, roof tiles. Its perspective, stone surrounds and ornate gables were wrong and are gone.
Paving: our own Krakow master, toned to grey granite. Drawn: gables, mouldings, downpipes, theatre behind the houses, neighbours, street lamp.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/legnica-kramy-sledziowe-local-intake-4ec8f3a43abff59e/master.png'
PAVE = REPO / 'assets/wallpapers/scenes/krakow-sukiennice/base_reference.png'
W, H, S, Q, PX, PY = 1672, 941, 3, 1672 / 480., 20., 36.
LUM = np.array([.299, .587, .114], np.float32); lum = lambda c: (c @ LUM)[..., None]
# measuring crops of the reference copy -> its pixels
A, B, R, D = (lambda x, y: (85 + x / 8, 110 + y / 8)), (lambda x, y: (270 + x / 8, 110 + y / 8)), (lambda x, y: (x / 4, 40 + y / 4)), (lambda x, y: (x / 8, 90 + y / 8))
F = lambda p: ((p[0] - PX) * Q, (p[1] - PY) * Q)                                # reference pixels -> frame
FOOT = F(A(0, 1248))[1]                                                         # 800.7: walls meet the paving
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
MIR = lambda pts, c: pts + [(2 * c - x, y) for x, y in pts[::-1]]

# windows: outer frame and glass, crop coordinates
HOUSES = [
    dict(id=1, f=A, x=(48, 440), tone=(196, 137, 116), eave=440, arch=(120, 383, 1017), win=[((107, 550, 217, 688), (131, 570, 201, 673)), ((283, 550, 393, 688), (302, 570, 371, 673)), ((105, 778, 232, 926), (126, 792, 216, 913)), ((272, 778, 398, 926), (291, 792, 379, 913))], attic=((213, 334, 299, 431), (228, 350, 288, 423)), gable=MIR([(80, 441), (84, 412), (97, 390), (122, 374), (147, 352), (158, 325), (150, 300), (144, 286), (164, 284), (168, 252), (182, 230), (208, 213), (230, 195), (240, 165), (240, 146)], 256), neck=(140, 370, 285), cap=(256, 226, 150, 95)),
    dict(id=2, f=A, x=(453, 797), tone=(177, 178, 155), eave=440, arch=(478, 742, 1015), win=[((482, 522, 600, 672), (502, 538, 584, 661)), ((655, 522, 768, 672), (672, 538, 754, 661)), ((473, 755, 606, 912), (494, 770, 589, 906)), ((645, 755, 776, 912), (662, 770, 759, 906))], attic=((593, 360, 667, 441), (607, 376, 655, 441)), gable=MIR([(478, 441), (482, 408), (496, 384), (522, 362), (545, 336), (551, 308), (545, 284), (540, 280), (549, 254), (572, 233), (598, 214), (618, 190), (634, 163)], 635), neck=(512, 755, 281)),
    dict(id=3, f=A, x=(812, 1163), tone=(214, 209, 198), eave=428, arch=(873, 1124, 1025), white=1, win=[((866, 538, 964, 648), (879, 552, 951, 641)), ((1023, 538, 1114, 648), (1036, 552, 1103, 641)), ((856, 773, 967, 918), (872, 790, 951, 909)), ((1016, 773, 1120, 918), (1029, 790, 1109, 909))], attic=((945, 300, 1040, 414), (963, 328, 1019, 399)), gable=MIR([(830, 430), (833, 404), (850, 382), (880, 362), (903, 334), (910, 304), (905, 278), (909, 262), (909, 240), (925, 221), (950, 203), (965, 178), (966, 140)], 990), neck=(888, 1090, 273), cap=(988, 938, 133, 73)),
    dict(id=4, f=A, x=(1181, 1546), tone=(214, 209, 198), eave=428, arch=(1232, 1492, 1018), white=1, win=[((1228, 534, 1332, 648), (1240, 547, 1319, 641)), ((1396, 534, 1498, 648), (1407, 547, 1487, 641)), ((1213, 768, 1336, 916), (1227, 782, 1323, 907)), ((1380, 768, 1500, 916), (1393, 782, 1485, 907))], attic=((1312, 289, 1410, 405), (1332, 317, 1386, 391)), gable=MIR([(1192, 430), (1196, 402), (1213, 380), (1243, 360), (1266, 332), (1273, 302), (1268, 270), (1276, 258), (1277, 236), (1293, 218), (1318, 200), (1330, 176), (1331, 140)], 1360), neck=(1246, 1476, 266), cap=(1360, 1312, 131, 73)),
    dict(id=5, f=B, x=(77, 446), tone=(195, 122, 99), eave=450, arch=(137, 391, 1018), win=[((118, 520, 223, 652), (134, 540, 209, 637)), ((297, 520, 399, 652), (312, 540, 384, 637)), ((107, 755, 240, 902), (121, 770, 226, 898)), ((275, 755, 412, 902), (291, 770, 395, 898))], gable=[(79, 451), (79, 388), (92, 370), (120, 352), (137, 328), (139, 205), (388, 205), (390, 328), (408, 352), (433, 370), (443, 388), (443, 451)], ped=((113, 421, 211), (264, 97)), lunette=(260, 370, 50, 50)),
    dict(id=6, f=B, x=(465, 824), tone=(203, 178, 144), eave=490, arch=(520, 772, 1030), win=[((497, 550, 620, 690), (512, 568, 604, 671)), ((663, 550, 783, 690), (679, 568, 769, 671)), ((497, 795, 620, 933), (512, 810, 601, 930)), ((663, 795, 785, 933), (679, 810, 769, 930))], gable=[(478, 491), (478, 412), (484, 372), (502, 345), (511, 318), (511, 250), (779, 250), (779, 318), (788, 345), (803, 372), (808, 412), (808, 491)], ped=((478, 816, 254), (650, 147)), lunette=(642, 415, 56, 50)),
    dict(id=7, f=B, x=(842, 1273), tone=(172, 168, 146), eave=486, arch=(930, 1186, 1030), win=[((880, 553, 1000, 674), (897, 570, 983, 670)), ((1098, 553, 1216, 674), (1112, 570, 1198, 670)), ((880, 797, 1000, 940), (896, 812, 986, 937)), ((1097, 797, 1218, 940), (1112, 812, 1201, 937))], gable=[(850, 487), (850, 290), (1260, 290), (1260, 487)], ped=((814, 1292, 295), (1068, 128)), lunette=(1053, 415, 82, 54), rustic=1),
    dict(id=8, f=B, x=(1299, 1757), tone=(206, 171, 149), eave=506, arch=(1360, 1626, 1025), win=[((1338, 545, 1473, 690), (1357, 565, 1444, 676)), ((1525, 545, 1665, 690), (1544, 567, 1631, 673)), ((1330, 777, 1472, 935), (1349, 792, 1448, 917)), ((1525, 777, 1665, 935), (1544, 792, 1639, 917))], attic=((1462, 340, 1540, 438), (1479, 353, 1524, 430)), gable=[(1300, 507), (1300, 283), (1755, 283), (1755, 507)], ped=((1293, 1762, 289), (1524, 146)))]
PIPES = [(A, 45, 462, 1248), (A, 447, 470, 1248), (A, 804, 470, 1248), (A, 1172, 480, 1248), (B, 63, 460, 1248), (B, 456, 490, 1248), (B, 833, 500, 1248), (B, 1284, 500, 1248)]
NEIGH = [(x0, y0, x1, y1) for y0, y1 in ((432, 550), (692, 812), (955, 1075)) for x0, x1 in ((212, 302), (440, 531), (590, 679)) if not (y0 == 432 and x0 == 590)] + [(110, 1212, 280, 1332), (446, 1212, 658, 1332)]
BACKWIN = [('theatre_arch', R, (x - 27, 233, x + 27, 272), 1) for x in (338, 430, 520, 611)] + [('tower_left', R, (x - 11, 169, x + 11, 196), 1) for x in (425, 503, 660)] + [('tower_right', R, (x - 11, 176, x + 11, 243), 1) for x in (1327, 1404, 1480, 1555)] + [('wall_slit', A, q, 0) for q in ((133, 141, 175, 182), (190, 141, 226, 182), (314, 141, 354, 182), (369, 141, 407, 182))] + [('wall_small', B, q, 0) for q in ((492, 106, 526, 163), (607, 106, 641, 163))] + [('pink', B, q, 0) for q in ((1752, 215, 1826, 280), (1752, 400, 1822, 480), (1764, 585, 1826, 660), (1764, 765, 1826, 840))]
LAMP = dict(foot=D(306, 1560), left=D(243, 668), right=D(380, 938))
SGR = {3: [(58, 150), (668, 222), (668, 1172), (47, 1165)], 4: [(730, 230), (1288, 290), (1290, 1188), (728, 1178)]}


class Sheet:
    """Canvas at S times the frame: colour, alpha, owner (1 back, 2 houses, 3 square) and what each pixel is made of."""
    def __init__(s): s.c = np.zeros((H * S, W * S, 3), np.float32); s.a = np.zeros((H * S, W * S), np.float32); s.own = np.zeros((H * S, W * S), np.uint8); s.kind = np.zeros((H * S, W * S), np.uint8); s.house = np.zeros((H * S, W * S), np.uint8); s.o = 1; s.h = 0

    def mask(s, pts, grow=0.):
        q = np.array([(x * S, y * S) for x, y in map(F, pts)]); x0, y0 = np.floor(q.min(0) - 6 - grow).astype(int); x1, y1 = np.ceil(q.max(0) + 7 + grow).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W * S), min(y1, H * S)
        if x1 <= x0 or y1 <= y0: return None
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.round((q - [x0 + .5, y0 + .5]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return np.s_[y0:y1, x0:x1], m.astype(np.float32) / 255

    def put(s, z, m, v, kind=1):
        a = s.a[z]; o = m + a * (1 - m); v = np.broadcast_to(np.asarray(v, np.float32), m.shape + (3,)); s.c[z] = np.where((o > 0)[..., None], (v * m[..., None] + s.c[z] * (a * (1 - m))[..., None]) / np.maximum(o, 1e-4)[..., None], s.c[z]); s.a[z] = o; k = m > .5; s.own[z][k] = s.o; s.kind[z][k] = kind; s.house[z][k] = s.h

    def fill(s, pts, v, kind=1, grain=0.):
        r = s.mask(pts)
        if r is None: return None
        z, m = r; v = np.asarray(v, np.float32) if not callable(v) else v(z); s.put(z, m, v + (GRAIN[z][..., None] * grain if grain else 0), kind); return r

    def shade(s, pts, k, blur=0.):
        """Darkens (k < 1) what is already there."""
        r = s.mask(pts, grow=blur * 3 * S)
        if r: z, m = r; m = cv2.GaussianBlur(m, (0, 0), blur * S) if blur else m; s.c[z] *= (1 - (1 - k) * m)[..., None]


box = lambda f, x0, y0, x1, y1: [f(x0, y0), f(x1, y0), f(x1, y1), f(x0, y1)]
noise = lambda s, seed, shape=(H, W): (lambda n: n / n.std())(cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, shape).astype(np.float32), (0, 0), s) if np.isscalar(s) else ndi.gaussian_filter(np.random.default_rng(seed).normal(0, 1, shape).astype(np.float32), s))
up = lambda v: cv2.resize(v, (W * S, H * S), interpolation=cv2.INTER_CUBIC)
GRAIN = None; MASTER = None


def spline(p, n=10):
    p = np.array(p, float); q = np.vstack([p[0], p, p[-1]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * q[i + 1] + (q[i + 2] - q[i]) * t + (2 * q[i] - 5 * q[i + 1] + 4 * q[i + 2] - q[i + 3]) * t ** 2 + (3 * q[i + 1] - q[i] - 3 * q[i + 2] + q[i + 3]) * t ** 3) for i in range(len(q) - 3)]; return [tuple(v) for v in np.vstack(o + [p[-1:]])]


def warp(q, w, h, src=None):
    M = cv2.getPerspectiveTransform(np.float32(q), np.float32([(0, 0), (w, 0), (w, h), (0, h)])); return cv2.warpPerspective(MASTER if src is None else src, M, (int(w), int(h)), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 255)


m1, m2, m3 = (lambda *p: [(x / 2.5, y / 2.5 + 280) for x, y in p]), (lambda *p: [(x / 3 + 590, y / 3 + 280) for x, y in p]), (lambda *p: [(x / 2.5 + 1020, y / 2.5 + 330) for x, y in p])
SASH = [m1((390, 135), (512, 150), (506, 362), (388, 350)), m1((648, 168), (762, 183), (757, 388), (645, 378)), m1((380, 583), (504, 592), (498, 822), (377, 812)), m1((640, 606), (755, 614), (750, 834), (638, 826)), m1((1045, 215), (1148, 229), (1143, 427), (1041, 415)), m1((1269, 245), (1369, 257), (1365, 449), (1267, 440)), m1((1038, 632), (1143, 642), (1139, 855), (1034, 850)), m1((1265, 650), (1365, 657), (1362, 864), (1262, 858))]
VAULT = {1: m1((277, 1040), (725, 1040), (725, 1462), (277, 1462)), 2: m1((985, 1058), (1350, 1058), (1350, 1458), (985, 1458)), 3: m2((128, 1290), (527, 1290), (527, 1712), (128, 1712)), 4: m2((800, 1298), (1140, 1298), (1140, 1706), (800, 1706)), 5: m3((93, 962), (325, 962), (325, 1284), (93, 1284)), 6: m3((513, 962), (713, 962), (713, 1280), (513, 1280)), 7: m3((905, 970), (1070, 970), (1070, 1272), (905, 1272))}; VAULT[8] = VAULT[4]


def prepare():
    """Plaster grain quilted from the walls of our master, roof tiles, window sashes."""
    global GRAIN, MASTER
    MASTER = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32); g = (MASTER @ LUM); g = g - cv2.GaussianBlur(g, (0, 0), 9); src = [g[442:478, 96:350], g[628:652, 90:345], g[478:512, 380:580], g[632:655, 378:580], g[505:545, 1045:1190], g[655:685, 1042:1195]]; rng = np.random.default_rng(3); h, w = 22, 34; win = np.clip(np.outer(np.hanning(h + 2)[1:-1], np.hanning(w + 2)[1:-1]) * 2.2, 0, 1).astype(np.float32) + 1e-4; o, k = np.zeros((H + 60, W + 60), np.float32), np.zeros((H + 60, W + 60), np.float32)
    for y in range(0, H + 30, 11):
        for x in range(0, W + 20, 17): p = src[rng.integers(len(src))]; a, b = rng.integers(0, p.shape[0] - h + 1), rng.integers(0, p.shape[1] - w + 1); q = p[a:a + h, b:b + w]; q = q[:, ::-1] if rng.random() < .5 else q; o[y:y + h, x:x + w] += q * win; k[y:y + h, x:x + w] += win ** 2
    t = (o / np.sqrt(np.maximum(k, 1e-6)))[8:8 + H, 8:8 + W]; t = t / t.std(); GRAIN = up(t * .9 + .45 * noise(1.1, 5) + .55 * noise((14, 7), 6) + .5 * noise(40, 7)).astype(np.float32)


def plaster(tone, f, eave, seed, k=2.4):
    """Tone with grain, slightly paler high up, damp and worn at the foot."""
    tone = np.float32(tone); ey, gy = F(f(0, eave))[1], FOOT
    def v(z):
        y = (np.arange(z[0].start, z[0].stop) / S)[:, None]; t = np.clip((y - ey) / (gy - ey), 0, 1); foot = np.clip((y - gy + 34) / 34, 0, 1) ** 1.6; g = GRAIN[z]; c = tone * (1.02 - .05 * t)[..., None] + (g * k)[..., None] * np.float32([1, .96, .9]); wear = np.clip(g * .5 + foot * 2.2 - 1.1, 0, 1) * foot; c = c * (1 - .16 * foot)[..., None]; return c + (np.float32([176, 170, 158]) - c) * (wear * .38)[..., None]
    return v


def band(s, f, x0, x1, y0, y1, tone=(216, 211, 200), drop=1.):
    """Moulding: lit upper edge, soft face, dark line and shadow under it."""
    s.fill(box(f, x0, y0, x1, y1), tone, 2, 1.4); h = y1 - y0; s.fill(box(f, x0, y0 - 1.5, x1, y0 + 2.5), (96, 92, 88), 4); s.shade(box(f, x0, y0 + h * .62, x1, y1), .86, .25); s.shade(box(f, x0, y1 - 1.5, x1, y1 + 1.5), .62); s.shade(box(f, x0 + 2, y1, x1 - 2, y1 + 11 * drop), .80, .8)


def window(s, f, outer, glass, n, tone=(222, 218, 208), stone=False):
    s.shade([(x + .25, y + .35) for x, y in box(f, *outer)], .80, .35); s.fill(box(f, *outer), tone, 2, 1.5); x0, y0, x1, y1 = glass; s.shade(box(f, x0 - 3, y0 - 3, x1 + 3, y0 + 1), .72); s.shade(box(f, x0 - 3, y0 - 3, x0 + 1, y1), .80)
    sash(s, box(f, *glass), n); s.fill(box(f, x0 - 4, y1 - 1, x1 + 4, y1 + 5), (132, 126, 120), 4); s.shade(box(f, x0 - 4, y1 + 5, x1 + 4, y1 + 8), .7, .15)


def sash(s, p, n, white=False):
    """Sash of our master, its orange wood darkened to the near-black brown of the real windows."""
    r = s.mask(p)
    if r is None: return
    z, m = r; q = np.array([(x * S, y * S) for x, y in map(F, p)]); (x0, y0), (x1, y1) = q.min(0), q.max(0); w, h = x1 - x0, y1 - y0; t = warp(SASH[n % 8], round(w), round(h)); wood = np.clip((t[..., 0] - t[..., 2] - 6) / 34, 0, 1); wood = cv2.GaussianBlur(wood, (0, 0), 1.0)[..., None]; g = lum(t); pane = g * np.float32([.80, .84, .88]) * .86 + 4; frame = g * np.float32([.70, .62, .55]) * .80 + 6; frame = g * np.float32([.98, .97, .94]) * .7 + 118 if white else frame; t = pane * (1 - wood) + frame * wood; dy = np.linspace(0, 1, t.shape[0])[:, None, None]; t = t * (.80 + .20 * np.clip(dy * 6, 0, 1))
    M = np.float32([[1, 0, x0 - z[1].start], [0, 1, y0 - z[0].start]]); s.put(z, m, cv2.warpAffine(t.astype(np.float32), M, (m.shape[1], m.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 3); k = cv2.warpAffine(wood[..., 0].astype(np.float32), M, (m.shape[1], m.shape[0])) > .4; s.kind[z][k & (m > .5)] = 9      # wood of the sash


def arc(cx, cy, rx, ry, a0=np.pi, a1=2 * np.pi, n=48): return [(cx + rx * np.cos(t), cy + ry * np.sin(t)) for t in np.linspace(a0, a1, n)]


def arcade(s, h):
    f = h['f']; x0, x1, top = h['arch']; r = (x1 - x0) / 2; cx = (x0 + x1) / 2; p = [f(*q) for q in arc(cx, top + r, r, r) + [(x1, 1249), (x0, 1249)]]
    z, m = s.mask(p); q = np.array([(x * S, y * S) for x, y in map(F, p)]); (a, b), (c, d) = q.min(0), q.max(0); w, hh = c - a, d - b; g = 1.05; t = warp(VAULT[h['id']], round(w * g), round(hh * g)); t = t[:, ::-1] if h['id'] in (6, 8) else t; t = lum(t) * np.float32([.98, .96, .92]) * .35 + t * .65; M = np.float32([[1, 0, a - w * (g - 1) / 2 - z[1].start], [0, 1, b - hh * (g - 1) * .3 - z[0].start]]); v = cv2.warpAffine(t.astype(np.float32), M, (m.shape[1], m.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    e = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / S; d = round((250 - f(cx, 0)[0]) * .030 * Q * S); k = round(.030 * 20 * Q * S); hole = np.roll(np.roll(m, d, 1), k, 0); hole[:k] = 0; hole[:, :max(d, 0)] = 0; hole[:, m.shape[1] + min(d, 0):] = 0; rim = (m * (1 - hole))[..., None]; e2 = cv2.distanceTransform((hole > .5).astype(np.uint8), cv2.DIST_L2, 5) / S
    tone = np.float32(h['tone'] if not h.get('white') else (206, 206, 204)) * .80; v = v * (.56 + .44 * np.clip(e2 / 15, 0, 1))[..., None]; low = np.clip((np.arange(z[0].start, z[0].stop) / S - (FOOT - 60)) / 60, 0, 1)[:, None, None]; v = v * (1 - rim) + (tone * (1.02 - .22 * low) + GRAIN[z][..., None] * 2.5) * rim; floor = np.clip((np.arange(z[0].start, z[0].stop) / S - FOOT + 7) / 2.5, 0, 1)[:, None, None]; v = v * (1 - floor) + np.float32([112, 108, 102]) * (.62 + .03 * GRAIN[z][..., None]) * floor
    s.put(z, m, v, 5); line = cv2.GaussianBlur(m, (0, 0), .5 * S); s.c[z] *= (1 - .22 * np.clip(1 - np.abs(line - .5) * 4, 0, 1))[..., None]


def sgraffito(s, h):
    """Our own sgraffito wall laid flat, its rows and columns moved so that its windows sit where the real ones are; paler and worn as on the photo."""
    f, i = h['f'], h['id']; T = warp(m2(*SGR[i]), 900, 1300); w0, w1 = h['x']; y0, y1 = 520, 932; (o1, _), (o2, _), (o3, _), (o4, _) = h['win']
    sx = {3: (0, .150, .475, .575, .885, 1), 4: (0, .205, .490, .610, .880, 1)}[i]; dx = (w0, (o1[0] + o3[0]) / 2, (o1[2] + o3[2]) / 2, (o2[0] + o4[0]) / 2, (o2[2] + o4[2]) / 2, w1); sy = {3: (0, .115, .375, .63, .895, 1), 4: (0, .115, .385, .615, .885, 1)}[i]; dy = (y0, o1[1], o1[3], o3[1], o3[3], y1)
    r = s.mask(box(f, w0, y0, w1, y1)); z, m = r; bx, by = f(0, 0); xs = ((np.arange(z[1].start, z[1].stop) + .5) / S / Q + PX - bx) * 8; ys = ((np.arange(z[0].start, z[0].stop) + .5) / S / Q + PY - by) * 8; u, v = np.meshgrid(np.interp(xs, dx, sx) * 899, np.interp(ys, dy, sy) * 1299); t = cv2.remap(cv2.GaussianBlur(T, (0, 0), 1.1), u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR); g = lum(t); k = np.clip((g - 95) / 95, 0, 1); lo, hi = np.float32([132, 119, 103]), np.float32([206, 196, 178]); fade = .84 + .05 * GRAIN[z][..., None]; k = .5 + (k - .5) * np.clip(fade, .5, 1); s.put(z, m, lo * (1 - k) + hi * k + GRAIN[z][..., None] * 1.8, 1)


def tiles(p, tone=(150, 84, 66), pitch=2.6):
    def v(z): y, x = np.mgrid[z[0].start:z[0].stop, z[1].start:z[1].stop].astype(np.float32) / S; r = y / pitch; c = x / 2.9 + .5 * (np.floor(r) % 2); d = 1 - .42 * np.exp(-((r % 1) / .22)) - .14 * (np.abs(c % 1 - .5) > .38); n = np.sin(np.floor(c) * 12.9898 + np.floor(r) * 78.233) * 43758.5453; return np.float32(tone) * (d * (.93 + .16 * (n - np.floor(n))))[..., None] + GRAIN[z][..., None] * 2
    return v


def house(s, h):
    f, i = h['f'], h['id']; s.h = i; x0, x1 = h['x']; eave = h['eave']; white = h.get('white'); wall = plaster(h['tone'], f, eave, i); cream = (221, 217, 206)
    g = h['gable']; g = spline(g) if 'ped' not in h else g; pts = [f(*q) for q in g]; base = eave + 6; edge = {1: 9, 2: 9, 3: 9, 4: 9}.get(i, 4)
    z, m = s.mask(pts); s.put(z, m, np.float32(cream) * (.98 if i < 5 else .92) + GRAIN[z][..., None] * 1.6, 2); e = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / S; inner = np.clip((e - edge * Q / 8) * S + .5, 0, 1); s.put(z, inner, wall(z), 1); s.c[z] *= (1 - .20 * np.exp(-np.clip(e - edge * Q / 8, 0, 9) / .7) * (inner > 0))[..., None]; rim = np.clip(1.5 - np.abs(e - .5), 0, 1) * (m > .3); s.c[z] *= (1 - .30 * rim)[..., None]
    if i == 7:
        for y in range(312, 480, 17): s.shade(box(f, 860, y, 1250, y + 2), .86)
    if 'neck' in h: a, b, y = h['neck']; band(s, f, a, b, y - 5, y + 5, drop=.7)
    if 'cap' in h:
        cx, a, y, top = h['cap']; hw = cx - a
        if i == 1: s.fill([f(*q) for q in ((cx - hw, y), (cx, top), (cx + hw, y))], (92, 84, 72), 4, 2); s.fill([f(*q) for q in ((cx - hw * .55, y - 6), (cx, top + 22), (cx + hw * .55, y - 6))], (150, 138, 112), 2, 2); band(s, f, cx - hw, cx + hw, y - 3, y + 7, drop=.5)
        else:
            s.fill([f(*q) for q in arc(cx, y - 14, hw * .62, y - 14 - top) + [(cx + hw * .62, y), (cx - hw * .62, y)]], (112, 104, 94), 4, 2); s.fill([f(*q) for q in arc(cx, y - 12, hw * .34, (y - top) * .55) + [(cx + hw * .34, y), (cx - hw * .34, y)]], (178, 171, 158), 2, 2); band(s, f, cx - hw, cx + hw, y - 6, y + 6, drop=.7)
            for q in (-1, 1): s.fill([f(*q2) for q2 in arc(cx + q * hw * .82, y - 14, 9, 9, 0, 2 * np.pi, 20)], (146, 138, 126), 2, 2)
        s.shade([f(*q) for q in arc(cx, 254 if i != 1 else 248, 9, 9, 0, 2 * np.pi, 24)], .84, .15)
    # wall under the eaves
    s.fill(box(f, x0, eave, x1, 1249), wall)
    if white: s.fill(box(f, x0, 932, x1, 1249), plaster((208, 208, 206), f, eave, i, 1.8)); s.fill(box(f, x0, eave, x1, 522), plaster((196, 187, 168), f, eave, i, 2.6)); sgraffito(s, h); s.shade(box(f, x0, 928, x1, 933), .72)
    if i == 7: s.fill(box(f, x0, 742, x1, 1249), plaster((167, 171, 152), f, eave, i))
    # mouldings
    if i in (1, 2): band(s, f, x0 + 22, x1 - 8, eave, eave + 17); 
    if i == 1: band(s, f, x0 + 30, x1 - 18, 517, 531, drop=.8)
    if white: band(s, f, x0 + 8, x1 - 4, eave, eave + 26); band(s, f, x0 + 4, x1 - 4, 494, 518, (204, 196, 180))
    if i in (5, 6): band(s, f, x0, x1, eave + 2, eave + 28)
    if i == 5:
        for x in range(84, 440, 27): s.fill(box(f, x, 492, x + 15, 508), cream, 2, 1); s.shade(box(f, x, 507, x + 15, 511), .75)
        s.fill(box(f, x0 + 2, 512, x1 - 2, 520), cream, 2, 1); band(s, f, x0, x1, 657, 705, (222, 217, 208)); [s.fill(box(f, a, 512, b, 657), cream, 2, 1.4) for a, b in ((77, 92), (428, 446))]
    if i == 6:
        for x in range(474, 815, 24): s.fill(box(f, x, 534, x + 13, 546), (232, 214, 186), 2, 1); s.shade(box(f, x, 545, x + 13, 548), .8)
        band(s, f, x0, x1, 690, 728, (218, 214, 205))
    if i == 7: band(s, f, x0, x1, eave, eave + 28, (190, 184, 160)); band(s, f, x0, x1, 674, 684, (200, 194, 172), .8); band(s, f, x0, x1, 736, 750, (224, 222, 210), .8)
    if i == 8: band(s, f, x0 - 2, x1, eave, eave + 10, (206, 176, 156), .8)
    if 'ped' in h:
        (a, b, y), (px, py) = h['ped']; t = 24 if i != 7 else 28; k = (y - py) / ((b - a) / 2); s.fill([f(a, y), f(a - 1, y - 12), f(px, py), f(b + 1, y - 12), f(b, y)], (206, 200, 188), 2, 2); ins = 50 if i != 8 else 78; s.fill([f(a + ins, y - 20), f(px, py + (44 if i != 8 else 40)), f(b - ins, y - 20)], plaster(h['tone'], f, eave, i)); s.shade([f(a + ins, y - 20), f(px, py + 42), f(b - ins, y - 20), f(b - ins - 12, y - 20), f(px, py + 56), f(a + ins + 12, y - 20)], .80, .2)
        for q in ((a - 1, y - 12), (b + 1, y - 12)): d = 1 if q[0] < px else -1; s.fill([f(q[0] - 3 * d, q[1] + 3), f(px, py - 5), f(px, py + 3), f(q[0], q[1] + 5)], (84, 74, 70), 4, 2); s.shade([f(a + 16 if d > 0 else b - 16, y - 12), f(px, py + 20), f(px, py + 24), f(a + 24 if d > 0 else b - 24, y - 12)], .8, .1)
        band(s, f, a, b, y - 14, y, (210, 204, 192)); s.shade(box(f, a + 28, y, b - 28, y + 14), .8, .6)
    if 'lunette' in h:
        cx, cy, rx, ry = h['lunette']; w = 13; p = arc(cx, cy, rx + w, ry + w); s.fill([f(*q) for q in p], cream if i != 7 else (196, 190, 168), 2, 1.5); q = [f(*t) for t in arc(cx, cy, rx, ry)]; z, m = s.mask(q); s.put(z, m, np.float32([44, 48, 52]) + GRAIN[z][..., None] * 3, 3)
        for a in ((-.38,), (0,), (.38,)) if i == 5 else ((0,),): s.fill([f(cx - 1.6, cy), f(cx + a[0] * 2 * rx - 1.6, cy - ry * (1 - abs(a[0]) * .6)), f(cx + a[0] * 2 * rx + 1.6, cy - ry * (1 - abs(a[0]) * .6)), f(cx + 1.6, cy)], (150, 144, 134), 4)
        s.shade([f(*t) for t in arc(cx, cy, rx, ry) + arc(cx, cy, rx - 6, ry - 6)[::-1]], .6); band(s, f, cx - rx - 26, cx + rx + 26, cy - 1, cy + 15, (198, 190, 176), .7)
        if i == 7:
            for a in np.linspace(np.pi * 1.06, np.pi * 1.94, 11): c0, s0 = np.cos(a), np.sin(a); s.shade([f(cx + (rx + 14) * c0 - 1, cy + (ry + 14) * s0), f(cx + (rx + 44) * c0 - 1, cy + (ry + 40) * s0), f(cx + (rx + 44) * c0 + 1, cy + (ry + 40) * s0), f(cx + (rx + 14) * c0 + 1, cy + (ry + 14) * s0)], .84)
    if 'attic' in h: o, gl = h['attic']; window(s, f, o, gl, i + 2, (178, 158, 136) if i < 5 else cream)
    for n, (o, gl) in enumerate(h['win']): window(s, f, o, gl, 3 * i + n, (214, 203, 183) if white else cream)
    if i == 1: s.fill([f(*q) for q in ((252, 832), (266, 855), (252, 880), (238, 855))], (92, 40, 36), 4)
    if i == 8: q = [f(1672, 945), f(1757, 945), f(1815, 1249), f(1676, 1249)]; s.fill([f(1757, 945), f(1815, 1249), f(1750, 1249), f(1750, 945)], plaster((202, 170, 149), f, eave, i)); s.fill(q, plaster((210, 177, 156), f, eave, i)); s.shade([f(1672, 945), f(1676, 1249), f(1670, 1249), f(1667, 945)], .84, .3); s.shade(box(f, 1672, 942, 1757, 946), .84); s.fill(box(f, 1688, 975, 1748, 1020), (166, 158, 148), 4, 2)
    arcade(s, h); s.h = 0


def back(s):
    """Theatre behind the houses, old roof on the left, pink house on the right."""
    wt = lambda t: (lambda z: np.float32(t) * (1.0 + .0 * GRAIN[z])[..., None] + GRAIN[z][..., None] * 2.2); st, sh, dk = (200, 196, 189), (168, 166, 164), (70, 70, 74)
    def cor(x0, x1, y0, y1, t=st): s.fill(box(R, x0, y0, x1, y1), wt(t), 2); s.fill(box(R, x0, y0 - 2, x1, y0 + 1), dk, 4); s.shade(box(R, x0, y1 - 1, x1, y1 + 1), .66); s.shade(box(R, x0 + 2, y1, x1 - 2, y1 + 7), .84, .5)
    def wnd(x, w, y0, y1, frame=True):
        p = [R(*q) for q in arc(x, y0 + w, w, w) + [(x + w, y1), (x - w, y1)]]; s.fill(p, (62, 68, 76), 3, 3)
        if frame: s.fill(box(R, x - .8, y0, x + .8, y1), (186, 184, 178), 4); [s.fill(box(R, x - w, y, x + w, y + 1.4), (186, 184, 178), 4) for y in np.arange(y0 + w, y1 - 3, 14)]
    blind = lambda x, w, y0, y1: s.shade([R(*q) for q in arc(x, y0 + w, w, w) + [(x + w, y1), (x - w, y1)]], .92)
    # old roof, gable of brick and chimney
    s.fill([R(*q) for q in ((60, 14), (98, 14), (98, 110), (60, 110))], wt((168, 158, 146)), 1); s.fill([R(*q) for q in ((-4, 28), (26, 48), (98, 104), (190, 196), (270, 276), (-4, 276))], tiles(None, (150, 92, 74), 3.4), 6); s.shade([R(*q) for q in ((98, 104), (190, 196), (270, 276), (180, 276), (98, 180))], .86, .3)
    # towers
    for x0, x1, top, side, arches, wins in ((358, 812, 70, ((812, 82), (852, 245), (812, 300)), (425, 463, 503, 542, 581, 620, 660, 699, 737), (425, 503, 660)), (1226, 1655, 78, ((1226, 95), (1184, 245), (1226, 300)), (1290, 1327, 1365, 1404, 1441, 1480, 1517, 1555, 1593), (1327, 1404, 1480, 1555))):
        s.fill([R(*q) for q in side], wt(sh), 1); s.fill(box(R, x0, top, x1, 330), wt(st), 1); s.fill(box(R, x0 - 2, top - 3, x1 + 2, top + 2), dk, 4); cor(x0 - 12, x1 + 8, top + 31, top + 44); s.shade(box(R, x0 + 6, top + 74, x1 - 6, top + 76), .84); y = 169 if x0 < 400 else 176
        for x in arches: (wnd(x, 11, y, 243) if x in wins else blind(x, 11, y, 243)); s.shade([R(*q) for q in arc(x, y + 11, 15, 15) + arc(x, y + 11, 13.5, 13.5)[::-1]], .82)
        s.fill(box(R, x0 + 40, 243, x1 - 40, 246), wt((190, 186, 180)), 2); s.fill(box(R, (x0 + 24) if x0 < 400 else (x1 - 24), top + 4, (x0 + 27) if x0 < 400 else (x1 - 21), 300), (104, 104, 104), 4)
    for x, y, w, t in ((527, 40, 9, 76), (613, 38, 14, 76), (760, 38, 13, 74), (1447, 46, 8, 80)): s.fill(box(R, x - w, y, x + w, t), wt((186, 182, 176)), 1); s.fill(box(R, x - w - 3, y - 2, x + w + 3, y + 4), (120, 114, 108), 4); s.shade(box(R, x + w * .4, y + 4, x + w, t), .85)
    # middle roof with vents
    for x in (922, 967, 1140): s.fill(box(R, x - 6, 222, x + 6, 246), (150, 148, 146), 4); s.fill(box(R, x - 10, 216, x + 10, 222), (64, 64, 66), 4)
    s.fill(box(R, 1005, 203, 1123, 244), (54, 56, 60), 4, 2); [s.shade(box(R, x, 206, x + 1.5, 242), .7) for x in range(1012, 1120, 8)]
    s.fill([R(*q) for q in ((722, 268), (800, 244), (1228, 244), (1700, 270), (1700, 300), (722, 300))], wt((196, 192, 186)), 1); s.fill([R(*q) for q in ((722, 268), (800, 243), (1228, 243), (1228, 246), (800, 247), (722, 272))], dk, 4); s.fill(box(R, 1140, 262, 1650, 272), wt((206, 201, 194)), 2)
    s.fill(box(R, 700, 286, 1650, 560), wt((203, 199, 193)), 1); s.fill(box(R, 722, 272, 1648, 288), wt((188, 164, 124)), 2); s.shade(box(R, 722, 272, 1648, 275), .6); [s.shade(box(R, x, 278, x + 4, 288), .78) for x in range(728, 1646, 10)]; s.fill(box(R, 1140, 292, 1648, 299), dk, 4); s.shade(box(R, 722, 288, 1140, 298), .82, .5); s.shade(box(R, 1140, 299, 1648, 308), .82, .5); [s.shade(box(R, 722, y, 1130, y + 1.6), .85) for y in (318, 344, 372)]
    for x in (1284, 1466): s.fill(box(R, x - 20, 299, x + 20, 460), wt((196, 192, 186)), 1); s.shade(box(R, x + 17, 299, x + 20, 460), .8); s.shade(box(R, x - 20, 299, x - 18, 460), .88)
    # block with four thermal windows
    s.fill([R(*q) for q in ((675, 196), (724, 272), (724, 600), (675, 600))], wt((188, 184, 180)), 1); s.fill(box(R, 266, 196, 676, 600), wt(st), 1); s.fill([R(*q) for q in ((262, 198), (262, 193), (676, 193), (727, 270), (723, 274), (674, 199))], dk, 4); s.shade(box(R, 268, 200, 674, 208), .86, .4)
    for x in (338, 430, 520, 611):
        s.fill([R(*q) for q in arc(x, 264, 32, 32)], wt((214, 210, 204)), 2); p = [R(*q) for q in arc(x, 262, 27, 28)]; s.fill(p, (58, 62, 70), 3, 3)
        for o in (-9, 9): s.fill([R(*q) for q in ((x + o - 1.4, 262), (x + o - 1.4, 236), (x + o + 1.4, 236), (x + o + 1.4, 262))], (190, 186, 180), 4)
        s.fill(box(R, x - 26, 248, x + 26, 250), (190, 186, 180), 4); s.shade(box(R, x - 23, 280, x + 23, 340), .95)
    s.fill(box(R, 268, 268, 676, 274), wt((214, 209, 202)), 2); s.shade(box(R, 268, 274, 676, 277), .75); s.fill(box(A, 50, 196, 668, 214), wt((190, 172, 160)), 2); s.shade(box(A, 50, 212, 668, 216), .72)
    # rear wall seen between the gables
    for q in ((130, 138, 228, 185), (311, 138, 410, 185)): s.fill(box(A, *q), (180, 176, 172), 2)
    for n, f, q, _ in BACKWIN:
        if n in ('wall_slit', 'wall_small'): s.fill(box(f, *q), (54, 58, 66), 3, 3); s.shade(box(f, q[0], q[1], q[2], q[1] + 5), .7)
        if n == 'wall_small': x = (q[0] + q[2]) / 2; s.fill(box(f, x - 1.5, q[1], x + 1.5, q[3]), (184, 180, 174), 4)
    for f, x, y0, y1 in ((A, 665, 20, 500), (B, 440, 60, 500), (B, 1229, 40, 460)): s.fill(box(f, x - 4, y0, x + 4, y1), (92, 92, 96), 4)
    # chimney wall and lower block on the right
    s.fill(box(R, 1696, 306, 1750, 460), wt(sh), 1); cor(1694, 1766, 296, 306); s.fill([R(*q) for q in ((1698, 296), (1706, 272), (1746, 272), (1752, 296))], (70, 70, 74), 4); s.fill(box(R, 1645, 236, 1692, 460), wt((212, 208, 203)), 1); s.fill(box(R, 1642, 232, 1696, 238), (110, 106, 102), 4); s.shade(box(R, 1682, 238, 1692, 460), .88)
    # pink house
    s.fill([B(*q) for q in ((1625, 98), (1900, 98), (1900, 240), (1690, 240))], tiles(None, (158, 92, 74)), 6); s.fill([B(*q) for q in ((1484, 134), (1520, 96), (1520, 78), (1560, 66), (1600, 80), (1600, 96), (1640, 118), (1640, 138), (1676, 160), (1700, 240), (1484, 240))], wt((206, 200, 194)), 1); [s.fill([B(*q) for q in p], (150, 142, 136), 4) for p in (((1484, 134), (1520, 96), (1524, 100), (1488, 138)), ((1520, 78), (1560, 66), (1600, 80), (1598, 84), (1560, 71), (1522, 83)), ((1600, 96), (1640, 118), (1638, 123), (1599, 101)))]
    s.fill([B(*q) for q in ((1690, 215), (1900, 130), (1900, 1249), (1690, 1249))], wt((190, 150, 142)), 1); s.fill([B(*q) for q in ((1680, 210), (1900, 112), (1900, 134), (1690, 226))], tiles(None, (146, 84, 70)), 6); s.shade([B(*q) for q in ((1690, 226), (1900, 134), (1900, 150), (1690, 242))], .7, .3)
    for y in (300, 490, 680): s.fill(box(B, 1700, y, 1900, y + 10), (196, 172, 160), 2, 1); s.shade(box(B, 1700, y + 10, 1900, y + 14), .8)
    for n, f, q, _ in BACKWIN:
        if n == 'pink': s.fill(box(f, q[0] - 8, q[1] - 8, q[2] + 8, q[3] + 6), (214, 206, 198), 2); s.fill(box(f, *q), (70, 78, 88), 3, 4); [s.fill(box(f, x - 2.5, q[1], x + 2.5, q[3]), (206, 204, 200), 4) for x in (q[0] + (q[2] - q[0]) / 3, q[0] + 2 * (q[2] - q[0]) / 3)]
    s.fill(box(B, 1750, 905, 1900, 1249), wt((150, 92, 80)), 1); s.fill(box(B, 1764, 950, 1900, 1110), (60, 66, 74), 3, 3); s.shade(box(B, 1750, 900, 1900, 908), .7)


def roofs(s):
    """Tiled slopes seen between the gables, party walls, small chimneys."""
    d, r = (134, 84, 70), 6
    s.fill([A(30, 478), B(1757, 480), B(1757, 1249), A(30, 1249)], (120, 114, 108))                  # joints between the houses, behind the downpipes
    for f, p in ((A, ((48, 300), (52, 286), (150, 356), (110, 470), (48, 470))), (A, ((360, 286), (372, 282), (505, 392), (490, 470), (400, 470))), (A, ((744, 300), (756, 296), (842, 402), (842, 470), (770, 470))), (B, ((436, 470), (446, 420), (484, 372), (490, 500), (440, 500))), (B, ((800, 360), (822, 336), (856, 300), (856, 500), (800, 500))), (B, ((1250, 330), (1310, 290), (1310, 510), (1250, 510)))): s.fill([f(*q) for q in p], tiles(None, d), r)
    for f, q in ((A, (752, 292, 812, 372)), (A, (1550, 250, 1598, 372)), (B, (-20, 250, 60, 372))): s.fill(box(f, *q), np.float32([206, 201, 194]), 1, 1.8); s.fill(box(f, q[0] - 4, q[1] - 6, q[2] + 4, q[1] + 2), (128, 120, 112), 4); s.shade(box(f, q[2] - 10, q[1] + 2, q[2], q[3]), .86)
    for f, x0, x1, y in ((A, 1120, 1210, 360), (A, 1520, 1575, 372)): s.fill(box(f, x0, y, x1, 520), tiles(None, (104, 66, 58)), r); s.fill(box(f, x0, y - 4, x1, y + 3), (74, 70, 70), 4)


def neighbour(s):
    s.h = 9; v = plaster((186, 185, 181), D, 180, 9, 1.7); s.fill(box(D, 100, 182, 745, 1412), v, 1); s.fill(box(D, 100, 152, 738, 186), (206, 204, 199), 2, 1.5); s.fill(box(D, 100, 149, 738, 153), (92, 90, 88), 4); s.shade(box(D, 100, 184, 736, 200), .84, .5); s.fill(box(D, 716, 186, 735, 1404), plaster((168, 167, 164), D, 180, 9, 1.7), 1); s.fill(box(D, 100, 310, 722, 350), (170, 167, 160), 2, 1.5); s.fill(box(D, 100, 306, 722, 311), (92, 90, 88), 4); s.shade(box(D, 100, 348, 718, 364), .8, .6)
    for x in (192, 300, 425, 536): s.fill([D(*q) for q in arc(x, 344, 9, 9, 0, 2 * np.pi, 16)], (204, 201, 194), 2)
    for q in ((215, 252, 302, 277), (443, 250, 530, 276), (590, 250, 662, 277)): s.fill(box(D, *q), (92, 90, 86), 4, 2); s.shade(box(D, q[0], q[1], q[2], q[1] + 7), .7)
    for q in NEIGH:
        x0, y0, x1, y1 = q; s.shade(box(D, x0 - 9, y0 - 12, x1 + 9, y1 + 16), .95); s.shade(box(D, x0 - 2, y0 - 6, x1 + 2, y0), .72); s.fill(box(D, *q), (218, 218, 216), 2); n = 3 if x1 - x0 > 120 else 2; w = (x1 - x0) / n; hm = y0 + (y1 - y0) * .34
        for k in range(n):
            for a, b in ((y0 + 6, hm - 3), (hm + 3, y1 - 6)): p = box(D, x0 + k * w + 6, a, x0 + (k + 1) * w - 6, b); z, m = s.mask(p); yy = np.linspace(0, 1, m.shape[0])[:, None, None]; s.put(z, m, np.float32([66, 74, 84]) + 26 * yy + GRAIN[z][..., None] * 5, 3); s.shade(box(D, x0 + k * w + 6, a, x0 + (k + 1) * w - 6, a + 4), .7)
        s.fill(box(D, x0 - 5, y1, x1 + 5, y1 + 9), (132, 129, 125), 4, 1); s.shade(box(D, x0 - 4, y1 + 9, x1 + 4, y1 + 15), .8, .3)
    s.fill(box(D, 100, 1098, 718, 1104), (160, 158, 154), 2); s.shade(box(D, 100, 1104, 718, 1108), .85); s.fill(box(D, 340, 1313, 400, 1348), (70, 68, 66), 4, 2); s.shade(box(D, 100, 1372, 735, 1404), .84, .4); s.h = 0


def pipe(s, f, x, y0, y1):
    s.shade(box(f, x + 6, y0 + 20, x + 14, y1), .84, .4); w = 6.5; r = s.mask(box(f, x - w, y0, x + w, y1)); z, m = r; cx = F(f(x, 0))[0]; u = (((np.arange(z[1].start, z[1].stop) + .5) / S - cx) / (w * Q / 8))[None, :, None]; tone = np.float32([104, 108, 112]) * np.clip(1.12 - .55 * np.abs(u + .3) ** 1.6, .4, 1.2); s.put(z, m, tone + GRAIN[z][..., None] * 2.5, 4)
    s.fill([f(*q) for q in ((x - 19, y0 - 28), (x + 19, y0 - 28), (x + 16, y0 - 8), (x + 7, y0 + 8), (x - 7, y0 + 8), (x - 16, y0 - 8))], (62, 60, 62), 4, 2.5); s.fill(box(f, x - 19, y0 - 30, x + 19, y0 - 25), (104, 102, 102), 4)
    for y in range(int(y0) + 120, int(y1) - 90, 190): s.fill(box(f, x - 9, y, x + 9, y + 6), (78, 80, 84), 4)
    s.fill(box(f, x - 9.5, y1 - 52, x + 9.5, y1), (50, 50, 52), 4, 2)


def square(s):
    """Granite setts of our Krakow square, toned grey, with the pale gutter slabs that run along the houses."""
    c = np.asarray(Image.open(PAVE).convert('RGB')).astype(np.float32); y0 = FOOT; sy = np.interp(Y, [y0, 866, 941], [812, 872, 941]); sx = X + 14 * np.sin(Y / 29.); v = np.dstack([ndi.map_coordinates(c[..., i], [sy, X], order=1, mode='nearest') for i in range(3)]).astype(np.float32); g = lum(v); lo = cv2.GaussianBlur(g[..., 0], (0, 0), 28)[..., None]; t = np.clip((Y - y0) / 140, 0, 1)[..., None]; v = (g - lo) * 1.02 + 150 + 8 * t; ch = (np.dstack([ndi.map_coordinates(ndi.gaussian_filter(c[..., i], 1.2), [sy, X], order=1, mode='nearest') for i in range(3)]).astype(np.float32)); ch = ch - lum(ch); v = v * np.float32([1.0, .985, .955]) + (ch - ch[820:].mean((0, 1))) * .55
    v = v + (3. * noise((5, 30), 71) + 2.5 * noise((12, 70), 72))[..., None]
    # near-wall pavement: smaller setts, then slabs of the gutter
    a, b = F(D(0, 1522))[1], F(D(0, 1558))[1]; slab = np.clip(Y - a + .5, 0, 1) * np.clip(b - Y + .5, 0, 1); n = noise(1.0, 73) * 2.6 + noise((3, 14), 74) * 2.2; w = 74; j = np.exp(-(((X + 21) % w - w / 2) / .9) ** 2) * 34; m = (a + b) / 2; sl = np.float32([176, 172, 164]) + (n - j)[..., None]; sl = sl - 30 * (np.exp(-((Y - a) / 1.0) ** 2) + 1.5 * np.exp(-((Y - b) / 1.2) ** 2))[..., None]; v = v * (1 - slab[..., None]) + sl * slab[..., None]
    foot = np.exp(-np.clip(Y - y0, 0, None) / 4.) * .34 + np.exp(-np.clip(Y - y0, 0, None) / 22.) * .10; v = v * (1 - foot)[..., None]; big = up(v).astype(np.float32); m = up(np.clip(Y - y0 + .5, 0, 1)); yy = (np.arange(H * S) + .5) / S; m = np.broadcast_to(np.clip((yy - y0) * S + .5, 0, 1)[:, None], (H * S, W * S)).astype(np.float32); s.put(np.s_[0:H * S, 0:W * S], m, big, 7)
    for x, y, rx, ry in ((66 + 19, 303, 12.5, 1.5), (175, 279, 6.5, .9), (300, 312, 9, 1.4)): p = arc(x, y, rx, ry, 0, 2 * np.pi, 40); s.fill(p, (92, 88, 84), 4, 3); s.shade(arc(x, y - .15, rx * .86, ry * .74, 0, 2 * np.pi, 40), .86)


def lamp(s):
    """Two bell-shaped lanterns at different heights on one cast-iron post, as on the square."""
    s.h = 20; fx, fy = LAMP['foot']; s.shade([(fx - 6, fy - .3), (fx + 9, fy - .5), (fx + 8, fy + .7), (fx - 4, fy + .8)], .7, 1.2); i, hi = (38, 42, 44), (86, 92, 94)
    def col(x0, x1, y0, y1, x2=None, x3=None):
        x2, x3 = x0 if x2 is None else x2, x1 if x3 is None else x3; s.fill([D(x0, y0), D(x1, y0), D(x3, y1), D(x2, y1)], i, 4, 2.4); a, b, c, d = x0 + (x1 - x0) * .22, x0 + (x1 - x0) * .42, x2 + (x3 - x2) * .22, x2 + (x3 - x2) * .42; s.fill([D(a, y0), D(b, y0), D(d, y1), D(c, y1)], (68, 74, 76), 4, 2)
    col(301, 318, 430, 780); col(299, 321, 780, 1090); col(296, 324, 1100, 1350); col(284, 330, 1350, 1376); col(290, 324, 1376, 1452, 284, 330); col(268, 344, 1470, 1545); col(262, 350, 1545, 1562); col(276, 336, 1452, 1472, 268, 344)
    for y, w in ((428, 9), (640, 15), (770, 17), (1092, 24), (1106, 20)): col(310 - w, 310 + w, y, y + 11)
    s.fill([D(*q) for q in arc(310, 420, 7, 14, 0, 2 * np.pi, 20)], i, 4)
    def arm(p, w=6.): q = np.array(spline(p, 14)); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; n = np.c_[-d[:, 1], d[:, 0]] * w / 2; s.fill([D(*t) for t in np.vstack([q + n, (q - n)[::-1]])], i, 4)
    arm([(306, 632), (303, 585), (290, 548), (266, 534), (248, 548), (244, 580), (245, 606)]); arm([(304, 560), (280, 566), (262, 590), (250, 580)], 3.5); arm([(312, 764), (326, 774), (352, 790), (372, 812), (374, 850), (374, 882)]); arm([(314, 836), (338, 826), (358, 836), (370, 860)], 3.5)
    for cx, y in ((243, 604), (379, 879)):
        s.fill([D(*q) for q in arc(cx, y + 58, 27, 38, 0, np.pi, 30)], (196, 198, 190), 8, 2); s.shade([D(*q) for q in arc(cx + 9, y + 58, 17, 34, 0, np.pi, 30)], .86, .2); p = [(cx - 20, y), (cx + 20, y), (cx + 25, y + 26), (cx + 40, y + 44), (cx + 56, y + 50), (cx + 56, y + 57), (cx - 56, y + 57), (cx - 56, y + 50), (cx - 40, y + 44), (cx - 25, y + 26)]; s.fill([D(*q) for q in p], i, 4, 2.4); s.fill([D(*q) for q in ((cx - 14, y + 3), (cx - 6, y + 3), (cx - 12, y + 30), (cx - 26, y + 47), (cx - 40, y + 50), (cx - 20, y + 28))], hi, 4, 2); col(cx - 9, cx + 9, y - 16, y)
    s.h = 0


def shadow(s):
    """Soft shade of the gables on the wall behind them."""
    m = np.zeros((H, W), np.uint8)
    for h in HOUSES:
        g = [F(h['f'](*q)) for q in (spline(h['gable']) if 'ped' not in h else h['gable'])]; cv2.fillPoly(m, [np.int32(g)], 255)
        if 'ped' in h: (a, b, y), (px, py) = h['ped']; cv2.fillPoly(m, [np.int32([F(h['f'](*q)) for q in ((a, y), (px, py), (b, y))])], 255)
    m = m.astype(np.float32) / 255; k = .30 * cv2.GaussianBlur(np.roll(m, (4, 7), (0, 1)), (0, 0), 4.) + .22 * cv2.GaussianBlur(m, (0, 0), 16.); s.c *= (1 - up(k))[..., None]


def weather(c, plain, edge):
    """Walls: broad stains, faint vertical runs, dirt washed down from sills and mouldings."""
    d = np.zeros((H, W), np.float32); r = np.zeros(W, np.float32); e = cv2.GaussianBlur(edge, (3, 1), 0)
    for y in range(H): d[y] = r; r = np.maximum(r * .955, e[y])
    runs = np.clip(noise((26, 1.3), 81) * .5 + noise((40, 4.), 82) * .5 + .3, 0, 2.2); k = .022 * noise(34, 83) + .020 * noise((13, 8), 84) + .014 * noise((30, 2.), 85); k = 1 + plain * (k - .062 * d * runs); warm = plain * .012 * noise(22, 86); return c * (k[..., None] + warm[..., None] * np.float32([1, .1, -1.2]))


def build():
    prepare(); s = Sheet(); back(s); shadow(s); s.o = 2; roofs(s); neighbour(s); [house(s, h) for h in HOUSES]; [pipe(s, *p) for p in PIPES]; s.o = 3; square(s); lamp(s)
    a = s.a.reshape(H, S, W, S).mean((1, 3)); c = (s.c * s.a[..., None]).reshape(H, S, W, S, 3).mean((1, 3)) / np.maximum(a, 1e-3)[..., None]; pick = lambda m: np.asarray(m, np.float32).reshape(H, S, W, S).mean((1, 3)); c = weather(c, pick(((s.kind == 1) | (s.kind == 2)) & (s.own < 3)), pick((s.kind == 4) & (s.own < 3))); blur = cv2.GaussianBlur(c, (0, 0), .8); c = c + (c - blur) * .25
    own = np.argmax(np.stack([pick(s.own == k) for k in (0, 1, 2, 3)]) + np.float32([-.5, 0, .001, .002])[:, None, None], 0); a = np.where(a < .05, 0, np.where(a > .97, 1, a)); own = np.where(a > 0, np.maximum(own, 1), 0); m = np.dstack([c, a * 255]).round().clip(0, 255).astype(np.uint8); m[a == 0] = 0
    lampm = pick((s.house == 20) & (s.own == 3)); hid = np.argmax(np.stack([pick(s.house == k) for k in range(10)]), 0) * (own == 2); kind = {k: pick(s.kind == n) for k, n in dict(glass=3, metal=4, vault=5, tile=6, bulb=8, wood=9).items()}
    return m, own.astype(np.uint8), dict(street=(own == 3) & (lampm < .3), lamp=lampm > .3, iron=np.where(own == 3, lampm, 0), house=hid, **kind)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    v = np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]; v[ex['glass'] > .5] = [250, 230, 60]; v[ex['vault'] > .5] = [120, 60, 160]; v[ex['lamp']] = [255, 0, 0]; Image.fromarray(v).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
