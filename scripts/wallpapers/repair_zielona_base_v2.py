#!/usr/bin/env python3
"""Zielona Gora, Town Hall BASE V2. The generated master of 2026-12-06 had a wrong building (two storeys, wrong tower and corner), so the town hall comes from an openly licensed photograph (repair_zielona_hall.py).

Town hall: SuperGlob, "Zielona Gora 0002 - ratusz", CC BY 4.0, changed as described there, scaled to 56 %. Weather vane drawn: the photo cuts it off.
Square: paving, kerbs, yellow, pink and white houses on the right from our own master of 2026-12-06, bare trees and the old building taken out, hidden house fronts rebuilt in their own plane.
Houses on the left: our own masters of Kalisz (pink and green house, street lamp) and Gorzow (three-storey house). Planters, tree pits and two lamps after photos of the square; no Kalisz photograph is used.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_zielona_hall as Z
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly
from repair_gorzow_base_v2 import SRC as GORZOW, facade, lines, over
from repair_kalisz_base_v2 import GLASS as KGLASS, LAMPS as KLAMPS, SRC as KALISZ

C = Z.C
SRC = C / 'zielona-gora-ratusz-local-intake-0e7285ccaaf4c6b6/master.png'
S, OX, OY = .5586, 150., 60.
F = lambda x, y: (x * S + OX, y * S + OY)
on = lambda P, *p: [F(*q) for q in P.pts(*p)]                              # flat wall coordinates -> frame
ROW = Z.Plane(1281, 2224, 797.6, 0, 700, 500, 860)                        # houses on the right, in frame pixels
REND = 1274.
rowfoot = lambda x: 797.6 + 42.4 * (2224 - x) / 943
SA, SB, FA = *on(Z.SIDE, (Z.SEND, Z.FOOT)), *on(Z.FRONT, (0, Z.FOOT), (624, Z.FOOT))
WA, WB = on(Z.WING, (640, Z.WFOOT), (Z.WEND, Z.WFOOT))
FOOTL = 838.
FOOT = [(0, FOOTL), (SA[0], FOOTL), (SA[0] + .1, SA[1]), SB, FA, (FA[0] + .1, WA[1]), (REND, WA[1] + (WB[1] - WA[1]) * (REND - WA[0]) / (WB[0] - WA[0])), (REND + .1, rowfoot(REND)), (W, rowfoot(W))]
foot = np.interp(np.arange(W), *zip(*FOOT))[None] * np.ones((H, 1))
OLD = [(0, 847), (222, 847), (604, 868), (930, 855.5), (935, 859), (985, 860), (1090, 854), (1280, 843.5), (1450, 834.5), (1672, 824)]
LAMPS = {'left': (478, 886, .80), 'wing': (1034, 881, .76), 'right': (1392, 872, .66)}          # foot x, foot y, scale of the Kalisz lamp
LB = (1430, 590, 1524, 896); LF = (1480.5, 894.)
HEADS, GLASS = {}, {}
for _n, (_x, _y, _k) in LAMPS.items():
    for _i in (1, 2): _q = [((a - LF[0]) * _k + _x, (b - LF[1]) * _k + _y) for a, b in KGLASS[f'right_{_i}']]; GLASS[f'{_n}_{_i}'] = _q; HEADS[f'{_n}_{_i}'] = tuple(np.mean(_q, 0))
CRATES = [(690, 851, 733, 884), (886, 845, 925, 874)]                       # planters of dark green boards: x0, top, x1, foot
PITS = [(336, 869, 30), (1168, 859, 24)]                                     # tree pits: centre, half width
HOUSES_L = [('gorzow', -14, 142, FOOTL), ('green', 142, 300, FOOTL), ('pink', 300, 452, FOOTL)]
YELLOW = [(x / 4 + 1200, y / 4 + 500) for x, y in ((208, 165), (208, 88), (283, 88), (285, 138), (520, 77), (606, 160), (655, 142), (657, 100), (668, 80), (684, 100), (686, 138), (735, 185), (800, 224), (905, 266), (1110, 382), (1344, 575), (1344, 1322), (1005, 1335), (335, 1365), (335, 372), (208, 245))]


def quad(v, a, q, k=4):
    h, w = a.shape; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(q) * k); o = cv2.warpPerspective(np.dstack([v * a[..., None], a]).astype(np.float32), M, (W * k, H * k), flags=cv2.INTER_LINEAR).reshape(H, k, W, k, 4).mean((1, 3)); return o[..., :3] / np.maximum(o[..., 3:], 1e-3), o[..., 3]


def left_houses(k0):
    """Three fronts that face the square: outline of ridge and chimneys, foot on one line."""
    g0 = np.asarray(Image.open(GORZOW).convert('RGB')).astype(np.float32); out = []
    v, a = facade(g0, 4, 2, (1.06, .99, .80), 23); out.append((v, a, 14))
    f, al = matte(k0); yy, xx = np.mgrid[699:848, 299:328].astype(np.float32); bay = cv2.remap(k0, xx, yy + (xx - 313) * .075 + (yy > 800) * (xx - 313) * .02, cv2.INTER_CUBIC); win = bay.copy(); win[79:149] = bay[79:80]; win[80:92] = bay[80:92]; win[92:142] = bay[18:68]; win[137:149] = bay[137:149, 24:29].mean(1, keepdims=True); b = [win, bay, win, win, bay]
    v = np.concatenate([tiles(g0, 145, 44), np.concatenate(b, 1)], 0); v[44:47] = 74; v[:, :1] *= .7; v[:, -1:] *= .7; out.append((v, np.ones(v.shape[:2], np.float32), 0))
    q = np.float32([(1347.5, 683), (1452.5, 671), (1452.5, 853), (1347.5, 853)]); M = cv2.getPerspectiveTransform(q, np.float32([(0, 0), (224, 0), (224, 350), (0, 350)])); al = al * (1 - poly([(1395, 670), (1416, 670), (1416, 689), (1395, 691.5)], 0)) * (1 - poly([(1335, 680), (1355, 680), (1355, 697), (1335, 699)], 0)); inn = ndi.binary_erosion(al > .9, iterations=2); i = ndi.distance_transform_edt(~inn, return_distances=False, return_indices=True); f = np.where((Y < 745)[..., None], f[i[0], i[1]], f); v = cv2.warpPerspective(f.astype(np.float32), M, (224, 350), flags=cv2.INTER_CUBIC); a = cv2.warpPerspective(al.astype(np.float32), M, (224, 350)); out.append((v, a, 0)); return out


def tiles(g0, w, h):
    """Plain red tiles from the roof of our Gorzow master."""
    t = np.concatenate([g0[661:699, 1643:1668]] * 40, 1); t = cv2.resize(t, (t.shape[1], h), interpolation=cv2.INTER_LINEAR)[:, :w]; return (lum(t) * np.float32([1.42, .86, .66]) * .8 + t * .3).clip(0, 235)


def lamp_sprite(k0):
    f, a0 = matte(k0); m = poly(KLAMPS['right'], 0) > .5; gl = np.maximum(poly(KGLASS['right_1'], .3), poly(KGLASS['right_2'], .3)); iron = m & (lum(f)[..., 0] < 92) & (f.max(2) - f.min(2) < 34) & (a0 > .05); iron = ndi.binary_closing(iron, np.ones((3, 3))) & m; lab, _ = ndi.label(iron | (gl > .5) & m, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; keep = np.isin(lab, np.flatnonzero(sz > 60))
    keep |= m & (Y > 660) & (np.abs(X - 1480.5) < np.interp(Y, [660, 800, 842, 850, 894], [3.2, 4., 5.5, 8., 10.5])); la = np.where(keep, np.where(gl > .5, 1, np.where(Y < 690, a0, 1)), 0); v = np.where((((np.minimum(f[..., 0], f[..., 2]) - f[..., 1]) > 5) & (gl > .3))[..., None], np.array([188, 190, 182.]), np.where((gl > .3)[..., None], lum(f) * np.array([1.0, 1.0, .94]), lum(f).clip(0, 95) * np.array([.96, 1., 1.])))
    x0, y0, x1, y1 = LB; return v[y0:y1, x0:x1].astype(np.float32), la[y0:y1, x0:x1].astype(np.float32)


def sprite(v, a, x, y, k, s=4):
    """Sprite scaled by k with its corner at x, y (parts of pixels kept)."""
    M = np.float32([[k * s, 0, x * s], [0, k * s, y * s]]); o = cv2.warpAffine(np.dstack([v * a[..., None], a]).astype(np.float32), M, (W * s, H * s), flags=cv2.INTER_LINEAR).reshape(H, s, W, s, 4).mean((1, 3)); return o[..., :3] / np.maximum(o[..., 3:], 1e-3), o[..., 3]


def paving(c0):
    g = c0.copy(); of = np.interp(np.arange(W), *zip(*OLD))[None] * np.ones((H, 1)) + 1.5
    def cl(x0, x1, y0, y1, s0, s1): nonlocal g; t = np.arange(x0, x1) - x0; w = s1 - s0; sx = s0 + w - 1 - np.abs(t % (2 * w) - w + .5).astype(int); v = g[y0:y1][:, sx]; e = np.clip((x1 - x0 - t) / 14, 0, 1)[None, :, None] * (np.clip((t + 1) / 14, 0, 1)[None, :, None] if x0 else 1); g[y0:y1, x0:x1] = g[y0:y1, x0:x1] * (1 - e) + v * e
    cl(0, 150, 836, 893, 150, 290); cl(1552, 1640, 822, 880, 1462, 1545)
    d = of - Y; sy = np.where(d > 0, of + np.abs(d % 14 - 7) * .9 + .5, Y); v = np.dstack([ndi.map_coordinates(g[..., i], [sy, X], order=1) for i in range(3)]); return np.where((d > 0)[..., None], v, g)


SOIL = [[(0, 892), (118, 892), (184, 906), (150, 908.5), (60, 914), (0, 916.5)], [(1500, 881), (1552, 874.5), (1626, 875), (1672, 878), (1672, 880), (1624, 887), (1560, 885.5)]]


def build():
    c0 = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32); k0 = np.asarray(Image.open(KALISZ).convert('RGB')).astype(np.float32); f0, a0 = matte(c0); c, al, own = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), np.zeros((H, W), int)
    def put(t, a, o): nonlocal c, al, own; c, al = over(c, al, t, a); own = np.where((a > .5) | ((a > 0) & (own == 0)), o, own)
    g = paving(c0); put(g, np.clip(Y + 5 - foot, 0, 1), 3)
    for (name, x0, x1, fy), (v, a, extra) in zip(HOUSES_L, left_houses(k0)): h = v.shape[0] * (x1 - x0) / v.shape[1]; v = v * .97; put(*quad(v, a, [(x0, fy - h + .5), (x1, fy - h + .5), (x1, fy + .5), (x0, fy + .5)]), 1)
    # right: white, cream and grey-green house after the pink one, in the plane of the row
    fl = ROW.flat(c0); B = ROW.box; us = ROW.U[0]; iu = lambda u: np.clip(((u - ROW.u0) * Z.K).round().astype(int), 0, fl.shape[1] - 1); t = fl.copy(); z = lambda a, b: (us >= a) & (us < b)
    for a, b, s0, w, tint in ((342, 471, 343.5, 63.5, None), (471, 604, 209, 133, (1.04, 1.0, .82)), (604, 700, 343.5, 63.5, (.92, 1.0, .86))):
        m = z(a, b); q = fl[:, iu(s0 + (us[m] - a) % w)]; q = q if tint is None else lum(q) * np.float32(tint) * .96 * .85 + q * .15; t[:, m] = np.where((ROW.V[:, m] > 586)[..., None], q, t[:, m])
    r = np.s_[round((536 - ROW.v0) * Z.K):round((591 - ROW.v0) * Z.K)]; tx = tiles(np.asarray(Image.open(GORZOW).convert('RGB')).astype(np.float32), 700, 56); tx = cv2.resize(tx, (1400, r.stop - r.start), interpolation=cv2.INTER_LINEAR)[:, :len(us)]; t[r] = np.where((us > 200)[None, :, None], tx, t[r]); e = np.s_[round((588.5 - ROW.v0) * Z.K):round((592 - ROW.v0) * Z.K)]; t[e] = np.where((us > 342)[None, :, None], np.float32([72, 74, 76]), t[e])
    v = ROW.back(t, X + .5, Y + .5); q = lambda *p: [tuple(float(i) for i in ROW.at(*j)) for j in p]; put(v, poly(q((262, 540), (680, 540), (680, 840.5), (262, 840.5)), .3), 1)
    for u in (380, 446, 545, 640): put(np.broadcast_to(np.float32([150, 104, 84]), c.shape) * (.9 + .1 * (X % 7 > 3))[..., None], poly(q((u, 526), (u + 9, 526), (u + 9, 545), (u, 545)), .3), 1)
    put(np.broadcast_to(np.float32([186, 176, 150]), c.shape) + 2.5 * noise(2., 61)[..., None], poly([(1252, 561), (1284, 593), (1284, 841), (1252, 841)], .3), 1); put(f0, a0 * poly(YELLOW, .3), 1)
    # town hall
    hc, ha, part = Z.hall(); k = 4; M = np.float32([[S * k, 0, OX * k], [0, S * k, (OY - Z.TOP * S) * k]]); w = lambda im, f=cv2.INTER_AREA: im
    pre = cv2.GaussianBlur(np.dstack([hc * ha[..., None], ha]).astype(np.float32), (0, 0), .35); o = cv2.warpAffine(pre, M, (W * k, H * k), flags=cv2.INTER_LINEAR).reshape(H, k, W, k, 4).mean((1, 3)); pm = cv2.warpAffine(part, np.float32([[S, 0, OX], [0, S, OY - Z.TOP * S]]), (W, H), flags=cv2.INTER_NEAREST); hf, ha = o[..., :3] / np.maximum(o[..., 3:], 1e-3), o[..., 3]
    ha = ha * ((X < REND) | (pm != 1)); gr = lum(hf); hf = np.where(gr > 170, hf * (170 + (gr - 170) * .8) / np.maximum(gr, 1), hf); hf[..., 2] = np.where((hf[..., 2] > hf[..., 1] * 1.03) & (Y < 420), hf[..., 1] * 1.03, hf[..., 2]); put(hf, ha, 2)
    vx, vy = F(1096.8, 60); dk = (58, 54, 48); gd = (150, 118, 62); lf, la = lines([([(vx, vy), (vx + .6, vy - 38)], 1.5, dk), ([(vx - 6, vy - 23), (vx + 7, vy - 24.5)], 1.1, dk), ([(vx + .5, vy - 33), (vx + 9, vy - 35.5), (vx + 11, vy - 31.5), (vx + .5, vy - 28.5)], 1.6, gd), ([(vx + .5, vy - 31), (vx + 9.5, vy - 33)], 3., gd)]); put(lf, la, 2)
    st = np.clip(Y + .5 - foot, 0, 1); con = np.exp(-np.clip(Y - foot, 0, None) / 3.) * np.where((X > SA[0]) & (X < REND), .36, .16); put(g * (1 - con)[..., None], st, 3); street = st > .5; soil = np.zeros((H, W), np.float32); earth = np.float32([96, 80, 60]) + (7 * noise(1.1, 62) + 6 * noise(3.5, 63))[..., None] * np.float32([1, .9, .75])
    for p in SOIL: m = poly(p, .4); put(earth, m, 3); soil = np.maximum(soil, m)
    for x, y, r in PITS:
        rim = [(x - r, y + r * .13), (x - r * .62, y - r * .17), (x + r * .9, y - r * .19), (x + r, y + r * .1)]; inn = [(x + (a - x) * .88, y + (b - y) * .72) for a, b in rim]; m = poly(rim, .3); put(np.broadcast_to(np.float32([126, 122, 116]), c.shape) + 4 * noise(1., 64)[..., None], m, 3); m = poly(inn, .3); put(earth * .92, m, 3); soil = np.maximum(soil, m)
    crate = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in CRATES:
        sh = poly([(x0 - 2, y1 - 3), (x1 + 9, y1 - 3), (x1 + 7, y1 + 1.5), (x0, y1 + 1.5)], 1.1) * street; c = c * (1 - .38 * sh[..., None]); m = poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .2); board = np.float32([48, 62, 54]) * (1 + .10 * (np.abs((Y - y0) % 6.2 - 3.1) < 2.3) + .03 * noise(1., 65))[..., None]; put(board, m, 3)
        w, d = x1 - x0, y1 - y0; lt, dk2 = (74, 92, 80), (32, 42, 38); lf, la = lines([([(x0 + 2, y0 + 3), (x1 - 2, y1 - 2)], 1.7, lt), ([(x1 - 2, y0 + 3), (x0 + 2, y1 - 2)], 1.7, lt), ([(x0 + 1.4, y0 - 3), (x0 + 1.4, y1)], 3., dk2), ([(x1 - 1.4, y0 - 3), (x1 - 1.4, y1)], 3., dk2), ([(x0, y0 + 1.2), (x1, y0 + 1.2)], 2.4, lt), ([(x0, y1 - 1.4), (x1, y1 - 1.4)], 2.2, dk2)]); put(lf, la, 3); crate = np.maximum(crate, np.maximum(m, la))
    sv, sa = lamp_sprite(k0); iron = np.zeros((H, W), np.float32)
    for x, y, k in LAMPS.values(): sh = poly([(x - 10 * k, y - 2), (x + 26 * k, y - 3), (x + 24 * k, y + 1), (x - 6 * k, y + 1.5)], 1.) * street; c = c * (1 - .3 * sh[..., None]); v, a = sprite(sv, sa, x - (LF[0] - LB[0]) * k, y - (LF[1] - LB[1]) * k, k); put(v, a, 3); iron = np.maximum(iron, a)
    al = np.where(al < .05, 0, np.where(al > .97, 1, al)); own = np.where(al > 0, own, 0); m = np.dstack([c, al * 255]).round().clip(0, 255).astype(np.uint8); m[al == 0] = 0; lamp = iron > .3; street = (own == 3) & (Y > foot - 1.5) & ~lamp & (soil < .5) & (crate < .5)
    return m, own.astype(np.uint8), dict(street=street, lamp=lamp, iron=iron, soil=soil * (own == 3) * ~lamp, crate=crate, hall=ha * (own == 2), part=pm * (own == 2))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, ex = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    v = np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]; v[ex['street']] = [150, 150, 150]; v[ex['lamp']] = [250, 230, 60]; Image.fromarray(v).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
