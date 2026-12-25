#!/usr/bin/env python3
"""Radom, old town hall BASE V2: local repair of our own master (magenta original of 2026-11-30). No generation, no photo pixels.

After photos of the hall published by CIT Radom and by PAP/dzieje.pl (looked at only):
1. Continuous grooved parapet ("blanki") over the main body, the tower and the low wing instead of a classical cornice with piers.
2. A projecting, higher pavilion at the right end; one bay of full height left of the tower, then the lower wing.
3. Plain jointed plaster between the windows: pilasters, quoins and the middle cornice are gone. A window and a slit in the tower.
4. Smaller clock, stone relief of the arms instead of the painted plaque, eagle relief over the balcony, white window frames.
5. A long lawn with a stone kerb on the left, plain turf in the right bed, three cast-iron street lamps. True alpha, spill removed.
6. Hard ownership: neighbour and hedge behind / town hall with the old tenement / square with lawns and lamps.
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
SRC = REPO / 'assets/wallpapers/candidates/radom-ratusz-local-intake-c38a8adce93a2df2/master.png'
TURF = REPO / 'assets/wallpapers/scenes/kielce-palac-biskupow/base_reference.png'
UP = [628.5, 726.5, 825, 962, 1060, 1158.5, 1287, 1378, 1468.5, 1558]          # axes of the upper windows
BAY, TOWER_AXIS, PAV = 349, 475, 1512                                     # axis of the bay left of the tower, tower axis, left edge of the pavilion
SHIFT = 279.5                                                             # the bay is the column of the first window moved left
SLITS = [BAY + 1.5, 474.5, 630, 726, 823.5, 962, 1157, 1290.5, 1379, 1468.5, 1557]
# parapets: x0, x1, top, bottom, groove spacing, wall x0, wall x1
PARAPETS = dict(wing=(88, 298, 452, 482, 22), bay=(296, 402, 352, 388, 24), main=(550, 1511, 352, 388, 24), pavilion=(1507, 1642, 310, 350, 24), tower=(394, 556, 104, 151, 24))
SIDE = [(556, 104), (574, 117), (574, 160), (556, 151)]                    # receding face of the tower parapet
LAMPS = [(424, 834), (906, 834), (1250, 835)]                              # foot of each street lamp
LAMP_H = 158
LAWN_L = [(-4, 814), (872, 814), (900, 834), (-4, 834)]
LAWN_R = [(1310, 803), (1520, 803), (1612, 819), (1386, 820)]
BED = [(1294, 801), (1522, 801), (1560, 810), (1294, 810)]                 # back edge of the right bed, higher than the foot of the wall behind it
FOOT = ([0, 84, 85, 92, 93, 299, 300, 398, 399, 552, 553, 940, 941, 1200, 1201, 1642, 1643, 1671], [802, 802, 804, 804, 802.5, 804, 805.5, 805.5, 807, 807, 806.5, 806.5, 813.5, 813.5, 808, 808, 806, 806])


# joinery inside its arch: axis, half width, crown row, foot row, height of the arch
FRAMES = [(a, 22.8, 499.5, 588 if a == 1060 else 601, 23) for a in UP + [BAY]] + [(a, 22., 665, 752, 22) for a in (627.5, 726.5, 824.5, 962, 1158.5, 1288, 1379, 1469, 1558, BAY - 1)] + [(473.5, 22.8, 666, 752, 23), (TOWER_AXIS, 17, 499.5, 601, 23)] + [(a, 18.8, y, f, 19) for a in (147.5, 243.5) for y, f in ((531.5, 613.5), (681.5, 755))]


EXTRA = {}


def window_mask(ax, sx=1.):
    """Second-floor window with its archivolt, imposts, jambs and sill."""
    u = (X + .5 - ax) / sx; arch = (Y + .5 < 524) & (np.hypot(u / 34.6, (Y + .5 - 523) / 36.6) < 1); return np.maximum(arch, ((abs(u) < 39.5) & (Y >= 521) & (Y < 529)) | ((abs(u) < 35) & (Y >= 528) & (Y < 604))).astype(np.float32)


def plaster(c0, seed=0):
    """Jointed plaster of the upper wall: tone and grain of the blank tower front of the master, faint block joints."""
    s = c0[468:592, 424:524]; tone = s.reshape(-1, 3).mean(0); g = lum(s)[..., 0]; g = g - ndi.gaussian_filter(g, 12); t = np.block([[g, g[:, ::-1]], [g[::-1], g[::-1, ::-1]]]); th, tw = t.shape; grain = t[(Y.astype(int) + 31) % th, (X.astype(int) + 17) % tw]
    v = np.array([227, 201, 163.]) * (1 + .012 * noise(26, 401) + .008 * noise(6, 402))[..., None] + 1.0 * grain[..., None]; p = 15.7; row = np.floor((Y - 7) / p); d = (Y - 7) - row * p; joint = np.clip(1.15 - d, 0, 1) * .115 - np.clip(1 - abs(d - 1.8), 0, 1) * .035
    off = (row % 2) * 24.5 + 7 * np.sin(row * 2.3); dv = (X - off) % 49; joint = np.maximum(joint, np.clip(1.0 - dv, 0, 1) * .075); streak = np.clip(noise(1, 403), 0, 3) * 0; w = .8 + .35 * np.clip(noise(14, 404), -1, 1); return v * (1 - joint * w - streak)[..., None]


def parapet(c, al, key, seed):
    """Projecting grooved band with a sheet-metal cap, small corbels and the shadow below."""
    x0, x1, t, b, sp = PARAPETS[key]; s = c.copy(); m = poly([(x0, t), (x1, t), (x1, b), (x0, b)], 0); v = np.array([233, 208, 170.]) * (1 + .013 * noise(7, seed) + .016 * noise(.8, seed + 1))[..., None]; v = v * (1 - .05 * np.clip((Y - t) / (b - t), 0, 1))[..., None]; c = mix(c, v, m); al = np.maximum(al, m)
    n = round((x1 - x0) / sp); step = (x1 - x0) / n; it = [('r', (x0, t + 2, x1, t + 3.2), (170, 150, 122)), ('r', (x0, b - 3.4, x1, b - 2.4), (246, 228, 196)), ('r', (x0, b - 2.4, x1, b), (148, 126, 98))]
    for i in range(1, n): x = x0 + i * step; it += [('r', (x - 1.5, t + 7, x + .6, b - 6.5), (142, 119, 90)), ('r', (x + .6, t + 7, x + 1.4, b - 6), (247, 230, 199))]
    k = max(2, round((x1 - x0) / 8.)); q = (x1 - x0) / k
    for i in range(k): x = x0 + i * q; it += [('r', (x + 1.2, b, x + q - 1.6, b + 3.4), (190, 164, 130)), ('r', (x + q - 1.6, b, x + q + 1.2, b + 3.8), (104, 86, 66))]
    it += [('r', (x0 - 1.5, t - 1.6, x1 + 1.5, t + 1.2), (92, 92, 90)), ('r', (x0 - 1.5, t - 1.6, x1 + 1.5, t - .7), (140, 141, 139))]
    c, al = sticker(c, al, x0 - 3, t - 4, x1 + 4, b + 5, it, seed=seed); sh = np.clip(1 - (Y - b - 2) / 13, 0, 1) * (Y >= b + 1) * np.clip(X - x0 - 3, 0, 1) * np.clip(x1 - 3 - X, 0, 1); return c * (1 - .26 * sh)[..., None], al


def resample(v, cx_new, cy_new, cx, cy, kx, ky): return ndi.map_coordinates(v, [cy + (Y + .5 - cy_new) / ky - .5, cx + (X + .5 - cx_new) / kx - .5], order=1)


def warp(c, m, *q): return np.dstack([resample(c[..., i], *q) for i in range(3)]), resample(m, *q)


def white_frames(c):
    """Brown joinery becomes white painted wood, its own light and shade kept."""
    zone = np.zeros((H, W), np.float32)
    for x, hw, top, foot, ry in FRAMES: zone = np.maximum(zone, ((abs(X + .5 - x) < hw) & (Y >= top + ry) & (Y < foot)) | ((Y < top + ry) & (np.hypot((X + .5 - x) / hw, (Y + .5 - top - ry) / ry) < 1)))
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; k = np.clip((r / np.maximum(g, 1) - 1.06) / .12, 0, 1) * np.clip((r - b - 6) / 14, 0, 1) * zone; k = np.maximum(k, .8 * cv2.GaussianBlur(k, (0, 0), .5) * zone); EXTRA['frames'] = k; l = lum(c)[..., 0]; v = np.clip(100 + 1.42 * l, 104, 238); return mix(c, v[..., None] * np.array([1.0, .985, .955]), k)


def relief(c, c0):
    """The painted arms of the master as a small weathered stone relief under the clock."""
    m = np.zeros((H, W), np.float32); m[401:466, 446:501] = 1; r, g, b = c0[..., 0], c0[..., 1], c0[..., 2]; sh = np.clip((1.62 - 0 - g / np.maximum(r, 1) * 1.3) / .3, 0, 1); shield = poly([(447.5, 402.5), (497.5, 402.5), (497.5, 443), (493, 452), (485, 458), (473.5, 463), (461, 458), (452, 452), (447.5, 443)], .3); l = lum(c0)[..., 0]
    st = (112 + .52 * l)[..., None] * np.array([1.0, .885, .71]); q = (TOWER_AXIS - .5, 372, 472.5, 432.5, .76, .68); v, a = warp(st, shield * m, *q); d = ndi.shift(a, (2, 2), order=1); c = c * (1 - .30 * np.clip(cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.4) - a, 0, 1))[..., None]; return mix(c, v, a)


def eagle(c, al, x, y):
    """Shallow eagle relief of the same stone as the wall."""
    half = [(0, -19), (3, -18.5), (4.4, -16), (2.6, -13.5), (3.4, -10), (7, -12), (10, -17), (14, -19), (17.4, -16), (19, -10), (18.4, -3), (16.4, 4), (15.4, -1), (14, 7), (12.4, 1), (10.8, 9.5), (9.2, 3), (7.2, 9), (6.6, 12), (10.4, 15), (7, 15.4), (4, 11.4), (5.4, 17), (2.2, 16.2), (0, 20)]; pts = [(x + a, y + b) for a, b in half] + [(x - a, y + b) for a, b in half[::-1]]
    off = lambda d: [(a + d, b + d) for a, b in pts]; it = [('p', off(1.5), (150, 128, 100)), ('p', off(-.8), (250, 236, 208)), ('p', pts, (229, 209, 176))]
    for s in (-1, 1): it += [('p', [(x + s * a, y + b), (x + s * (a + .9), y + b), (x + s * (a + .2), y + e), (x + s * (a - .7), y + e)], (184, 160, 128)) for a, b, e in ((8.6, -9, 5), (11.4, -13, 5), (14.2, -14, 3), (16.4, -11, -1))]
    it += [('p', [(x - 3, y - 6), (x + 3, y - 6), (x + 2.6, y + 5), (x, y + 8), (x - 2.6, y + 5)], (240, 223, 192)), ('r', (x - .5, y - 5, x + .5, y + 6), (186, 162, 130)), ('p', [(x - 3, y - 20), (x + 3, y - 20), (x + 3.6, y - 24), (x + 1.4, y - 22), (x, y - 25), (x - 1.4, y - 22), (x - 3.6, y - 24)], (212, 190, 156))]
    return sticker(c, al, x - 24, y - 28, x + 24, y + 25, it, seed=70)


def slit(c, al, x, y0, y1, seed):
    it = [('r', (x - 7.4, y0 - 3.6, x + 7.4, y1 + 1), (238, 218, 185)), ('r', (x - 7.4, y1 + .6, x + 7.4, y1 + 2.8), (120, 102, 80)), ('r', (x - 4.4, y0 - .6, x + 4.4, y1 + .6), (120, 100, 78)), ('r', (x - 3.4, y0 + 1, x + 4.2, y1), (52, 50, 50)), ('r', (x - 1.4, y0 + 3.5, x + 3.2, y1), (74, 78, 84))]; return sticker(c, al, x - 10, y0 - 6, x + 10, y1 + 5, it, seed=seed)


def lamp(c, al, x, f, seed):
    """Cast-iron lantern on a fluted post, as in the photos of the square."""
    h = LAMP_H; t = f - h; dk, md, lt = (30, 34, 35), (48, 54, 55), (98, 106, 106); it = []; r = lambda y0, y1, w: it.extend([('r', (x - w, y0, x + w, y1), dk), ('r', (x - w * .72, y0, x - w * .05, y1), md), ('r', (x - w * .55, y0, x - w * .30, y1), lt)])
    r(f - 5, f, 6.4); r(f - 8, f - 5, 5.2); r(f - 27, f - 8, 4.0); r(f - 29.5, f - 27, 5.0); r(f - 47, f - 29.5, 2.8); r(f - 49, f - 47, 4.0); r(t + 34, f - 49, 1.75); r(t + 62, t + 64.4, 3.2); r(t + 36, t + 38.6, 3.6)
    it += [('p', [(x - 5, t + 34), (x + 5, t + 34), (x + 3, t + 37), (x - 3, t + 37)], dk), ('p', [(x - 8.8, t + 12), (x + 8.8, t + 12), (x + 5.2, t + 34), (x - 5.2, t + 34)], dk), ('p', [(x - 7.4, t + 13.6), (x - .5, t + 13.6), (x - .5, t + 32.6), (x - 4.6, t + 32.6)], (206, 210, 206)), ('p', [(x + .5, t + 13.6), (x + 7.4, t + 13.6), (x + 4.6, t + 32.6), (x + .5, t + 32.6)], (178, 184, 184)),
           ('p', [(x - 10.4, t + 12.4), (x + 10.4, t + 12.4), (x + 5, t + 5.4), (x - 5, t + 5.4)], dk), ('p', [(x - 7.4, t + 11), (x - 3.4, t + 11), (x - 2.6, t + 6.4), (x - 4.4, t + 6.4)], lt), ('r', (x - 3.4, t + 3, x + 3.4, t + 5.6), md), ('p', [(x - 1.4, t + 3), (x + 1.4, t + 3), (x + .3, t - 3), (x - .3, t - 3)], dk)]
    return sticker(c, al, x - 13, t - 5, x + 13, f + 1, it, seed=seed)


def glass(k): x, f = LAMPS[k]; t = f - LAMP_H; return [(x - 7.4, t + 13.6), (x + 7.4, t + 13.6), (x + 4.6, t + 32.6), (x - 4.6, t + 32.6)]


def facade(c0, f, al):
    c = f.copy(); s = c.copy(); k = int(SHIFT + .5)                                            # bay of full height left of the tower
    rows = np.where(np.arange(H) > 797, np.clip(1595 - np.arange(H), 0, H - 1), np.arange(H)); z = (X >= 300) & (X < 399) & (Y >= 380) & (Y < 806); c[z] = s[rows][:, np.clip(np.arange(W) + k, 0, W - 1)][z]; al = np.where((X >= 299) & (X < 400) & (Y >= 352) & (Y < 810), 1, al)
    z = (X >= 549) & (X < 562) & (Y >= 604) & (Y < 800); c[z] = c[:, np.clip(np.arange(W) + 14, 0, W - 1)][z]
    for x0, d in ((874, -42), (1198, 50)): z = (X >= x0) & (X < x0 + 44) & (Y >= 600) & (Y < 641); c[z] = c[:, np.clip(np.arange(W) + d, 0, W - 1)][z]      # string course without the pilaster breaks
    win, _ = warp(s, s[..., 0] * 0, TOWER_AXIS, 545, 628.5, 545, .74, 1); wall = plaster(c0); keep = np.zeros((H, W), np.float32)
    for a in UP + [BAY]: keep = np.maximum(keep, window_mask(a))
    keep = np.maximum(keep, poly([(992, 587), (1141, 587), (1141, 672), (992, 672)], 0)); belfry = np.maximum.reduce([((np.hypot((X + .5 - a) / 20, (Y + .5 - 200) / 21.6) < 1) & (Y < 200)) | ((abs(X + .5 - a) < 20) & (Y >= 200) & (Y < 259)) for a in (452, 497.5)] + [(X > 468) & (X < 482) & (Y > 198) & (Y < 206)]).astype(np.float32); keep = np.maximum(keep, belfry)
    zone = ((X >= 300) & (X < 400) & (Y >= 380) & (Y < 625)) | ((X >= 400) & (X < 552) & (Y >= 140) & (Y < 621)) | ((X >= 552) & (X < 1636) & (Y >= 370) & (Y < 625)) | ((X >= PAV) & (X < 1637) & (Y >= 330) & (Y < 625))
    al = np.where(zone, 1, al); al = np.where((X >= 1636.) & (Y > 330) & (Y < 623), 0, al); z = (X >= 1634) & (X < 1642) & (Y >= 637) & (Y < 777); c[z] = c[:, np.clip(2 * 1633 - np.arange(W), 0, W - 1)][z]; al = np.where(z, 1, al); al = np.where((X >= 1642) & (Y > 636) & (Y < 778), 0, al); zone = zone | ((X >= 296) & (X < 302) & (Y >= 452) & (Y < 500)); al = np.where((X >= 296) & (X < 302) & (Y >= 452) & (Y < 500), 1, al); al = np.where((X >= 552) & (X < PAV) & (Y < 370), 0, al); al = np.where((X > PAV) & (Y < 330), 0, al)
    soft = cv2.GaussianBlur(keep, (0, 0), .5); c = mix(c, wall, zone * (1 - soft)); t = window_mask(TOWER_AXIS, .74); c = mix(c, win, cv2.GaussianBlur(t, (0, 0), .4))
    side = (X >= 552) & (X < 567) & (Y >= 140) & (Y < 372); al = np.where(side, 1, al); al = np.where((X >= 567) & (X < 600) & (Y < 352), 0, al); al = np.where((X >= 380) & (X < 400) & (Y < 352), 0, al); c = mix(c, wall * np.array([.73, .74, .78]), side.astype(np.float32)); c = mix(c, np.array([44, 42, 42.]), poly([(557.5, 197), (560.5, 194), (561.5, 197), (561.5, 250), (557.5, 247)], .3)); c = mix(c, np.array([54, 50, 48.]), poly([(557.8, 300), (561, 301.5), (561, 330), (557.8, 328)], .3))
    c = c * (1 - .10 * np.clip(1 - abs(X - 551.5) / 1.3, 0, 1) * (Y > 150) * (Y < 352))[..., None]
    old = c0.copy(); c = mix(c, wall, poly([(437, 285), (509, 285), (509, 356), (437, 356)], .5)); fr = np.zeros((H, W), np.float32); fr[287:354, 440:507] = 1; v, a = warp(old, fr, TOWER_AXIS - .5, 304, 473.5, 320.5, .80, .80); c = c * (1 - .25 * np.clip(ndi.shift(a, (3, 3), order=1) - a, 0, 1))[..., None]; c = mix(c, v, a); c = relief(c, c0)
    for i, x in enumerate(SLITS): c, al = slit(c, al, x, 406, 436, 80 + i)
    c, al = eagle(c, al, 1060, 424)
    c = c * (1 - .16 * np.clip(1 - abs(X - PAV + 1) / 4.5, 0, 1) * (X < PAV) * (Y > 388) * (Y < 806) * (al > 0))[..., None]; c = c * (1 + .055 * np.clip(1 - abs(X - PAV - 1.2) / 1.2, 0, 1) * (Y > 350) * (Y < 806))[..., None]; c = c * (1 - .20 * np.clip(1 - (X - 1200) * 0 - np.minimum(abs(X - 399.5), abs(X - 549)) / 1.5, 0, 1) * (Y > 620) * (Y < 806))[..., None]
    for i, key in enumerate(('wing', 'bay', 'main', 'pavilion')):
        x0, x1, t, b, _ = PARAPETS[key]; al = np.where((X >= x0 - 2) & (X <= x1 + 2) & (Y < t - 1), np.where((X >= 380) & (X < 570) & (key != 'wing'), al, 0), al); c, al = parapet(c, al, key, 420 + 5 * i)
    z = (X >= 400) & (X < 552) & (Y > 340) & (Y < 402); c = np.where(z[..., None], np.where(((X < 454) | (X > 497))[..., None], wall, c), c); al = np.where((X < 400) & (X > 380) & (Y < 350), 0, al)
    for x0, x1 in ((380, 400), (552, 600)): al = np.where((X >= x0) & (X < x1) & (Y < 160) & ~((X >= 552) & (X < 567) & (Y >= 140)), 0, al)
    al = np.where((X >= 380) & (X < 600) & (Y < 140), 0, al); m = poly(SIDE, .2); c = mix(c, np.array([172, 156, 132.]) * (1 + .02 * noise(1, 440))[..., None], m); al = np.maximum(al, m); c, al = sticker(c, al, 552, 98, 580, 172, [('p', [(560.5, 113), (562, 114), (562, 150), (560.5, 149)], (112, 97, 78)), ('p', [(567, 118), (568.2, 119), (568.2, 154), (567, 153)], (112, 97, 78)), ('p', [(556, 151), (574, 160), (574, 163), (556, 154.6)], (92, 78, 62)), ('p', [(555, 102.4), (575.5, 116.4), (575.5, 119), (555, 105.2)], (84, 84, 83))], seed=442); sh = poly([(552, 154), (567, 161), (567, 178), (552, 166)], 1.5); c = c * (1 - .22 * sh)[..., None]
    z = (X >= 1508) & (X < 1514) & (Y >= 354) & (Y < 378) & (al < 1); c = np.where(z[..., None], wall * .9, c); al = np.where(z, 1, al); c, al = parapet(c, al, 'tower', 445); tip = np.clip((X - 1612) / 6, 0, 1) * (Y > 620) * (Y < 640); c = mix(c, lum(c) * np.array([1.06, .985, .86]), tip); return white_frames(c), al


def turf(seed):
    s = np.asarray(Image.open(TURF).convert('RGB')).astype(np.float32)[886:926, 1200:1420]; s = s / np.maximum(cv2.GaussianBlur(s, (0, 0), 9), 1) * s.reshape(-1, 3).mean(0); s = np.concatenate([s, s[:, ::-1]], 1); s = np.concatenate([s, s[::-1]], 0); h, w = s.shape[:2]; return np.dstack([ndi.map_coordinates(s[..., i], [(1.7 * Y + 5) % (h - 1), (1.35 * X + seed) % (w - 1)], order=1) for i in range(3)]) * (1 + .05 * noise(14, 450))[..., None] * np.array([1.0, .97, 1.05])


def ground(c0, c, al):
    s = c.copy(); z = (X >= 540) & (X < 856) & (Y >= 798) & (Y < 842)                           # the old left bed goes; setts and plinth continue
    src = np.where(((X - 540) // 165).astype(int) % 2 == 0, 212 + (X - 540) % 165, 212 + 164 - (X - 540) % 165).astype(int); yy = Y.astype(int); g = s[yy, src]; pl = s[np.clip(1593 - yy, 0, H - 1), X.astype(int)]; c = np.where(z[..., None], np.where((Y < 806.5)[..., None], pl, g), c); c = c * (1 - .28 * np.clip(1 - abs(Y - 807) / 2.2, 0, 1) * z)[..., None]
    t = turf(0); rag = 1.1 * noise(1.2, 451); stone = np.array([176, 170, 160.]) * (1 + .03 * noise(.9, 452) + .03 * noise(5, 453))[..., None]
    for (a, b, d, e), face in ((LAWN_L, 7.5), (LAWN_R, 0)):
        if face:
            it = poly([(a[0], a[1] - 1.6), (b[0] + 4, b[1] - 1.6), (d[0] + 7, d[1] + 2.4), (e[0], e[1] + 2.4)], .3); c = mix(c, stone * 1.10, it); fr = poly([(e[0], e[1] + 2), (d[0] + 7, d[1] + 2), (d[0] + 7, d[1] + face), (e[0], e[1] + face)], .3); jx = np.clip(1 - abs((X - 11) % 42 - 21) / .8, 0, 1); c = mix(c, stone * .80 * (1 - .32 * jx)[..., None], fr); sh = np.clip(1 - (Y - e[1] - face) / 4, 0, 1) * (Y >= e[1] + face) * (X < d[0] + 6); c = c * (1 - .32 * sh)[..., None]
        q = poly([a, b, d, e], 0); d0 = ndi.distance_transform_edt(q > .5) - ndi.distance_transform_edt(q <= .5); m = np.clip(d0 + .5 + .6 * rag, 0, 1); shade = np.clip(1 - (Y - a[1]) / 4, 0, 1); c = mix(c, t * (1 - .22 * shade)[..., None], m)
    return c, al


def build():
    c0 = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al = matte(c0); al = np.where(Y > 806, 1, al); al = np.where((X > 88) & (X < 398) & (Y < 452), 0, al)
    c, al = facade(c0, f, al); al = np.where((X > 88) & (X < 294) & (Y < 450), 0, al)
    foot = np.interp(X, *FOOT); own = np.where((Y >= foot) | (poly(BED, 0) > .5), 3, 2); c, al = ground(c0, c, al)
    far = (X >= 1636) & (Y >= 470) & (Y < 806) & (al < .98); nb = np.dstack([resample(f[..., i], 1690, 806, 0, 803, .84, .84) for i in range(3)]); q = np.clip((1690 - X) / .84, 0, 80).astype(int); nb = np.dstack([ndi.map_coordinates(f[..., i], [803 - (806 - Y) / .84, q], order=1) for i in range(3)]); na = (Y > 806 - (803 - 446) * .84) * 1.; l = lum(nb); nb = (l * .62 + nb * .38) * np.array([.88, .88, .92]) + 14; hedge = (X > 1642) & (Y >= 778) & (Y < 806)
    m = far & (na > 0) & ~hedge; c = np.where(m[..., None], nb * (al[..., None] < .5) + c * (al[..., None] >= .5), c); own = np.where((m & (al < .5)) | hedge, 1, own); al = np.where(m, 1, al)
    for i, (x, y) in enumerate(LAMPS):
        sh = np.clip(1 - ((X - x - 5) / 13) ** 2 - ((Y - y + .5) / 2.6) ** 2, 0, 1); c = c * (1 - .45 * sh)[..., None]; e = np.zeros((H, W, 3), np.float32); z = np.zeros((H, W), np.float32); e, z = lamp(e, z, x, y, 460 + i); c = mix(c, e, z); al = np.maximum(al, z); own = np.where(z > .4, 3, own)
    al = np.where(al < .06, 0, np.where(al > .97, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0); own = np.where(al > 0, own, 0); m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0; return m, own.astype(np.uint8), EXTRA


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, _ = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
