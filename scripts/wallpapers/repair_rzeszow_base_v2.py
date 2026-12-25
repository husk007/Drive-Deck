#!/usr/bin/env python3
"""Rzeszow, town hall BASE V2: local repair of our own master (magenta original of 2026-11-29). No generation, no photo pixels.

1. Hall as in reality: flat-topped square bell-cote with arcade, two ball finials and the gilded eagle on a rod instead of the domed
   lantern; obelisks on the gable shoulders; arcaded brick frieze and the small balcony with a door under the clock; whiter walls with
   cream trims, brown sandstone piers, dark roof, tall brick chimneys.
2. True alpha computed from the chroma key, spill removed. Frame moved 16 px down for a top margin.
3. Hard ownership: far street and corner house / town hall and north frontage / square with the lamp and the tree guard.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/rzeszow-ratusz-local-intake-13003ed8cebc4f22/master.png'
W, Hh, DY = 1672, 941, 16
LUM = np.array([.299, .587, .114], np.float32)

def poly(p, f=.4, k=4):
    x0 = max(int(min(q[0] for q in p)) - 4, 0); y0 = max(int(min(q[1] for q in p)) - 4, 0); x1 = min(int(max(q[0] for q in p)) + 5, W); y1 = min(int(max(q[1] for q in p)) + 5, Hh)
    im = Image.new('L', ((x1 - x0) * k, (y1 - y0) * k)); ImageDraw.Draw(im).polygon([((x - x0) * k, (y - y0) * k) for x, y in p], fill=255)
    m = np.zeros((Hh, W), np.float32); m[y0:y1, x0:x1] = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), f) if f else m
def disc(x, y, a, b=None, f=.4): return poly([(x + a * np.cos(t), y + (b or a) * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 48, endpoint=False)], f)
def mix(o, c, m): return o * (1 - m[..., None]) + np.asarray(c, np.float32) * m[..., None]
def lum(o): return (o @ LUM)[..., None]
def over(d, s):
    a = s[..., 3:] / 255; b = d[..., 3:] / 255; oa = a + b * (1 - a)
    return np.dstack([(s[..., :3] * a + d[..., :3] * b * (1 - a)) / np.maximum(oa, 1e-4), oa * 255])
def warp(o, M):
    p = o.copy(); p[..., :3] *= p[..., 3:] / 255; f = cv2.INTER_CUBIC
    r = cv2.warpPerspective(p, np.float32(M), (W, Hh), flags=f) if len(M) == 3 else cv2.warpAffine(p, np.float32(M), (W, Hh), flags=f)
    a = np.clip(r[..., 3:], 0, 255); return np.dstack([np.clip(r[..., :3] / np.maximum(a / 255, 1e-3), 0, 255), a])

class Draw:
    """supersampled sticker in frame coordinates"""
    def __init__(s, x, y, w, h, k=12): s.x, s.y, s.w, s.h, s.k = x, y, w, h, k; s.im = Image.new('RGBA', (w * k, h * k)); s.d = ImageDraw.Draw(s.im)
    def P(s, p, c): s.d.polygon([((a - s.x) * s.k, (b - s.y) * s.k) for a, b in p], fill=tuple(int(v) for v in c) + ((255,) if len(c) == 3 else ()))
    def E(s, x, y, a, b, c): s.P([(x + a * np.cos(t), y + b * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 40, endpoint=False)], c)
    def out(s, grain=2.2, seed=3):
        k = s.k; a = np.asarray(s.im, np.float32).copy(); a[..., :3] *= a[..., 3:] / 255; q = a.reshape(s.h, k, s.w, k, 4).mean((1, 3)); q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-3)
        n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (s.h, s.w)).astype(np.float32), (0, 0), .8); q[..., :3] = np.clip(q[..., :3] + n[..., None] * grain, 0, 255)
        r = np.zeros((Hh, W, 4), np.float32); r[s.y:s.y+s.h, s.x:s.x+s.w] = q; return r

def matte():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); key = np.median(c[5:200, 5:900].reshape(-1, 3), 0); s = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; s0 = min(key[0], key[2]) - key[1]
    bg = s > .5 * s0; near = ndi.distance_transform_edt(~bg) < 4.5; al = np.where(near, 1 - np.clip((s - 6) / (s0 * .93 - 6), 0, 1), 1.); al = np.where(al < .06, 0, np.where(al > .95, 1, al))
    a = np.maximum(al, .12)[..., None]; f = np.where((al < 1)[..., None], np.clip((c - (1 - a) * key) / a, 0, 255), c)
    # weak edge pixels take the colour of the nearest solid pixel
    solid = (al >= 1) & (s < 18); i = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); n = c[i[0], i[1]]; t = np.clip((.85 - al) / .5, 0, 1)[..., None]; f = f * (1 - t) + n * t
    zone = ndi.distance_transform_edt(~bg) < 9; ex = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1] - 2, 0, None) * zone; f[..., 0] -= ex; f[..., 2] -= ex
    g = np.minimum(f[..., 1], np.maximum(f[..., 0], f[..., 2])); g = np.where(np.minimum(f[..., 0], g) - f[..., 2] > 45, np.minimum(g, .80 * f[..., 0]), g); f[..., 1] = np.where(zone, g, f[..., 1])
    o = np.dstack([f, al * 255]); lab, m = ndi.label(al > 0, np.ones((3, 3))); sz = ndi.sum(al > 0, lab, range(1, m + 1)); o[(lab > 0) & (lab != int(np.argmax(sz)) + 1)] = 0
    lamp = poly([(365, 318), (550, 318), (550, 520), (365, 520)], 0) > .5; g = lum(o[..., :3]); t = np.clip((g - 90) / 60, 0, 1); o[..., :3] = np.where(lamp[..., None], g + (o[..., :3] - g) * 0 + np.array([-2, 0, 1]) * (1 - t) + np.array([2, 1, -4]) * t, o[..., :3])
    o[al == 0] = 0; return o

HALL = [(900, 0), (1600, 0), (1600, 575), (1594, 582), (1594, 838), (1352, 856), (915, 846), (915, 640), (926, 640), (926, 470), (912, 465)]
def tone(o):
    c = o[..., :3]; hall = poly(HALL, .5); y, x = np.mgrid[0:Hh, 0:W].astype(np.float32); l = lum(c)[..., 0]; sat = (c[..., 0] - c[..., 2]) / np.maximum(c[..., 0], 1)
    trims = [poly(p, .8) for p in ([(930, 462), (957, 460), (957, 655), (930, 657)], [(1310, 455), (1347, 440), (1347, 760), (1310, 740)], [(1072, 545), (1180, 540), (1180, 650), (1072, 655)], [(970, 550), (1056, 548), (1056, 655), (970, 657)], [(1196, 540), (1292, 538), (1292, 650), (1196, 652)], [(1118, 476), (1134, 476), (1150, 505), (1178, 546), (1074, 549), (1098, 505)])]
    trims += [disc(1016, 506, 25, 25, .8), disc(1244, 491, 28, 28, .8)]; tr = np.clip(sum(trims), 0, 1)
    wall = hall * np.clip((l - 95) / 60, 0, 1) * np.clip((.42 - sat) / .10, 0, 1) * np.clip((sat - .05) / .06, 0, 1); piers = hall * np.clip((y - (757 + (x - 930) * .012)) / 4, 0, 1) * (x < 1352) * wall
    k = (.62 - .30 * tr)[..., None]; w = lum(c) + (c - lum(c)) * (1 - k); w = np.clip(w * (1.075 - .055 * tr)[..., None], 0, 250); w = mix(w, c * np.array([.80, .745, .67], np.float32), np.clip(piers / np.maximum(wall, 1e-3), 0, 1) * (wall > 0)); c[:] = mix(c, w, wall)
    red = hall * np.clip((c[..., 0] - c[..., 1] - 40) / 25, 0, 1); roof = np.maximum(poly([(1296, 300), (1500, 300), (1490, 500), (1560, 540), (1600, 585), (1480, 520), (1350, 440), (1352, 380), (1330, 350)], .8), 0) * red
    strip = red * poly([(905, 470), (905, 448), (1300, 420), (1350, 420), (1350, 440), (960, 465)], .8); c[:] = mix(c, lum(c) * np.array([.86, .68, .64], np.float32) * .92 + c * np.array([.16, .16, .16], np.float32), roof * .92); c[:] = mix(c, c * .80, strip)
    # yellow frontage and the pink one a little calmer
    return o

BRICK = np.array([150, 82, 60], np.float32)
def chimneys(o):
    """dormant small chimneys become tall brick stacks"""
    base = o.copy(); o[334:361, 1373:1382, 3] = 0; o[334:361, 1410:1420, 3] = 0; m = np.zeros_like(o); m[340:384, 1378:1415] = base[340:384, 1378:1415]; keep = poly([(1379, 341), (1414, 341), (1411, 360), (1409, 383), (1380, 383), (1382, 358)], .3); m[..., 3] *= keep
    # body stretched, cap kept at its size
    body = np.zeros_like(o); r = cv2.resize(m[355:373, 1376:1416], (40, 54), interpolation=cv2.INTER_CUBIC); body[319:373, 1376:1416] = np.clip(r, 0, 255); cap = warp(m * (np.mgrid[0:Hh, 0:W][0] < 354)[..., None], [[1, 0, 0], [0, 1, -34]])
    st = over(body, cap); a = st[..., 3:]; b = st[..., :3]; st[..., :3] = mix(b, lum(b) * np.array([1.18, .80, .68], np.float32), np.ones((Hh, W), np.float32) * .55); y, x = np.mgrid[0:Hh, 0:W]; st[..., :3] *= (1 - .10 * ((y % 4) == 0) * (y > 322))[..., None]
    o = over(o, st)
    # cream chimney by the gable -> brick
    q = poly([(1302, 296), (1329, 296), (1329, 312), (1325, 354), (1302, 344)], .4) * (o[..., 3] / 255); t = lum(o[..., :3]) * np.array([.60, .365, .30], np.float32) * (1 - .12 * ((y % 4) == 0))[..., None]; o[..., :3] = mix(o[..., :3], t, q); return o

F0, F1, F2, SHD, DK, MET = (234, 227, 216), (215, 205, 191), (184, 173, 158), (146, 134, 119), (62, 56, 52), (70, 72, 74)
def bellcote(o):
    """square flat-topped bell-cote behind the gable peak"""
    src = o.copy(); y, x = np.mgrid[0:Hh, 0:W].astype(np.float32)
    # eagle: own gilded eagle, smaller, on a thin rod
    e = src.copy(); e[..., 3] *= poly([(1105, 10), (1170, 10), (1170, 71), (1105, 71)], 0); g = e[..., :3]; gl = lum(g); g[:] = np.clip(gl * np.array([1.18, .90, .36], np.float32) + np.array([14, 4, 0], np.float32), 0, 255); s = .84; e = warp(e, [[s, 0, 1129.5 - s * 1137.5], [0, s, 25 - s * 17]])
    peak = poly([(1127.5, 177.5), (1085, 224), (1074, 236), (1074, 260), (1190, 260), (1190, 240), (1177, 227), (1130, 180)], .3); ledge = np.clip(poly([(1070, 205.5), (1101, 197.5), (1112, 194), (1112, 230), (1070, 230)], .3) + poly([(1149, 196), (1183, 193.5), (1194, 201), (1194, 235), (1149, 235)], .3), 0, 1)
    drop = poly([(1066, 80), (1200, 80), (1200, 203), (1192, 203), (1184, 194), (1149, 196), (1130, 178.5), (1127, 177.5), (1108, 198), (1072, 206), (1066, 206)], .3) + poly([(1090, 0), (1185, 0), (1185, 84), (1090, 84)], 0); o[..., 3] *= 1 - np.clip(drop, 0, 1)
    d = Draw(1060, 60, 150, 170); L, R, Q = 1083, 1175, 1188; sl = lambda a, b=0: b - .105 * (a - L); T = 119; dq = 15
    top = lambda a: T + sl(a); side = lambda a, h: h + sl(R) + (a - R) * (dq / (Q - R))
    d.P([(L, top(L)), (R, top(R)), (R, 215), (L, 215)], F0); d.P([(R, top(R)), (Q, side(Q, T)), (Q, 215), (R, 215)], (168, 104, 80))
    for i in range(26): yy = T + 12 + i * 3.4; d.P([(R, yy + sl(R)), (Q, side(Q, yy)), (Q, side(Q, yy + .5)), (R, yy + .5 + sl(R))], (128, 80, 62))
    for a in (R, Q - 2): d.P([(a, side(a, T)), (a + 2, side(a + 2, T)), (a + 2, 215), (a, 215)], F2)
    def arch(x0, x1, y0, y1, c, s=sl): cx = (x0 + x1) / 2; r = (x1 - x0) / 2; return [(x0, y1 + s(x0)), (x0, y0 + r + s(x0))] + [(cx - r * np.cos(t), y0 + r - r * 1.15 * np.sin(t) + s(cx - r * np.cos(t))) for t in np.linspace(0, np.pi, 14)] + [(x1, y0 + r + s(x1)), (x1, y1 + s(x1))]
    ops = [(1091, 1100, 143, 186), (1109, 1118, 141, 168), (1138, 1147, 141, 169), (1156.5, 1165.5, 143, 188)]
    for x0, x1, y0, y1 in ops: d.P(arch(x0 - 2, x1 + 2, y0 - 2.2, y1 + 1.5, 0), F1); d.P(arch(x0 - .5, x1 + .5, y0 - .6, y1, 0), SHD); d.P(arch(x0 + 2.2, x1, y0 + .4, y1, 0), (146, 172, 196, 0))
    d.P([(L, 189 + sl(L)), (R, 189 + sl(R)), (R, 191 + sl(R)), (L, 191 + sl(L))], F2)
    # cornice, attic with raised middle, metal cover
    for h0, h1, ov, cf, cs in ((T + 9, T + 11.5, 1.2, F2, SHD), (T - 1, T + 3, 2.4, F2, SHD), (T - 5, T - 1, 4.4, F0, F2), (T - 6.6, T - 5, 5.2, MET, (54, 56, 58))):
        a, b, q = L - ov, R + ov * .6, Q + ov; d.P([(a, h0 + sl(a)), (b, h0 + sl(b)), (b, h1 + sl(b)), (a, h1 + sl(a))], cf); d.P([(b, h0 + sl(b)), (q, side(q, h0)), (q, side(q, h1)), (b, h1 + sl(b))], cs)
    m = [(a, T - 6.4 - 9 * (np.sin(np.pi * np.clip((a - 1096) / 66, 0, 1)) ** .55) + sl(a)) for a in np.linspace(1096, 1162, 30)]; d.P([(1096, T - 6 + sl(1096))] + m + [(1162, T - 6 + sl(1162))], F0); d.P(m + [(a, b + 1.6) for a, b in m[::-1]], MET)
    for a in (L + 1.5, R - 1): yy = T - 6 + sl(a); d.P([(a - 1.6, yy), (a - .8, yy - 9), (a + .8, yy - 9), (a + 1.6, yy)], MET); d.E(a, yy - 12, 3.4, 3.4, DK); d.E(a - .9, yy - 13, 1.1, 1.1, (120, 120, 118)); d.P([(a - .55, yy - 15), (a + .55, yy - 15), (a, yy - 21)], DK)
    rx = 1129.5; ry = T - 15 + sl(rx); d.P([(rx - 3, ry + 1), (rx - 1.3, ry - 7), (rx + 1.3, ry - 7), (rx + 3, ry + 1)], MET); d.P([(rx - .9, ry - 5), (rx - .8, 66), (rx + .8, 66), (rx + .9, ry - 5)], DK)
    b = d.out(1.8); shade = 1 - .16 * np.exp(-np.clip(y - (T + 11 + sl(x)), 0, None) / 6) * (y > T + 10 + sl(x)); b[..., :3] *= shade[..., None]
    ball = Draw(1120, 60, 20, 30); ball.E(rx, 76, 3.9, 3.9, (150, 104, 34)); ball.E(rx - .8, 75, 2.8, 2.8, (206, 158, 62)); ball.E(rx - 1.5, 74.2, 1, 1, (246, 218, 140))
    # what is left of the old lantern base next to the peak goes under the bell-cote
    o = over(b, o); return over(over(o, ball.out(0)), e)

def obelisk(o, cx, yb, h, w, vol):
    """stone obelisk with a ball on the shoulder of the gable"""
    d = Draw(int(cx) - 25, int(yb - h) - 14, 50, int(h) + 24); t = yb - h
    d.P([(cx - w * .62, yb), (cx + w * .62, yb), (cx + w * .62, yb - 5), (cx - w * .62, yb - 5)], F1); d.P([(cx + w * .3, yb), (cx + w * .62, yb), (cx + w * .62, yb - 5), (cx + w * .3, yb - 5)], F2)
    d.P([(cx - w * .5, yb - 5), (cx - w * .68, yb - 13), (cx - w * .56, yb - 17), (cx + w * .56, yb - 17), (cx + w * .68, yb - 13), (cx + w * .5, yb - 5)], F0); d.P([(cx + w * .26, yb - 5), (cx + w * .32, yb - 17), (cx + w * .56, yb - 17), (cx + w * .68, yb - 13), (cx + w * .5, yb - 5)], F2)
    d.P([(cx - w * .56, yb - 17), (cx + w * .56, yb - 17), (cx + w * .52, yb - 18.4), (cx - w * .52, yb - 18.4)], SHD)
    d.P([(cx - w * .42, yb - 18), (cx - w * .12, t + 9), (cx + w * .12, t + 9), (cx + w * .42, yb - 18)], F0); d.P([(cx + w * .18, yb - 18), (cx + w * .05, t + 9), (cx + w * .12, t + 9), (cx + w * .42, yb - 18)], F2)
    d.P([(cx - 1, t + 10), (cx + 1, t + 10), (cx + 1, t + 5), (cx - 1, t + 5)], DK); d.E(cx, t + 3.5, 3.6, 3.6, DK); d.E(cx - 1, t + 2.4, 1.1, 1.1, (124, 124, 120)); d.P([(cx - .5, t), (cx + .5, t), (cx, t - 6)], DK)
    return over(o, d.out(2, seed=int(cx)))

def shoulders(o):
    for p in ([(920, 380), (952, 380), (952, 411.5), (922, 414), (920, 414)], [(1314, 338), (1351, 338), (1357, 372), (1352, 377), (1317, 378.5)]):
        m = poly(p, .3)
        if p[0][0] < 1000: o[..., 3] *= 1 - m
        else:                                    # roof behind: continue our own tiles
            t = np.roll(np.roll(o[..., :3], -105, 1), -45, 0); f = mix(o[..., :3], t, m); o[..., :3] = f
    o = obelisk(o, 938, 415, 80, 17, 0); return obelisk(o, 1335, 380, 92, 20, 1)

def frieze(o):
    """arcaded frieze: small arches on corbels with brick between them"""
    x0, x1, n = 957., 1306., 17; bot = lambda a: 463.6 - (a - 955) * .0715; H = lambda a: 18.5 + (a - 955) * .006; d = Draw(945, 425, 375, 70); xs = x0 + (x1 - x0) * ((np.arange(n + 1) / n) * .94 + .06 * (np.arange(n + 1) / n) ** 2)
    for i in range(n):
        a, b = xs[i], xs[i+1]; w = b - a; d.P([(a, bot(a)), (b, bot(b)), (b, bot(b) + H(b) * .55), (a, bot(a) + H(a) * .55)], (170, 92, 66))
        for q in np.linspace(a, b, 8)[1:-1]: d.P([(q - .25, bot(q)), (q + .25, bot(q)), (q + .25, bot(q) + 10), (q - .25, bot(q) + 10)], (140, 78, 58))
        c = (a + b) / 2; r = w * .5 - 2.1; cy = bot(c) + H(c) * .28 + r * .86
        d.P([(c - r - 1.3, cy + 7 + r * .5)] + [(c - (r + 1.3) * np.cos(t), cy - (r + 1.3) * .9 * np.sin(t)) for t in np.linspace(0, np.pi, 18)] + [(c + r + 1.3, cy + 7 + r * .5)], F1)
        d.P([(c - r, cy + 8 + r * .5)] + [(c - r * np.cos(t), cy - r * .9 * np.sin(t)) for t in np.linspace(0, np.pi, 18)] + [(c + r, cy + 8 + r * .5)], (206, 197, 181)); d.P([(c - r + 1.2, cy + 9 + r * .5)] + [(c + .8 - (r - .5) * np.cos(t), cy + 1.6 - (r - .5) * .9 * np.sin(t)) for t in np.linspace(0, np.pi, 18)] + [(c + r, cy + 9 + r * .5)], (233, 226, 213))
    for a in xs:
        t = bot(a) + H(a) * .50; b = bot(a) + H(a); d.P([(a - 2.3, t), (a + 2.3, t), (a + 2.3, b - 3), (a + 1.4, b), (a - 1.4, b), (a - 2.3, b - 3)], F0); d.P([(a + 1.1, t), (a + 2.3, t), (a + 2.3, b - 3), (a + 1.4, b), (a + 1.1, b)], F2); d.P([(a - 1.4, b), (a + 1.4, b), (a + 1.4, b + .9), (a - 1.4, b + .9)], SHD)
    q = d.out(2.4); y, x = np.mgrid[0:Hh, 0:W].astype(np.float32); q[..., 3] *= np.clip(bot(x) + H(x) + 1 - y, 0, 1); q[..., :3] *= (1 - .22 * np.exp(-np.clip(y - bot(x), 0, None) / 2.5))[..., None]
    ring = np.clip(disc(1016, 506, 25.5) + disc(1244, 491, 28.5), 0, 1); q[..., 3] *= 1 - ring; return over(o, q)

def balcony(o):
    """door under the clock and the small balcony, built from our own window, balustrade and consoles"""
    s = o.copy(); hom = lambda a, b: cv2.getPerspectiveTransform(np.float32(a), np.float32(b))
    dr = [(1117, 386), (1144, 384.5), (1144, 432), (1117, 434)]; fr = poly([(1114, 383), (1147, 381), (1147, 434), (1114, 436)], .3); o[..., :3] = mix(o[..., :3], F1, fr); w = cv2.warpPerspective(s[..., :3], hom([(1099, 583), (1150, 582), (1150, 650), (1099, 652)], dr), (W, Hh), flags=cv2.INTER_AREA); o[..., :3] = mix(o[..., :3], w, poly(dr, .3))
    q = [(1050, 657), (1180, 652.5), (1180, 696), (1050, 698)]; D = [(1080, 424), (1183, 416.5), (1183, 449), (1080, 456)]; m = np.zeros_like(o); r = cv2.warpPerspective(s[..., :3], hom(q, D), (W, Hh), flags=cv2.INTER_AREA); m[..., :3] = np.clip((lum(r) * .5 + r * .5) * 1.08, 0, 246); m[..., 3] = 255 * poly(D, .3)
    c = Draw(1070, 410, 125, 85)
    for a in (1096, 1132, 1167):
        t = 456 - (a - 1080) * .068; c.P([(a - 6, t), (a + 6, t), (a + 6, t + 7), (a + 4.6, t + 12), (a + 4, t + 18), (a - 3, t + 18.6), (a - 4.4, t + 13), (a - 6, t + 8)], F1); c.P([(a + 3, t), (a + 6, t), (a + 6, t + 7), (a + 4.6, t + 12), (a + 4, t + 18), (a + 2, t + 18.2), (a + 2.6, t + 9)], SHD); c.P([(a - 3, t + 18.6), (a + 4, t + 18), (a + 3, t + 20), (a - 2, t + 20.5)], SHD)
    f = lambda a, b: b - (a - 1080) * .07
    c.P([(1186, f(1186, 423)), (1191, f(1191, 426)), (1191, f(1191, 455)), (1183, f(1183, 456))], F2)
    for h0, h1, ov, col in ((454, 457.5, 2.5, F0), (457.5, 460, 1, F2), (460, 461.2, .5, SHD)): a, b = 1080 - ov, 1187 + ov; c.P([(a, f(a, h0)), (b, f(b, h0)), (b, f(b, h1)), (a, f(a, h1))], col)
    sh = cv2.GaussianBlur(poly([(1088, 458), (1186, 451), (1186, 468), (1094, 474)], 0), (0, 0), 2.5) * .24; o[..., :3] *= (1 - sh)[..., None]; cap = Draw(1070, 405, 125, 30); a, b = 1077.5, 1189; cap.P([(a, f(a, 421.5)), (b, f(b, 421.5)), (b, f(b, 424.8)), (a, f(a, 424.8))], F0); cap.P([(a, f(a, 424.8)), (b, f(b, 424.8)), (b, f(b, 426)), (a, f(a, 426))], SHD)
    return over(over(over(o, c.out(2)), m), cap.out(1.5))

GROUND = [(0, 842), (120, 838), (228, 834.5), (440, 831), (520, 826), (672, 822.5), (808, 819), (860, 815), (922, 812.5), (922.01, 841), (990, 841), (1045, 843), (1100, 845), (1160, 847.5), (1212, 849), (1278, 851.5), (1350, 853.5), (1375, 852), (1480, 842.5), (1555, 836.5), (1592, 834.5), (1672, 832)]
def base(x): return np.interp(x, [q[0] for q in GROUND], [q[1] for q in GROUND])
def ownership(o):
    """1 far, 2 hall and frontage, 3 square with lamp and guard (before the frame shift)"""
    y, x = np.mgrid[0:Hh, 0:W].astype(np.float32); l = lum(o[..., :3])[..., 0]; near = (y >= base(x)).astype(np.float32)
    post = poly([(454, 440), (466, 440), (469, 460), (469.5, 508), (472.5, 517), (467.6, 530), (468.6, 740), (474, 755), (475, 780), (470, 792), (482, 802), (480, 818), (484, 878), (489, 885), (489, 909), (436, 909), (436, 885), (441, 878), (446, 818), (442, 802), (454, 792), (448, 780), (450, 755), (455.5, 740), (457, 530), (449, 517), (454, 508)], 0) > .5
    post &= ndi.binary_closing(np.pad(l, 0) < 104, np.ones((3, 3)))
    lamp = poly([(365, 318), (440, 318), (440, 445), (475, 445), (475, 340), (550, 340), (550, 480), (525, 495), (480, 512), (440, 512), (395, 480), (370, 440)], 0) > .5
    guard = np.zeros((Hh, W), bool)
    for q, w in (([(697.5, 776), (700, 795), (700, 845)], 2.2), ([(704, 780), (705, 845)], 2), ([(713.6, 776), (713.6, 845)], 2), ([(724.7, 776), (724.7, 845)], 3.6), ([(735, 776), (735, 845)], 2), ([(742.5, 776), (743, 795), (743, 845)], 2.2), ([(751.5, 776), (749, 795), (749, 845)], 2.2), ([(698, 789.5), (751, 789.5)], 2), ([(698, 795), (751, 795)], 1.6)):
        for a, b in zip(q, q[1:]):
            n = np.array([b[1] - a[1], a[0] - b[0]], float); n *= w / np.hypot(*n); guard |= poly([(a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), (b[0] - n[0], b[1] - n[1]), (a[0] - n[0], a[1] - n[1])], 0) > .45
    guard &= (l < 100) | (np.abs(x - 724.7) < 3.4)
    far = poly([(810, 600), (812, 652), (808.5, 670), (809, 820), (922, 813), (922, 842), (924, 842), (924, 765), (931, 762), (931, 730), (927, 722), (923, 706), (920, 702), (919.5, 667), (914, 664), (914, 600)], 0) > .5; far |= poly([(1547, 480), (1549, 535), (1572, 552), (1598, 577), (1598, 583), (1593, 590), (1592, 750), (1595, 762), (1594, 835), (1672, 835), (1672, 480)], 0) > .5
    return np.where((near > 0) | post | lamp | guard, 3, np.where(far, 1, 2))

def build():
    o = matte(); o[545:566, 612:640, 3] = np.where(np.mgrid[545:566, 612:640][0] < 552 + (np.mgrid[545:566, 612:640][1] - 612) * .28 + 11, 0, o[545:566, 612:640, 3])
    o[636:645, 812:822, 3] = 0; o = tone(o); own = ownership(o); o = chimneys(o); o = bellcote(o); o = shoulders(o); o = frieze(o); o = balcony(o); al = o[..., 3] / 255; al = np.where(al < .06, 0, np.where(al > .97, 1, al)); al[own == 3] = np.where(al[own == 3] > 0, al[own == 3], 0)
    lab, n = ndi.label(al > 0, np.ones((3, 3))); sz = ndi.sum(al > 0, lab, range(1, n + 1)); al[(lab > 0) & (lab != int(np.argmax(sz)) + 1)] = 0; m = np.dstack([o[..., :3], al * 255]); m[al == 0] = 0; own = np.where(al > 0, own, 0)
    r = np.zeros_like(m); r[DY:] = m[:-DY]; w = np.zeros_like(own); w[DY:] = own[:-DY]; return r.round().clip(0, 255).astype(np.uint8), w

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True)
    m, own = build(); Image.fromarray(m).save(q.out / 'master.png', optimize=True); a = m[..., 3]
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png')
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
