#!/usr/bin/env python3
"""Czestochowa, Jasna Gora (Lubomirski Gate and the tower) BASE V2: local repair of our own master (magenta original of 2026-11-30). No generation, no photo pixels.

After photos of the gate (unlimphotos.com 93315114) and of the monastery (krakowbooking.de), looked at only:
1. The tower stands 24 px lower behind the roofs, so the cross has a safe margin; dark iron cross and ball instead of gilded ones.
2. The archangel's sword is held nearly level above the head instead of slanting up; the red marks on the shield are gone.
3. Weathered grey-beige sandstone instead of saturated ochre on the gate and walls; turquoise ground of the mosaic instead of dark grey.
4. Two birds removed. True alpha from the chroma key, also in the arch, the belfry and the ironwork; magenta and green fringes removed.
5. Hard ownership: tower, monastery and inner courtyard behind / gate, walls, balustrade and iron fence / square with the planting bed.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/czestochowa-jasna-gora-local-intake-bf5db20f651c264c/master.png'
DY = 24                                                                   # the tower is lowered by this many rows
z1 = lambda *p: [(740 + a / 4, 520 + b / 4) for a, b in p]
FOOT = ([0, 9, 10, 70, 71, 183, 184, 236, 237, 251, 252, 355, 356, 387, 388, 395, 396, 612, 613, 652, 653, 750, 751, 761, 762, 805, 806, 903, 904, 951, 952, 1074, 1107, 1167, 1190, 1313, 1447, 1671],
        [860, 860, 861, 861, 858, 857.5, 858, 857, 856.5, 856.5, 858, 858, 855, 855, 850.5, 850.5, 851, 847.5, 852, 852, 854.5, 854.5, 852, 852, 852.5, 852.5, 851.5, 851.5, 852, 852, 850.5, 849.5, 848, 838.5, 835, 837, 845, 853])
OPEN = [(396.5, 853), (396.5, 700), (398, 692), (396.5, 684), (396, 659), (400, 648), (407, 637), (416, 626.5), (427, 617), (439, 610.5), (452, 605), (465, 601.8), (477, 600), (490, 599.6), (508, 599.8), (522, 602), (534, 606), (545, 611), (558, 618), (570, 626), (581, 635.5), (590, 645), (596, 648), (595.5, 680), (594, 692), (596, 700), (596, 846), (612, 853)]
# right outline of the gate, wall, pier finials and balustrade against the monastery behind
RIGHT = [(700, 90), (790, 505), (786.5, 520), (756.5, 549), (757, 567), (762, 582), (757.5, 602), (757, 671)] + z1((60, 612), (75, 598), (88, 562), (130, 548), (135, 522), (92, 480), (92, 455), (130, 430), (145, 406), (162, 430), (204, 455), (204, 480), (165, 522), (170, 546), (225, 564), (225, 598), (276, 615), (246, 632), (232, 660), (234, 716), (640, 718), (660, 700), (596, 682), (578, 665), (632, 645), (632, 605), (690, 594), (706, 556), (660, 520), (660, 490), (700, 464), (715, 444), (730, 464), (770, 490), (770, 520), (732, 556), (742, 594), (797, 606), (797, 636), (846, 653), (826, 668), (808, 700), (808, 818), (1650, 818), (1654, 746), (1616, 728), (1666, 708), (1668, 680), (1725, 664), (1735, 640), (1703, 604), (1703, 578), (1740, 550), (1752, 520), (1768, 550), (1808, 578), (1808, 604), (1770, 640), (1780, 660), (1838, 678), (1838, 700), (1894, 718), (1862, 746), (1862, 804), (1842, 850), (1842, 1170)) + [(1194, 813), (1672, 823), (1672, 941), (0, 941), (0, 90)]
BALUSTERS = [740 + a / 4 for a in (920, 1003, 1087, 1167, 1253, 1335, 1415, 1497, 1580)]
BAL_Y, BAL_W = [735, 740, 741, 746, 750, 757, 762, 768, 773, 777, 778, 783], [8, 8, 5, 4.2, 4.6, 6.6, 7.2, 5.6, 3.8, 5.5, 8, 8]
ROOF = [(1060, 611.5), (1131, 612.5), (1131, 599), (1141, 599), (1141.5, 617), (1163, 637), (1163.5, 631), (1167, 626), (1175, 627), (1176, 641), (1184, 649), (1199, 657.5), (1199, 663), (1216, 650.5), (1238, 638), (1250, 636), (1250, 700), (1060, 700)]      # what stands in front of the tower
EXTRA = {}


def rows(v, d): return np.roll(v, d, 0) * ((Y >= d)[..., None] if v.ndim == 3 else (Y >= d))


def tower(c, al):
    front = poly(ROOF, 0) > .5; z = (X >= 1094) & (X < 1240) & (Y < 670) & ~front; t = np.where(z, al, 0); tc = c.copy(); top = z & (Y < 66); l = lum(c); tc = np.where(top[..., None], l * .50 * np.array([.94, 1.02, 1.0]) + 14, tc)
    a2, c2 = rows(t, DY), rows(tc, DY); al = np.where(z, 0, al); under = (X >= 1094) & (X < 1240) & front; ta = a2 * ((X >= 1094) & (X < 1240) & (Y < 670)); o = al + ta * (1 - al)
    c = np.where((o > 0)[..., None], (c * al[..., None] + c2 * (ta * (1 - al))[..., None]) / np.maximum(o, 1e-4)[..., None], c); EXTRA['tower'] = (ta > .5) & ~under; return c, o


def sword(c, al):
    """Blade and pommel of the master turned about the grip."""
    m = np.maximum(poly([(439.5, 182.5), (444, 176), (449, 178), (486, 137), (487, 130), (478, 134), (441, 173), (440.5, 178)], 0), poly([(427, 191), (433, 187), (437, 191), (431, 198), (426, 198)], 0)); a0 = al * (m > .5); p = np.dstack([c * a0[..., None], a0]); al = np.where(m > .5, 0, al)
    th = np.deg2rad(34); cx, cy = 438., 185.5; u, v = X - cx, Y - cy; far = u > 4; u = u + 3.4 * far; v = v - 1.0 * far; sx, sy = cx + u * np.cos(th) + v * np.sin(th), cy - u * np.sin(th) + v * np.cos(th); q = np.dstack([ndi.map_coordinates(p[..., i], [sy, sx], order=1) for i in range(4)]); qa = q[..., 3]
    qc = q[..., :3] / np.maximum(qa, 1e-3)[..., None]; o = al + qa * (1 - al); return np.where((qa > 0)[..., None], (c * al[..., None] + q[..., :3] * (1 - al)[..., None]) / np.maximum(o, 1e-4)[..., None], c), o


def fence(c, al):
    """Iron bars: darker than the wall right beside them; behind the bars the dark window panes keep to the bar columns."""
    l = lum(c)[..., 0]; loc = ndi.grey_dilation(ndi.gaussian_filter(l, .4), (1, 13)); d = (l < .70 * loc) | (l < 82); top = np.interp(X, [1198, 1325, 1437, 1537, 1672], [719, 708, 700.5, 690.5, 679]); base = np.interp(X, [1194, 1300, 1447, 1600, 1672], [813, 815.5, 818, 822, 823.5]); post = np.maximum.reduce([(abs(X - x) < 8) & (Y > y) for x, y in ((1315.5, 690), (1448, 676), (1603, 658))])
    z = (X > 1198) & (Y < base) & ((Y > top) | post); col = np.median(np.where(d, 1., 0.)[778:792], 0) > .5; col = np.broadcast_to(ndi.binary_dilation(col), (H, W)); pane = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in ((1258, 711, 1285, 736), (1394, 740, 1420, 777), (1500, 738, 1524, 777)): pane |= (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    d &= ~((X > 1371) & (X < 1391) & (Y > 702)) | ((abs(X - 1384.5) < 2.6) | (abs(X - 1376.6) < 2.6)); rail = pane & (Y < 731) & (Y > 718); d = np.where(pane & ~rail, d & col, d); sky = z & (al < .999) & (X > 1536) & (Y < 716); knob = (abs(X - 1603) < 9.5) & (Y > 655) & (Y < 692) & (al > 0); return z & (d | sky & (al > 0)) | knob


def build():
    c0 = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al = matte(c0); al = np.where(Y > 720, 1, al); c = f.copy()
    u8 = c.clip(0, 255).astype(np.uint8); m = np.zeros((H, W), np.uint8); m[686:699, 797:808] = 1; m[665:671, 929:936] = 1; c = np.where(m[..., None] > 0, cv2.inpaint(u8, m, 4, cv2.INPAINT_TELEA).astype(np.float32), c)      # birds
    al = np.where((X >= 230) & (X < 236.5) & (Y > 630) & (Y < 652), 0, al)
    icon = np.clip(1.5 - np.hypot((X - 503.8) / 39.5, (Y - 441) / 45.) , 0, 1) > .5; ex = np.clip(np.minimum(c[..., 0], c[..., 2]) - c[..., 1] - 2, 0, None) * (Y < 720) * ~icon; c[..., 0] -= ex; c[..., 2] -= ex
    iron = (X > 1198) & (Y > 655) & (Y < 735); g = np.clip(c[..., 1] - np.maximum(c[..., 0], c[..., 2]) - 3, 0, None) * iron; c[..., 1] -= g; rim = (ndi.minimum_filter(al, 5) < 1) & (Y < 690); g = np.clip(c[..., 1] - .5 * (c[..., 0] + c[..., 2]) - 5, 0, None) * rim * (lum(c)[..., 0] > 105); c[..., 1] -= g
    r2 = (ndi.minimum_filter(al, 7) < 1) & (Y < 712) & ~icon; c[..., 0] = np.where(r2, np.minimum(c[..., 0], 1.09 * c[..., 1] + 4), c[..., 0]); c[..., 1] = np.where(r2, np.minimum(c[..., 1], np.maximum(c[..., 2] + 34, c[..., 2] * 1.12 + 5)), c[..., 1])      # stone and copper hues on the outline
    l = lum(c); st = np.maximum(poly([(499, 241), (529, 241), (529, 281), (499, 281)], 1), 0); c = mix(c, l * np.array([1.05, .995, .89]), st * np.clip((c[..., 0] - c[..., 1] - 14) / 10, 0, 1))                                             # shield
    c, al = sword(c, al); c, al = tower(c, al)
    hole = poly(OPEN, 0) > .5; r = poly(RIGHT, 0) > .5; foot = np.interp(X, *FOOT); gap = (X > 957) & (X < 1149) & (Y > 735) & (Y < 783); w = np.interp(Y, BAL_Y, BAL_W); gap &= ~np.logical_or.reduce([abs(X + .5 - b) < w for b in BALUSTERS]); bars = fence(c, al)
    own = np.where(r & ~hole & ~gap | bars, 2, 1); own = np.where((Y >= foot) & ~hole | (Y >= 851) & hole, 3, own); own = np.where((X > 1238) & (Y < 655) , 1, own)
    first = np.where((al <= 0) & hole, Y, 9999).min(0); own = np.where(hole & (Y < 664) & (Y < first) & (first < 672) & (X < 592), 2, own); own = np.where(hole & (X < 402) & (Y < 664) & (np.cumsum((al <= 0) & hole, 1) == 0), 2, own); own = np.where((X > 740) & (X < 792) & (Y < 551) & (own == 1), 2, own)      # soffit and cornice up to the sky
    gate = (own == 2) & (X < 790) & ~((X > 757) & (Y > 600)) & ~((X < 236.5) & (Y > 560)); wall = (own == 2) & ~gate & ~bars; g = cv2.GaussianBlur(gate.astype(np.float32), (0, 0), .8) * (own == 2) * ~icon; l = lum(c); patch = noise(26, 601) * .5 + noise(7, 602) * .5
    streak = ndi.gaussian_filter(np.random.default_rng(603).normal(0, 1, (H, W)), (22, 1.6)); streak /= streak.std(); v = l * np.array([1.075, 1.0, .845]) * (.985 + .022 * patch - .018 * np.clip(streak, 0, 2.5))[..., None]; c = mix(c, v, .56 * g); c = mix(c, l * np.array([1.045, 1.0, .885]), .38 * wall.astype(np.float32))
    sat = c.max(-1) - c.min(-1); q = icon * np.clip((44 - sat) / 16, 0, 1) * np.clip((Y - 396) / 2, 0, 1) * np.clip((lum(c)[..., 0] - 58) / 26, 0, 1); q = cv2.GaussianBlur(q.astype(np.float32), (0, 0), .6); c = mix(c, lum(c) * np.array([.80, 1.12, 1.02]) * 1.18 + 8, .85 * q)      # mosaic ground
    al = np.where(al < .06, 0, np.where(al > .97, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0
    EXTRA.update(gate=gate, bars=bars & (al > 0), hole=hole); return m, own.astype(np.uint8), EXTRA


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, _ = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
