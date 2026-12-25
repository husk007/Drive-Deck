#!/usr/bin/env python3
"""Plock, Tumskie Hill BASE V2: our own master of 2026-12-06 turned round (river on the right, as seen from the escarpment west of the hill) with the real skyline from repair_plock_hill.py.

No generation and no photo pixels. Kept from the master: Vistula, far bank, pier, embankment, road, lower lawns. Changed: buildings; invented marina removed; bare trees taken out of BASE (they come
back as TRUNKS and seasons) and the slope behind them rebuilt from its own large light and dark areas and grass of our Olsztyn master; road, lawn and rubble carried on to the lower left;
steel lattice bridge over the Vistula, crisp street lamps, gravel path with steps. True alpha, neutral grey-blue water.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly
import repair_plock_hill as P

ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
CREST = [(-2, 500), (60, 506), (300, 512), (600, 512), (800, 514), (846, 519), (900, 530), (960, 545), (1010, 561), (1050, 578), (1082, 594), (1100, 603), (1108, 611)]
CURB = [(1108, 603), (1101, 606), (1096, 622), (1089, 640), (1078, 652), (1042, 670), (1000, 694), (984, 713), (977, 734), (962, 754), (932, 771), (883, 788), (842, 802), (690, 858), (520, 921), (460, 943)]      # upper kerb of the road
LAMPS = [(1079, 660, 40), (1040, 681, 47), (999, 716, 54), (966, 768, 62), (886, 806, 72), (742, 858, 84), (586, 916, 96)]                                                    # foot x, foot y, height
PATH = [(676, 536), (668, 552), (640, 572), (624, 594), (640, 620), (690, 650), (742, 684), (790, 722), (832, 764), (862, 794)]
BANK = [(0, 530), (828, 530), (830, 463), (940, 468), (1000, 473), (1060, 468), (1160, 463), (1226, 461), (1229, 474.5), (1280, 482), (1360, 489), (1400, 495), (1524, 508), (1600, 517), (1672, 523)]      # water line of the far side
bank = np.interp(np.arange(W), *zip(*BANK))[None].astype(np.float32)
crest = np.interp(np.arange(W), *zip(*CREST))


def river(c):
    """Water and far bank behind the hill, basin with the moorings turned back into open water."""
    sx = np.where(X < 1000, 2000 - X, X); far = np.dstack([ndi.map_coordinates(c[..., i], [Y, sx], order=1) for i in range(3)]); c = np.where(((X < 1000) & (Y < 480))[..., None], far, c)
    sx = np.where(X < 1118, 1118 + 104 - np.abs((1118 - X) % 208 - 104), X); w = np.dstack([ndi.map_coordinates(c[..., i], [Y, sx], order=1) for i in range(3)]); m = ss(1118, 1112, X) * ss(474, 478, Y); c = mix(c, w, m)
    basin = poly([(700, 552), (1338, 552), (1342, 634), (1180, 641), (1163, 634), (1145, 606), (1132, 594), (1090, 604), (700, 604)], 1.5)
    src = np.dstack([ndi.map_coordinates(c[..., i], [np.where(Y > 604, 1208 - Y, Y), np.where(X < 1338, 2676 - X, X).clip(0, W - 1)], order=1) for i in range(3)]); return mix(c, src, basin)


def neutral(c, w):
    l = lum(c); g = cv2.GaussianBlur(l[..., 0], (0, 0), 24)[..., None]; v = l + (l - cv2.GaussianBlur(l[..., 0], (0, 0), 1.2)[..., None]) * .35; v = v * .82 + g * .18; return mix(c, v * np.float32([.93, 1.0, 1.07]), w)


def erase_poles(c):
    """Thin lamp posts, one bare tree and its twigs out of road, lawns and sea wall."""
    m = np.zeros((H, W), np.uint8)
    for x, y0, y1 in ((886, 736, 808), (944, 722, 787), (969, 690, 730), (1023, 664, 722), (1042, 644, 700), (1060, 636, 686), (1074, 630, 676), (1089, 610, 668), (1104, 612, 660), (1082, 692, 712), (1147, 640, 662)): m[y0:y1, x - 2:x + 3] = 255
    g = lum(c)[..., 0]; t = poly([(1098, 556), (1142, 556), (1142, 612), (1126, 626), (1114, 626), (1108, 612), (1098, 606)], 0) > .5; m[t & (g < cv2.GaussianBlur(cv2.dilate(g, np.ones((7, 7))), (0, 0), 3) - 26)] = 255; m = cv2.dilate(m, np.ones((3, 1), np.uint8)); return cv2.inpaint(c.clip(0, 255).astype(np.uint8), m, 3, cv2.INPAINT_TELEA).astype(np.float32)


KERB = lambda x: np.interp(x, *zip(*CURB[::-1]))
LOWER = lambda x: np.interp(x, [440, 520, 690, 848, 888, 946, 1004, 1020], [975, 944, 881, 823, 808, 786, 766, 761])          # lower edge of the road
WATER = lambda x: np.interp(x, [440, 722, 800, 878, 924, 980, 1060], [1070, 942, 908, 872, 850, 828, 793])                     # foot of the rubble


def lower_left(c):
    """Road, verge and rubble run on to the lower left of the frame, where two big trees stood: own strips, laid along their own edges."""
    pp = lambda a, b: b - 1 - np.abs((X - a) % (2 * (b - a)) - (b - a))
    s = pp(915, 1012); t = ((Y - LOWER(X)) / np.maximum(WATER(X) - LOWER(X), 1)); sy = LOWER(s) + t * (WATER(s) - LOWER(s)); v = np.dstack([ndi.map_coordinates(c[..., i], [sy, s], order=1, mode='nearest') for i in range(3)]) * (1 + .04 * noise(14, 73))[..., None]; m = ss(918, 908, X) * (t > -.02) * (t < 1.06); c = mix(c, v, m.astype(np.float32))
    s = pp(850, 938); t = (Y - KERB(X) + 4) / (LOWER(X) - KERB(X) + 4); sy = KERB(s) - 4 + t * (LOWER(s) - KERB(s) + 4); v = np.dstack([ndi.map_coordinates(c[..., i], [sy, s], order=1, mode='nearest') for i in range(3)]); m = ss(856, 846, X) * (t > 0) * (t < 1.03); return mix(c, v, m.astype(np.float32))


def turf_detail(g, k, seed):
    """Light and dark of real grass, laid in soft random patches."""
    g = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); rng = np.random.default_rng(seed); acc, wt = np.zeros((H, W), np.float32), np.full((H, W), 1e-3, np.float32); ph, pw = min(30, g.shape[0] - 2), 44; win = np.outer(np.hanning(ph + 2)[1:-1], np.hanning(pw + 2)[1:-1]).astype(np.float32) ** .6
    for y in range(480, H, 12):
        for x in range(0, 1130, 18): i, j = rng.integers(0, g.shape[0] - ph + 1), rng.integers(0, g.shape[1] - pw + 1); q = g[i:i + ph, j:j + pw]; q = q[:, ::-1] if rng.random() < .5 else q; z = min(ph, H - y); acc[y:y + ph, x:x + pw] += (q * win)[:z]; wt[y:y + ph, x:x + pw] += win[:z]
    v = acc / wt; v = np.where(wt > .01, v, 1.); return 1 + (v - cv2.GaussianBlur(v, (0, 0), 9))


def slope(c):
    """Grass and low scrub over the whole hillside; relief from the large light and dark areas of the master."""
    ol = np.asarray(Image.open(P.OLSZTYN).convert('RGB')).astype(np.float32); g = ol[690:752, 20:150]; g = np.concatenate([g, g[:, ::-1]], 1); g = lum(g)[..., 0]; g = g / cv2.GaussianBlur(g, (0, 0), 9); d = Y - crest[None]; k = ss(40, 330, d); hi = turf_detail(g, .55, 31) * (1 - k) + turf_detail(g, .95, 32) * k; hi = 1 + (hi - 1) * 1.7
    l = cv2.GaussianBlur(cv2.medianBlur(c.clip(0, 255).astype(np.uint8), 5).astype(np.float32), (0, 0), 15); rel = lum(l)[..., 0] / lum(cv2.GaussianBlur(l, (0, 0), 80))[..., 0]; sl = (X * .55 + Y) ; gul = cv2.GaussianBlur(np.random.default_rng(49).normal(0, 1, (H, W + 500)).astype(np.float32), (0, 0), sigmaX=16, sigmaY=70); gul = ndi.map_coordinates(gul / gul.std(), [Y, X - .75 * d + 420], order=1); rel = (1 + .55 * (rel - 1) + .085 * gul).clip(.68, 1.28)
    green, straw, scrub = np.float32([106, 113, 62]), np.float32([132, 122, 80]), np.float32([98, 86, 60]); a = ss(-.4, 1.9, noise(20, 41) + .45 * noise(4, 42) + .5 * gul); b = ss(.4, 2.3, noise(22, 43) + .5 * noise(5, 44) + .35 * noise(1.8, 45) - .5 * gul) * ss(6, 50, d)
    col = green * (1 - a[..., None] * .6) + straw * a[..., None] * .6; col = col * (1 - b[..., None] * .75) + scrub * b[..., None] * .75; t = 1 + .045 * noise(1.0, 46) + .09 * b * noise(1.3, 47); return col * (hi * rel * t * (1.04 - .12 * ss(0, 420, d)))[..., None]


def path(c):
    p = np.float32(PATH); q = np.linspace(0, len(p) - 1, 200); x, y = (ndi.gaussian_filter1d(np.interp(q, np.arange(len(p)), p[:, i]), 7) for i in (0, 1)); m = np.zeros((H * 4, W * 4), np.uint8)
    for i in range(199): w = 4.2 + 6.4 * (y[i] - 536) / 258; cv2.line(m, (int(x[i] * 4), int(y[i] * 4)), (int(x[i + 1] * 4), int(y[i + 1] * 4)), 255, max(1, int(w * 4)), cv2.LINE_AA)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; m = np.clip(cv2.GaussianBlur(m, (0, 0), .7) + .10 * noise(1.2, 51) * (m > .05) * (m < .95), 0, 1); e = cv2.GaussianBlur(m, (0, 0), 1.6) * (1 - m); c = c * (1 - .35 * e[..., None]); g = np.float32([164, 150, 128]) * (1 + .05 * noise(.8, 52) + .05 * noise(4, 53))[..., None]; return mix(c, g, m), m


def lines(items, k=4):
    a = np.zeros((H, W), np.float32); c = np.zeros((H, W, 3), np.float32)
    for p, w, col in items:
        m = np.zeros((H * k, W * k), np.uint8); q = (np.float32(p) * k * 16).astype(np.int32); cv2.polylines(m, [q], False, 255, max(1, round(w * k)), cv2.LINE_AA, 4); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; c = mix(c, col, m); a = a + m * (1 - a)
    return c / np.maximum(a, 1e-3)[..., None], a


def bridge(c):
    """Steel lattice bridge on stone piers, level, beyond the hill (a stretch of it is visible beside the hill on the reference photo)."""
    y0, y1, n = 466., 495., 26.; dk, md, lt = (62, 66, 68), (84, 88, 90), (112, 116, 116); piers = [1012 + 214 * i for i in range(4)]; al = np.zeros((H, W), np.float32)
    for x in piers:
        p = [(x - 7, 499), (x + 7, 499), (x + 9.5, 531), (x - 9.5, 531)]; m = poly(p, .3); st = np.float32([148, 142, 132]) * (1 + .05 * noise(1, 61) - .16 * ((X - x) < -2) - .22 * ((Y % 5) < 1))[..., None]; w = poly([(x - 9, 530), (x + 9, 530), (x + 7, 546), (x - 7, 546)], 1.) * (.42 + .1 * noise(.9, 62)); c = mix(c, c * .62, np.clip(w, 0, 1)); c = mix(c, st, m); al = np.maximum(al, m)
    c = mix(c, c * .86, poly([(840, 540), (W, 540), (W, 551), (840, 551)], 2.) * (Y > 480) * .8); xs = np.arange(826., W + 2 * n, n); it = []
    for i, x in enumerate(xs): it.append(([(x + 3, y0 + 1.5), (x + 3, y1)], .9, dk))
    for i, x in enumerate(xs): a, b = (y0, y1) if i % 2 else (y1, y0); it += [([(x, a), (x + n, b)], 1.5, md), ([(x, y0), (x, y1)], 1.2, md)]
    it += [([(820, y0), (W + 4, y0)], 2.6, md), ([(820, y0 - .9), (W + 4, y0 - .9)], .9, lt), ([(820, y1 + 1.2), (W + 4, y1 + 1.2)], 4., dk), ([(820, y1 - .8), (W + 4, y1 - .8)], 1., lt), ([(820, y0 - 5), (W + 4, y0 - 5)], .7, dk)] + [([(x, y0 - 5), (x, y0)], .6, dk) for x in np.arange(826, W, n / 2)]
    f, a = lines(it); return mix(c, f, a), np.maximum(al, a)


def lamps(c, al):
    it, heads = [], {}
    for i, (x, y, h) in enumerate(LAMPS):
        w = h / 46.; it += [([(x, y), (x, y - h)], 1.0 * w + .5, (70, 74, 74)), ([(x, y), (x, y - .16 * h)], 1.5 * w + .6, (62, 66, 66)), ([(x, y - h), (x + 3 * w, y - h - 2.4 * w), (x + 9 * w, y - h - 2.8 * w)], .9 * w + .3, (74, 78, 78)), ([(x + 8 * w, y - h - 2.6 * w), (x + 14 * w, y - h - 2.4 * w)], 2.2 * w + .4, (96, 100, 100))]
        heads[f'road_{i + 1}'] = [(x + 8.6 * w, y - h - 1.9 * w), (x + 13.6 * w, y - h - 1.7 * w), (x + 13.2 * w, y - h - .3 * w), (x + 9. * w, y - h - .5 * w)]
    f, a = lines(it); g = np.zeros((H, W), np.float32)
    for p in heads.values(): g = np.maximum(g, poly(p, .2))
    return mix(mix(c, f, a), (206, 204, 192), g), np.maximum(al, np.maximum(a, g)), np.maximum(a, g), heads


def build():
    raw = np.asarray(Image.open(P.PLOCK).convert('RGB')).astype(np.float32)[:, ::-1].copy(); c, al = matte(raw); al = np.where(Y > 442, 1, al); hor = np.dstack([ndi.map_coordinates(np.dstack([c, al * 255])[..., i], [Y, np.where(X < 1000, 2000 - X, X)], order=1) for i in range(4)]); al = np.where(Y < 470, hor[..., 3] / 255, 1); land = erase_poles(c); c = river(np.where((Y < 445)[..., None], hor[..., :3], c)); c[436:524, :100], al[436:524, :100] = c[436:524, 1566:1666], al[436:524, 1566:1666]; al = np.where((X < 830) & (X >= 100) & (Y < 700), 0, al)
    # ownership of the ground
    curb = np.interp(Y, [p[1] for p in CURB], [p[0] for p in CURB]); edge = np.where(Y < 603, 1108, curb) + 1.1 * noise(1.4, 71); hillm = np.clip(Y - crest[None] + .6 * noise(1.3, 72) + .5, 0, 1) * np.clip(edge - X + .5, 0, 1); hillm[:, 1112:] = 0
    base = lower_left(mix(land, ndi.shift(land, (-31, 6, 0), order=1, mode='nearest'), poly([(1110, 599), (1138, 597), (1146, 612), (1138, 622), (1118, 626), (1113, 616)], 1.))); shore = poly([(1096, 600), (1112, 599), (1138, 597), (1148, 603), (1168, 634), (1166, 640), (1184, 655), (1191, 664), (1186, 680), (1176, 692), (1150, 702), (1129, 742), (1100, 768), (1050, 798), (983, 832), (880, 872), (800, 906), (716, 942), (-2, 942), (-2, 700), (900, 600)], .5)
    # pier with its rail, piles and foot
    pr = land; twig = poly([(716, 945), (790, 900), (884, 855), (912, 855), (912, 945)], 5.); q = ndi.shift(land, (0, -200, 0), order=0, mode='nearest'); far = land[:, np.where(X[0] < 918, 1836 - X[0], X[0]).clip(0, W - 1).astype(int)]; land = mix(land, q - cv2.GaussianBlur(q, (0, 0), 26) + cv2.GaussianBlur(far, (0, 0), 26), twig); c = np.where(((Y > 640) | (X > 1345))[..., None], land, c); l = lum(pr)[..., 0]; pz = poly([(1093, 722), (1110, 716), (1300, 680), (1500, 640), (1570, 632), (1570, 636), (1568, 664), (1540, 664), (1400, 690), (1300, 706), (1165, 746), (1093, 742)], 0) > .5; loc = cv2.medianBlur(l.clip(0, 255).astype(np.uint8), 31).astype(np.float32); warm = pr[..., 0] - pr[..., 2] > -4
    deckline = np.interp(X, [1092, 1170, 1254, 1360, 1454, 1550, 1567], [728, 717, 698.5, 681, 663, 648, 646]); pier = pz & (warm | (np.abs(l - loc) > 20) | (np.abs(Y - deckline) < 6)); lab, _ = ndi.label(pier, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; pier = np.isin(lab, np.flatnonzero(sz > 40)) & ~((Y > 741) & (X < 1200)); cold = pier * ss(0, 10, land[..., 2] - land[..., 0]); c = mix(c, lum(c) * np.float32([.97, 1., 1.02]), cold); water = np.clip(Y - bank + .5, 0, 1) * (1 - shore) * (1 - pier); c = neutral(c, cv2.GaussianBlur(water.astype(np.float32), (0, 0), .5) * water); wm = (water > .5) & ((X > 830) | (Y > 700))
    ex = np.clip(np.minimum(c[..., 0], c[..., 2]) - c[..., 1] + 1, 0, None) * (Y < 530) * (1 - water); c[..., 0] -= ex; c[..., 2] -= 1.5 * ex; c = c.clip(0, 255)          # violet haze of the master out of the far bank
    c, br = bridge(c); near = shore > .5; c = mix(c, base, shore * (Y > 594)); g = slope(raw); g, pm = path(g); c = mix(c, g, hillm); own = np.where((hillm > .5) | near | pier, 3, 1)
    # architecture, its foot hidden by the grass
    hc, ha, wins = P.hill(); vis = ha * (1 - np.clip(hillm, 0, 1)); base_a = np.maximum(al, hillm); o = vis + base_a * (1 - vis); c = (hc * vis[..., None] + c * (base_a * (1 - vis))[..., None]) / np.maximum(o, 1e-3)[..., None]; al = np.where(hillm > 0, np.maximum(o, hillm), o); own = np.where(vis > .5, 2, own); own = np.where((vis > 0) & (own == 1) & (base_a <= vis), 2, own)
    sh = np.exp(-np.clip(Y - crest[None], 0, None) / 5.) * (X < 836) * (X > 84) * (own == 3); c = c * (1 - .30 * sh[..., None]); c, al, iron, heads = lamps(c, al); own = np.where(iron > .4, 3, own); wm = wm & (br < .4) & (own == 1)
    al = np.where(al < .05, 0, np.where(al > .97, 1, al)); own = np.where(al > 0, own, 0); m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0
    return m, own.astype(np.uint8), dict(water=wm, hill=hillm * (own == 3), path=pm * hillm, pier=pier, shore=near, bridge=br * (own == 1), iron=iron, wins=wins, heads=heads)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    v = np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]; v[ex['water']] = [20, 60, 200]; v[ex['pier']] = [250, 230, 60]; Image.fromarray(v).save(q.out / 'own.png'); b = Image.new('RGBA', (W, H), (110, 160, 215, 255)); b.alpha_composite(Image.fromarray(m)); b.convert('RGB').save(q.out / 'day.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum()), 'water': int(ex['water'].sum())}))
