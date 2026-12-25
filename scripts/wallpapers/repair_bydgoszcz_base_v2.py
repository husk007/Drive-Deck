#!/usr/bin/env python3
"""Bydgoszcz granaries BASE V2: bounded repair of the alpha-repaired master. No generation, no photo pixels.

1. Right granary: the straight gable becomes the real pointed, curved one; its roof is a swept curved surface with
   tiles resampled from the middle roof; hidden side wall rebuilt with the same framing.
2. Invented chimneys and skylights replaced by shed dormers, as on the reference photograph.
3. All seasonal vegetation removed; town facades, promenade and railing behind it rebuilt from their own bays.
4. Neutral Brda: master ripples kept, tree and weather reflections replaced by a faint reflection of fixed buildings.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W, Q = 941, 1672, 6
LUM = np.array([.299, .587, .114])
YY, XX = np.mgrid[0:H, 0:W].astype(float)
VP = np.array([2779., 760.])                       # vanishing point shared by both large roofs
M0, M1 = np.array([1030., 105.]), np.array([1232., 376.])   # middle roof, front verge
APEX, FL, FR = np.array([1368., 329.5]), np.array([1229.5, 640.]), np.array([1553., 640.])
T_MID, T_RIGHT = .153, .170


def arc(foot, n=400):
    """Half of a pointed arch: circle through apex and foot, vertical tangent at the foot."""
    dy = foot[1] - APEX[1]; sg = np.sign(APEX[0] - foot[0]); d = abs(APEX[0] - foot[0]); r = (d * d + dy * dy) / (2 * d); cx = foot[0] + sg * r
    a = np.linspace(np.arcsin(dy / r), 0, n); return np.stack([cx - sg * r * np.cos(a), foot[1] - r * np.sin(a)], -1)


AL, AR = arc(FL), arc(FR)


def cover(draw):
    im = Image.new('L', (W * Q, H * Q)); draw(ImageDraw.Draw(im)); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def polys(ps): return cover(lambda g: [g.polygon([(x * Q, y * Q) for x, y in p], fill=255) for p in ps])


def lines(ls): return cover(lambda g: [g.line([(x * Q, y * Q) for x, y in p], fill=255, width=max(1, round(w * Q))) for p, w in ls])


def mix(c, t, m): c[:] = c * (1 - m[..., None]) + t * m[..., None]


def noise(seed, sx, sy):
    n = ndi.gaussian_filter(np.random.default_rng(seed).normal(size=(H, W)), (sy, sx)); return n / n.std()


def samp(c, y, x): return np.stack([ndi.map_coordinates(c[..., k], [y, x], order=1, mode='nearest') for k in range(3)], -1)


# ---- roofs ----------------------------------------------------------------------------------------------------
def tile_sheet(src):
    """Middle roof rectified to (slope, depth); chimney and skylights replaced by neighbouring tiles of the same rows."""
    s, t = np.mgrid[0:1:680j, 0:.150:530j]; P = M0 + s[..., None] * (M1 - M0); X = P + t[..., None] * (VP - P); r = samp(src, X[..., 1], X[..., 0])
    for y0, y1, x0, x1, dx in ((0, 125, 150, 265, 125), (335, 435, 6, 60, 70), (340, 470, 244, 310, 85), (150, 185, 310, 370, 75)):
        m = np.zeros(r.shape[:2]); m[y0:y1, x0:x1] = 1; m = ndi.gaussian_filter(m, 2) if y0 else ndi.gaussian_filter1d(m, 2, axis=1); r = r * (1 - m[..., None]) + np.roll(r, -dx, 1) * m[..., None]
    r[:42] = r[56:98]; return r


def tiles(sheet, v, u):
    """v along the slope and u in depth, both in sheet px; clean window repeated on a whole number of tile rows with cross-fade."""
    y0, per, f = 150, 186, 14; w = np.mod(v - y0, per); k = np.clip((w - (per - f)) / f, 0, 1); u = 504 - np.abs(np.mod(u, 1000) - 500) if np.max(u) > 505 else np.clip(u, 3, 505)
    a, b = samp(sheet, y0 + w, u), samp(sheet, y0 + w - per, u); t = a * (1 - k[..., None]) + b * k[..., None]; return t


def sweep(front, px):
    """Inverse of front(s) + t (VP - front(s)): returns arc length and t of every pixel."""
    ln = np.r_[0, np.cumsum(np.hypot(*np.diff(front, axis=0).T))]; ang = (VP[1] - front[:, 1]) / (VP[0] - front[:, 0]); q = (VP[1] - px[..., 1]) / (VP[0] - px[..., 0])
    s = np.interp(-q, -ang, ln); x = np.interp(s, ln, front[:, 0]); return s, (px[..., 0] - x) / (VP[0] - x), ln[-1]


def swept_mask(front, t1):
    rear = front + t1 * (VP - front); return polys([np.r_[front, rear[::-1]]])


def dormer(c, sheet, front, ln, s0, s1, ta, tb, lift):
    """Shed dormer in the coordinates of the roof: flatter tiled strip, dark cheek, small window facing the eave."""
    def P(s, t, h=0): x = np.interp(s, ln, front[:, 0]); y = np.interp(s, ln, front[:, 1]); return (x + t * (VP[0] - x), y + t * (VP[1] - y) - h)
    a0, b0, a1, b1, a2, b2 = P(s0, ta), P(s0, tb), P(s1, ta, lift), P(s1, tb, lift * .97), P(s1, ta), P(s1, tb)
    k = polys([[P(s1, ta), P(s1, tb), P(s1 + 9, tb + .002), P(s1 + 9, ta + .002)]]); c *= (1 - .35 * ndi.gaussian_filter(k, 1.2))[..., None]
    mix(c, np.array([48, 40, 36.]) * (1 + .06 * noise(5, 3, 1))[..., None], polys([[a0, a1, a2]]))                 # cheek
    face = polys([[a1, b1, b2, a2]]); mix(c, np.array([62, 51, 45.]) * np.ones((H, W, 3)), face)
    L = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f); g = lambda f, h: L(L(a1, b1, f), L(a2, b2, f), h)
    mix(c, np.array([112, 101, 90.]) * np.ones((H, W, 3)), polys([[g(.12, .20), g(.88, .20), g(.88, .90), g(.12, .90)]])); mix(c, np.array([66, 72, 80.]) * np.ones((H, W, 3)), polys([[g(.17, .27), g(.475, .27), g(.475, .84), g(.17, .84)], [g(.525, .27), g(.83, .27), g(.83, .84), g(.525, .84)]]))
    # tiled strip: solve the bilinear quad on a grid
    e = 1.5; A1, B1 = (a1[0] + e * .8, a1[1] + e), (b1[0] + e * .8, b1[1] + e); q = polys([[a0, b0, B1, A1]]); A = np.array([[*a0, 1], [*b0, 1], [*A1, 1]]); vu = np.linalg.solve(A, np.array([[0, ta], [0, tb], [1, ta]])); v = XX * vu[0, 0] + YY * vu[1, 0] + vu[2, 0]; u = XX * vu[0, 1] + YY * vu[1, 1] + vu[2, 1]
    ys, xs = slice(0, 640), slice(1000, W); sub = np.zeros((H, W, 3)); sub[ys, xs] = tiles(sheet, 150 + v[ys, xs] * (s1 - s0) * 1.9, np.clip(u[ys, xs] / .15 * 530, 3, 505)); mix(c, sub * 1.07, q)
    mix(c, np.array([58, 44, 37.]) * np.ones((H, W, 3)), lines([((A1, B1), 1.1), ((a0, A1), .9)]) * .85)


# ---- timber framing -------------------------------------------------------------------------------------------
def K(x, y): return (1180 + x / 3, 300 + y / 3)     # coordinates measured on a 3x crop


def wood(seed): return np.array([53, 44, 40.]) * (1 + .06 * noise(seed, 5, .8) + .06 * noise(seed + 1, .8, 5))[..., None]


def plaster(src, seed):
    """Tone and grain spectrum of clean master panels, random phase: no copied marks, no tiling."""
    b = src[524:552, 1308:1325]; base = np.mean(b, (0, 1)); g = (src @ LUM)[524:552, 1308:1325]; g = g - g.mean(); n = np.random.default_rng(seed).normal(size=(H, W))
    t = np.fft.ifft2(np.fft.fft2(n) * np.abs(np.fft.fft2(g * np.outer(np.hanning(28), np.hanning(17)), (H, W)))).real; t = np.clip(t / t.std() * g.std(), -16, 14)
    return base * (1 + .010 * noise(seed + 1, 16, 12))[..., None] + t[..., None] * [.95, 1, 1.05]


# whole framing cells that keep the master pixels; seams run under the timbers
KEEP = [[K(*p) for p in q] for q in ([(450, 262), (705, 234), (705, 367), (450, 385)], [(450, 383), (705, 365), (705, 484), (450, 497)], [(285, 505), (450, 497), (705, 484), (895, 475), (895, 626), (285, 659)], [(158, 666), (1015, 621), (1015, 767), (158, 795)],
                                     [(158, 793), (895, 769), (895, 1066), (158, 1075)], [(150, 1073), (806, 1066), (806, 1200), (735, 1230), (735, 1340), (150, 1340)])]


def right_granary(c, a, src, sheet):
    lnR = np.r_[0, np.cumsum(np.hypot(*np.diff(AR, axis=0).T))]; px = np.dstack([XX, YY])
    ys, xs = slice(300, 700), slice(1330, W); s, t, _ = sweep(AR, px[ys, xs]); m = swept_mask(AR, T_RIGHT)
    tx = tiles(sheet, 150 + s * 2.0, np.clip(t / .15 * 440, 3, 505)); sh = 1.03 - .16 * np.clip(s / lnR[-1], 0, 1) ** 2; tx *= sh[..., None]; full = np.zeros((H, W, 3)); full[ys, xs] = tx
    mix(c, full, m); a[:] = np.maximum(a, m)
    ridge = lines([(((APEX[0], APEX[1] + 1.6), tuple(APEX + T_RIGHT * (VP - APEX) + [0, 1.4])), 3.6)]); cap = np.array([176, 88, 55.]) * (1 + .16 * np.sin(XX * 1.05) + .06 * noise(71, 2, 1))[..., None]; mix(c, cap, ridge * (YY < 420)); a[:] = np.maximum(a, ridge)
    for s0, s1, ta, tb in ((52, 104, .040, .066), (56, 108, .112, .138)): dormer(c, sheet, AR, lnR, s0, s1, ta, tb, 17)
    # side wall under the eave
    ey = 640.; to = lambda x, y: (W + 2, y + (VP[1] - y) * (W + 2 - x) / (VP[0] - x)); pl, wd = plaster(src, 81), wood(91)
    wall = polys([[(1547, ey), (1553, ey), to(1553, ey), (W + 2, 748), (1547, 748)]]); mix(c, pl * .80, wall); a[:] = np.maximum(a, wall)
    X = [1549 + 1230 * k for k in (.0225, .0375, .0515, .065, .078, .0905)]; yb = lambda y, x: y + (VP[1] - y) * (x - 1549) / (VP[0] - 1549)
    tm = [((((1549, y), to(1549, y))), w) for y, w in ((660, 4.8), (718, 5))] + [(((x, ey), (x, yb(739, x))), 3.6) for x in X]
    mix(c, wd * .82, lines(tm) * wall)
    for i in (1, 4):
        x0, x1 = X[i - 1] + 2, X[i] - 2
        for y0, y1 in ((672, 703),):
            mix(c, wd * .75, polys([[(x0 - 1, yb(y0 - 2, x0)), (x1 + 1, yb(y0 - 2, x1)), (x1 + 1, yb(y1 + 2, x1)), (x0 - 1, yb(y1 + 2, x0))]]))
            xm = (x0 + x1) / 2; ym = (y0 + y1) / 2; mix(c, np.array([47, 50, 58.]) * (1 + .1 * noise(33, 4, 5))[..., None], polys([[(p, yb(u, p)), (q, yb(u, q)), (q, yb(v, q)), (p, yb(v, p))] for p, q in ((x0 + 1, xm - .5), (xm + .5, x1 - 1)) for u, v in ((y0, ym - .6), (ym + .6, y1))]))
    d = np.clip(YY - yb(ey + 2, XX), 0, None); c *= (1 - .42 * np.exp(-d / 5) * wall)[..., None]
    mix(c, np.array([112, 112, 112.]) * np.ones((H, W, 3)), lines([(((1553, ey + 1.6), to(1553, ey + 1.6)), 3.0)])); mix(c, np.array([70, 70, 71.]) * np.ones((H, W, 3)), lines([(((1553, ey + 3.2), to(1553, ey + 3.2)), 1.2)]))
    gab = polys([np.r_[AL[::-1], AR[1:], [[1549, ey], [1549, 744], [1229.5, 741], [1229.5, ey]]]])
    # strip of the middle granary freed by the narrower arch: corner post, downspout, shaded wall
    old = polys([[(1210.5, 506), (1229, 470), (1229, 545), (1210.5, 536)]]); lowy = 538 + np.mod(YY, 26); mix(c, samp(src, lowy, XX), old * (1 - gab))
    old = polys([[(1228.6, 398), (1246, 400.5), (1300, 417), (1300, 560), (1232, 648), (1228.6, 648)]]); mix(c, pl * (.80 - .30 * np.exp(-np.clip(YY - 398 - .3 * (XX - 1229), 0, None) / 6))[..., None], old * (1 - gab))
    # gable
    gab = polys([np.r_[AL[::-1], AR[1:], [[1549, ey], [1549, 744], [1229.5, 741], [1229.5, ey]]]]); keep = np.clip(ndi.gaussian_filter(polys(KEEP), .4), 0, 1); gen = gab * (1 - keep)
    mix(c, plaster(src, 85), gen); a[:] = np.maximum(a, gab)
    R = lambda y, x0, k: ((K(-200, y - k * (-200 - x0))), K(1300, y - k * (1300 - x0)))
    rails = [(R(255, 510, .107), 5), (R(390, 385, .072), 5.2), (R(505, 290, .05), 5.4), (R(665, 170, .052), 5.6), (R(795, 165, .033), 5.6), (R(940, 190, .021), 5.2), (R(1075, 165, .012), 6.2), (R(1258, 165, 0), 5.6)]
    V = lambda x, y0, y1, d=0: ((K(x, y0), K(x + d, y1)), 5.4); post = [((K(1084, 640), K(1092, 1325)), 8.5), V(895, 480, 1330, 12), V(1015, 600, 780, 4), ((K(1040, 775), K(935, 1066)), 4.6), ((K(920, 1080), K(985, 1252)), 4.6), V(814, 1070, 1330, 4)]
    mix(c, wood(95), lines(rails + post) * gen); up = [V(285, 330, 505), V(360, 250, 500), V(450, 180, 380), V(528, 100, 258), V(625, 100, 250), V(705, 180, 370), V(810, 250, 480), V(895, 330, 490)]
    mix(c, wood(97), lines(up) * gab)
    mix(c, wood(98), polys([[(1229, 645), (1232.4, 645), (1232.4, 741), (1229, 741)]]))
    mix(c, np.array([44, 45, 50.]) * (1 + .08 * noise(34, 4, 5))[..., None], polys([[K(740, 1150), K(803, 1150), K(803, 1249), K(740, 1249)]]) * gab)
    # curved bargeboards with a tile verge
    def off(A, n):                     # inward offset
        t = np.gradient(A, axis=0); t /= np.hypot(*t.T)[:, None]; k = np.stack([-t[:, 1], t[:, 0]], -1); k *= np.sign(((np.array([1385, 640.]) - A) * k).sum(1))[:, None]; return A + n * k
    bw = 9.5; dist = ndi.distance_transform_edt(gab > .5); lo = np.clip((YY - 625) / 20, 0, 1); c *= (1 - .34 * np.exp(-np.clip(dist - bw, 0, None) / 3.2) * gab * (dist > bw - 1) * (1 - lo))[..., None]
    tail = lambda A: np.r_[A, [[A[-1, 0], 648]]]
    bl, br = tail(AL), tail(AR); board = polys([np.r_[bl, off(bl, bw)[::-1]], np.r_[br, off(br, bw)[::-1]]]); mix(c, wood(99) * .95, board); a[:] = np.maximum(a, board)
    inn = lines([(off(bl, bw - .6), 1.0), (off(br, bw - .6), 1.0), (off(bl, 3.4), .8), (off(br, 3.4), .8)]); c *= (1 - .38 * inn)[..., None]
    for A, tone in ((bl, (150, 76, 50)), (br, (190, 122, 88))):
        v = lines([(off(A, -1.0), 2.8)]); mix(c, np.array(tone) * (1 + .20 * np.sign(np.sin(YY * 1.25)) * .6 + .08 * noise(77, 1, 1))[..., None], v); a[:] = np.maximum(a, v)


def middle_granary(c, a, src, sheet):
    front = np.stack([np.linspace(M0[0], M1[0], 200), np.linspace(M0[1], M1[1], 200)], -1); ln = np.linspace(0, 338, 200); px = np.dstack([XX, YY]); m = swept_mask(front, T_MID)
    rear = (XX > 1290) & (YY < 460) & (YY < 331 + .305 * (XX - 1366)); a[rear] = 0
    sky = (XX > 1031) & (XX < 1310) & (YY < M0[1] + .3745 * (XX - M0[0]) + .8); a[sky] = 0
    ys, xs = slice(90, 460), slice(1000, 1480); s, t, _ = sweep(front, px[ys, xs]); full = np.zeros((H, W, 3)); full[ys, xs] = samp(sheet, np.clip(s * 2.01, 0, 679), np.clip(t / .15 * 529, 0, 520))
    patch = polys([[(1036, 106), (1300, 205), (1312, 222), (1290, 222), (1048, 126)], [(1104, 118), (1118, 120), (1166, 145), (1166, 190), (1104, 172)], [(1140, 240), (1160, 240), (1182, 282), (1164, 284)], [(1252, 280), (1284, 280), (1304, 330), (1270, 330)], [(1282, 190), (1420, 190), (1470, 440), (1330, 400), (1300, 240)]]); patch = ndi.gaussian_filter(patch, 1.0)
    mix(c, full, patch * (m > 0)); a[:] = np.maximum(a, m * (XX > 1034))
    r = lines([(((1031, 107), tuple(M0 + T_MID * (VP - M0) + [0, 1.6])), 4.0)]); mix(c, np.array([176, 88, 55.]) * (1 + .16 * np.sin(XX * 1.05) + .06 * noise(72, 2, 1))[..., None], r); a[:] = np.maximum(a, r)
    e = M0 + T_MID * (VP - M0); f = M1 + T_MID * (VP - M1); mix(c, np.array([186, 116, 82.]) * (1 + .1 * np.sign(np.sin(YY * 1.25)))[..., None], lines([((tuple(e), tuple(f)), 1.8)]) * (YY > e[1]))
    for s0, s1, ta, tb in ((74, 138, .030, .058), (74, 138, .094, .122)): dormer(c, sheet, front, ln, s0, s1, ta, tb, 21)
    # window of the side wall now crossed by the curved roof; torn beam above the upper right window
    pl, wd = plaster(src, 61), wood(63); mix(c, pl * .90, polys([[(1249, 420), (1276, 420), (1276, 456), (1249, 456)]]))
    mix(c, pl, polys([[(1068, 220), (1083, 219), (1083, 232), (1068, 232)]])); mix(c, wd, lines([(((976, 223.5), (1086, 214.6)), 4.8), (((1066.4, 214), (1066.4, 262)), 4.6), (((1085, 214), (1085, 262)), 4.4), (((1066, 232.6), (1086, 232)), 3.2)]) * (XX > 1062))


# ---- town, promenade, railing ---------------------------------------------------------------------------------
def town(c, a, src):
    T = lambda x: 516 - .077 * x; B = lambda x: 627 - .02 * x; G = lambda x: 697 + .016 * x; RD = lambda x: 475.5 - .06 * (x - 150); P = 43.0
    # one clean two-bay unit, assembled from visible bays
    end = 343.; reg = polys([[(97, 480), (97, G(97)), (end, G(end)), (end, T(end)), (97, T(97))]]); low = polys([[(-1, 589), (97, 589), (97, G(97)), (-1, G(0))]]); mreg = np.maximum(reg, low * (XX < 97))
    v = (YY - T(XX)) / (B(XX) - T(XX)); vf = lambda x, vv: T(x) + vv * (B(x) - T(x)); u = np.mod(XX - 62.5, P)
    up = samp(src, vf(62.5 + u, v), 62.5 + u); u1 = np.mod(XX - 62.5, P / 2); mid = samp(src, vf(105.4 + u1, v), 105.4 + u1); lowr = samp(src, vf(105.4 + u1, v), 105.4 + u1); base = np.median(src[640:676, 107:110], (0, 1)); lowr = np.where((v > 1.452)[..., None], base * (1 + .03 * noise(17, 5, 1))[..., None], lowr)
    f = np.where((v < .655)[..., None], up, np.where((v < 1.03)[..., None], mid, lowr)); f *= (1 - .22 * np.clip((YY - G(XX) + 7) / 1.2, 0, 1) - .15 * np.exp(-((YY - G(XX) + 7) / .8) ** 2))[..., None]
    f *= (1 + .012 * noise(19, 30, 20))[..., None]; mreg = np.where((XX < 105.5) & (v < .62), 0, mreg); mix(c, f, mreg); a[:] = np.maximum(a, mreg)
    # roof, chimneys
    x1 = end - 1; rf = polys([[(118, RD(118)), (x1 - 13, RD(x1 - 13)), (x1 + 2, T(x1) - .5), (x1 + 2, T(x1) + 1), (118, T(118) + .5)]]); w = (YY - RD(XX)) / (T(XX) - RD(XX)); ur = 92 + np.abs(np.mod(XX - 118, 60) - 30); a[(XX > 122) & (XX < 372) & (YY < 520.5) & (rf < .01) & (mreg < .01)] = 0
    for dx in (0, 88, 170):
        X, Y = 138 + dx, RD(138 + dx) - 10.5; b = src[463:480, 138:153]; k = polys([[(X + .8, Y), (X + 13, Y), (X + 13, Y + 3), (X + 12.2, Y + 3), (X + 12.2, Y + 15), (X + 1.6, Y + 15), (X + 1.6, Y + 3), (X + .8, Y + 3)]]); yy, xx = YY - Y + 463.6, XX - X + 138; t = samp(src, np.clip(yy, 464, 474), np.clip(xx, 140, 150)); mix(c, t, k); a[:] = np.maximum(a, k)
    yr = lambda x: np.where(x < 80, 482, 476.4); mix(c, samp(src, yr(ur) + 1.5 + w * (T(ur) - yr(ur) - 3), ur), rf); mix(c, np.array([84, 83, 84.]) * np.ones((H, W, 3)), lines([(((118, RD(118) + .6), (x1 - 13, RD(x1 - 13) + .6), (x1 + 1, T(x1))), 1.4)])); a[:] = np.maximum(a, rf)
    # neighbour: left bay repeated from its visible right bay
    n = polys([[(343, 545), (386.5, 545), (386.5, 700), (343, 700)]]) * (XX >= end); mix(c, samp(src, YY, np.where(XX > 366.5, XX + 20, np.where(XX > 346.5, XX + 40, 387.5))), n); a[:] = np.maximum(a, n)
    roofn = polys([[(end, 521), (412, 520), (412, 541), (end, 541)]]) * (XX < 378); mix(c, samp(src, np.clip(YY, 523, 539.5), 380 + np.mod(XX, 14)), roofn); a[:] = np.maximum(a, roofn)
    # plinths hidden by the hedge
    for x0, x1, y0, donor in ((343, 414, 678, None), (414, 452, 679, (452, 462)), (486, 538, 681, (452, 462))):
        r = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < 702)
        if donor: d = samp(src, YY, donor[0] + np.abs(np.mod(XX, 18) - 9))
        else: d = np.median(src[636:650, 387:390], (0, 1)) * (1 + .03 * noise(23, 4, 1) - .22 * (YY > 693))[..., None]
        c[r] = d[r]
    r = (XX >= 522.5) & (XX < 538) & (YY > 640) & (YY < 702); c[r] = samp(src, YY, 503 + np.mod(XX, 7))[r]
    r = (XX >= 418) & (XX < 437) & (YY >= 648) & (YY < 679); c[r] = samp(src, YY, XX + 22)[r]
    # white house beside the granary
    wall = np.median(src[600:618, 544:550], (0, 1)); h = polys([[(538, 588), (617.5, 588), (617.5, 703), (538, 703)]]) + polys([[(600, 574), (617.5, 574), (617.5, 588), (600, 588)]]); t = wall * (1 + .02 * noise(27, 6, 5) + .02 * noise(28, 1, 1) - .16 * (YY > 694))[..., None]; mix(c, t, np.clip(h, 0, 1))
    for X in (558.4, 586, 611.5):
        for Y in (0, 53): m = (np.abs(XX - X) < 7.2) & (YY > 591 + Y) & (YY < 621.5 + Y) & (XX < 617); c[m] = samp(src, YY - Y, XX - X + 558.4)[m]
    m = (YY > 641) & (YY < 643.4) & (XX > 538) & (XX < 617); c[m] *= .86
    q = (XX < 617) & (YY > 545) & (YY < 704); rr, gg, bb = (c[..., k] for k in range(3)); gm = np.clip((gg - np.maximum(rr * .92, bb + 8)) / 6, 0, 1) * q; mix(c, (c @ LUM)[..., None] * [1.13, .97, .82], gm)
    a[(YY > 560) & (XX < 618)] = np.where((YY > 575) & (XX < 618), 1, a)[(YY > 560) & (XX < 618)]


BOLLARDS = [[(942.4, 742.6), (942.4, 731), (944, 728), (955, 728), (957.6, 731), (957.6, 742.6)], [(1276, 749), (1276, 734), (1278, 731.4), (1290, 731.4), (1292, 734), (1292, 749)]]


def promenade(c, src):
    old = src.copy(); g0 = np.interp(XX[0], [0, 354, 356, 450, 538, 618], [697, 702.6, 700, 699, 701, 703]); wt = np.interp(XX[0], [0, 1672], [732.2, 749.5])
    tone = np.median(old[728:731, 180:240], (0, 1)); m = np.clip(YY - g0 + .5, 0, 1) * (YY < np.interp(XX, [0, 620], [731, 738])) * (XX < 618); d = (YY - g0) / 32; t = tone * (.93 + .09 * d + .03 * noise(41, 9, .8) + .025 * noise(42, 1.4, .7))[..., None]
    for k in (.10, .24, .45, .74): t *= (1 - .10 * np.exp(-((d - k) / .02) ** 2))[..., None]
    t *= (1 - .30 * np.exp(-np.clip(YY - g0, 0, None) / 1.6))[..., None]; mix(c, t, m)
    # right end of the quay under the removed shrub
    r = (XX > 1431) & (YY >= 740) & (YY < 752); dy = .010 * (XX - 1330); q = samp(old, YY - dy * 0, 1300 + np.abs(np.mod(XX - 1440, 200) - 100)); pv = YY < 747; q[pv] = (np.median(old[743:746, 1300:1400], (0, 1)) * (1 + .03 * noise(44, 6, .8))[..., None])[pv]; c[r] = q[r]
    # granary walls behind the railing: columns continued to the ground, sill of the right granary, clean paving
    b = np.interp(XX, [617, 870, 1232, 1432], [735, 738.5, 742, 743.6]); bol = polys([BOLLARDS[0], BOLLARDS[1]]); z = (XX > 617.6) & (XX < 1432) & (YY > 700) & (YY < b + .5)
    col = c[694:700].mean(0)[None].repeat(H, 0) * (1 + .02 * noise(45, 1.5, 3) - .30 * np.exp(-np.clip(b - YY, 0, None) / 1.4))[..., None]; c[z] = col[z]
    low = (XX > 1232.4) & (YY > 721) & z & (np.abs(XX - 1311) > 5) & (np.abs(XX - 1354) > 4) & (np.abs(XX - 1276.5) > 4); pp = plaster(old, 47) * (1 - .30 * np.exp(-np.clip(b - YY, 0, None) / 1.4))[..., None]; c[low] = pp[low]; mix(c, wood(49), lines([(((1232, 719.3), (1433, 719.3)), 5.2)]))
    for x0, x1 in ((722, 740), (858, 876), (1222, 1232), (1294, 1309), (1322, 1355)):
        r = (XX >= x0) & (XX < x1) & (YY >= b + .5) & (YY < b + 7.5); c[r] = np.roll(old, 38 if x0 < 1300 else 60, 1)[r]
    mix(c, old, bol)
    iron = np.array([44, 49, 54.]) * np.ones((H, W, 3)); ls, bars = [], []
    def fence(x0, x1, posts, top, foot):
        ls.append((((x0, top(x0)), (x1, top(x1))), 1.7)); ls.append((((x0, foot(x0) - 6), (x1, foot(x1) - 6)), 1.2))
        for x in posts: ls.append((((x, top(x) - 2.4), (x, foot(x) - 1.4)), 2.7)); ls.append((((x - 3, foot(x) - .6), (x + 3, foot(x) - .6)), 1.7))
        for x in np.arange(x0 + 1.9, x1, 3.8): bars.append((((x, top(x)), (x, foot(x) - 6)), .85))
    top = lambda x: np.interp(x, [0, 470, 617, 1424, W], [701.3, 702, 703.6, 705, 705.6]); foot = lambda x: np.interp(x, [0, 617, 668, 1211, 1424, W], [731, 736.7, 737.4, 742.4, 744.6, 746.2])
    for x0 in range(0, W, 19): fence(x0, min(x0 + 19, W), [], top, foot)
    for x in (17.4, 53, 94, 133, 171, 206, 248, 286, 329, 372, 417, 470, 523, 578, 622, 668, 713, 756, 800, 849, 898, 971, 1052, 1131, 1211, 1284, 1354, 1424, 1494, 1565, 1637): ls.append((((x, top(x) - 2.4), (x, foot(x) - 1.4)), 2.7)); ls.append((((x - 3, foot(x) - .6), (x + 3, foot(x) - .6)), 1.7))
    f = np.maximum(lines(ls), lines(bars) * .8) * (1 - bol); mix(c, iron, f); lamp = np.zeros((H, W)); x = 133.
    pole = lines([(((x, 572), (x, 729)), 2.1), (((x, 690), (x, 730)), 3.4), (((x - 4, 571.5), (x + 4, 571.5)), 1.5)]); hd = polys([[(x - 3.6, 571), (x + 3.6, 571), (x + 5.2, 558), (x - 5.2, 558)]]); cap = polys([[(x - 6.4, 558), (x + 6.4, 558), (x + 3, 552.6), (x + .8, 551.6), (x + .5, 548.6), (x - .5, 548.6), (x - .8, 551.6), (x - 3, 552.6)]])
    mix(c, iron, pole); mix(c, np.array([176, 178, 172.]) * np.ones((H, W, 3)), hd); mix(c, iron, np.maximum(cap, lines([(((x - 4.6, 558), (x - 3.2, 571)), 1), (((x + 4.6, 558), (x + 3.2, 571)), 1), (((x, 558), (x, 571)), .8)])))
    return np.maximum.reduce([f, pole, hd, cap, bol])


SHORE = [(0, 773), (140, 775.5), (400, 783), (560, 787), (690, 791), (940, 796.5), (1290, 802.5), (1672, 807.5)]


def water(c, src):
    ye = np.interp(XX[0], *zip(*SHORE)); w = np.clip(YY - ye + .5, 0, 1); s = src.copy(); s[938:] = s[934:937][::-1]; inside = YY > ye + 2
    L = s @ LUM; n = np.where(inside, L, 0); g = lambda q: ndi.gaussian_filter(q, (5, 26)); lo = g(n) / np.maximum(g(inside.astype(float)), 1e-3); rip = L - lo; sd = np.sqrt(g(np.where(inside, rip ** 2, 0)) / np.maximum(g(inside.astype(float)), 1e-3)); d = np.clip((YY - ye) / 145, 0, 1)
    rip = np.clip(rip / np.maximum(sd, 2), -2.6, 3.0) * (4 + 7.5 * d)
    m = 2 * ye - YY; arch = samp(ndi.gaussian_filter(c, (3, 1.6, 0)), np.clip(ye - (YY - ye) * 1.9, 0, H - 1), np.clip(XX + rip * .35, 0, W - 1)); arch = ndi.gaussian_filter(arch, (4, 5, 0)); arch = arch * .6 + (arch @ LUM)[..., None] * .4
    base = np.array([72, 82, 88.]) * (.80 + .32 * d)[..., None]; base = base * .74 + arch * .22; base *= (1 - .42 * np.exp(-np.clip(YY - ye, 0, None) / 7))[..., None]; t = base + rip[..., None] * [.95, 1.0, 1.04]
    mix(c, t, w); return w


def build(m):
    f = m.astype(float); src = f[..., :3].copy(); a = f[..., 3] / 255; a = np.where(a < .06, 0, a); lab, n = ndi.label(a > .5); sz = ndi.sum(a > .5, lab, range(1, n + 1)); big = ndi.binary_dilation(lab == int(np.argmax(sz)) + 1, iterations=2); a[~big] = 0
    i = ndi.distance_transform_edt(~(ndi.binary_erosion(np.pad(a, 3, mode='edge') > .97, iterations=2)[3:-3, 3:-3]), return_distances=False, return_indices=True); e = a < .97; src[e] = src[i[0], i[1]][e]; c = src.copy()
    g = src.copy(); sheet = tile_sheet(f[..., :3])
    town(c, a, g); middle_granary(c, a, g, sheet); right_granary(c, a, g, sheet)
    # half-blocked ground-floor window of the left granary; bright marks in the glazed door
    s = samp(g, 402 + (YY - 671.5) * 1.0 + 0, 1368 + (XX - 667) * .9); r = polys([[(660.4, 671.6), (674.4, 671.6), (674.4, 703), (660.4, 703)]]); mix(c, np.array([49, 50, 56.]) * (1 + .1 * noise(51, 3, 5))[..., None], r); mix(c, wood(53), lines([(((667.4, 671), (667.4, 703)), 1.3), (((660, 686), (675, 686)), 1.2)]))
    dr = (XX > 1310) & (XX < 1349) & (YY > 667) & (YY < 716); L = c @ LUM; c[dr] *= np.minimum(1, 66 / np.maximum(L, 1))[dr][:, None]; gl = dr & (XX > 1313) & (XX < 1346) & (YY > 670) & (YY < 701); c[gl] = (np.minimum(L, 54)[..., None] * [.93, .98, 1.08])[gl]
    fe = promenade(c, g); w = water(c, g); a[YY > 700] = 1
    # green residue on fixed parts
    r, gg, b = (c[..., k] for k in range(3)); L = c @ LUM; gr = np.clip((gg - np.maximum(r, b) - 1) / 6, 0, 1) * (YY < 735) * (w < .01); mix(c, L[..., None] * [1.05, .98, .88], gr)
    k = ndi.distance_transform_edt(~(a > .97), return_distances=False, return_indices=True); e = a < .97; c[e] = c[k[0], k[1]][e]
    sm = np.clip((ndi.gaussian_filter((a > .5).astype(float), .8, mode='nearest') - .5) * 1.6 + .5, 0, 1); a = np.where(YY < 700, sm, 1)
    a = np.where(a < .02, 0, np.where(a > .98, 1, a)); o = np.dstack([c, a * 255]); o[a == 0] = 0; return o.round().clip(0, 255).astype(np.uint8), fe, w


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True)
    o, _, _ = build(np.array(Image.open(q.master).convert('RGBA'))); Image.fromarray(o).save(q.out / 'master.png', optimize=True); al = o[..., 3]
    print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum())}))
