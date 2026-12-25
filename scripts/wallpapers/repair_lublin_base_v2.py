#!/usr/bin/env python3
"""Lublin, Brama Krakowska BASE V2: local repair of our own master (alpha-repair V2). No generation, no photo pixels.

1. Gate as in reality: brown copper helmet, full gilded finial, white square storey with tiled skirts and the clock balcony between
   the brick shaft and the octagon, four shaft windows, even brick without pale patches, round passage arch.
2. Full silhouette with a top margin: scene at 0.88, two more bays of the left tenement, paving stretched to the frame edge.
3. True alpha, clean edges, new hard ownership: Trinitarian Tower with the far street and passage view / gate with houses / square.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/lublin-brama-krakowska-alpha-repair-20261212/repaired-master-v2.png'
W, Hh = 1672, 941
LUM = np.array([.299, .587, .114], np.float32)
PL, PT = 330, 140                 # padding of the working canvas (left, top)
S, OX, OY = .88, 201., 110.       # working -> frame: x' = S*x + OX, y' = S*y + OY in source coordinates
SH = (Hh + PT, W + PL)

def poly(p, f=.6, sh=None, off=True):
    """anti-aliased polygon mask in source coordinates"""
    sh = sh or SH; k = 4; dx, dy = (PL, PT) if off else (0, 0)
    x0 = max(int(min(q[0] for q in p) + dx) - 4, 0); y0 = max(int(min(q[1] for q in p) + dy) - 4, 0)
    x1 = min(int(max(q[0] for q in p) + dx) + 5, sh[1]); y1 = min(int(max(q[1] for q in p) + dy) + 5, sh[0])
    im = Image.new('L', ((x1 - x0) * k, (y1 - y0) * k)); ImageDraw.Draw(im).polygon([((x + dx - x0) * k, (y + dy - y0) * k) for x, y in p], fill=255)
    m = np.zeros(sh, np.float32); m[y0:y1, x0:x1] = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), f) if f else m
def mix(o, c, m): return o * (1 - m[..., None]) + np.asarray(c, np.float32) * m[..., None]
def lum(o): return (o @ LUM)[..., None]
def over(d, s):
    a = s[..., 3:] / 255; b = d[..., 3:] / 255; oa = a + b * (1 - a)
    return np.dstack([(s[..., :3] * a + d[..., :3] * b * (1 - a)) / np.maximum(oa, 1e-4), oa * 255])
def warp(rgba, M, size):
    p = rgba.astype(np.float32).copy(); p[..., :3] *= p[..., 3:] / 255
    o = cv2.warpAffine(p, np.float32(M), size, flags=cv2.INTER_CUBIC); a = np.clip(o[..., 3:], 0, 255)
    return np.dstack([np.clip(o[..., :3] / np.maximum(a / 255, 1e-3), 0, 255), a])

def load():
    a = np.array(Image.open(SRC).convert('RGBA')).astype(np.float32); al = a[..., 3] / 255
    al = np.where(al < .08, 0, np.where(al > .94, 1, al)); lab, n = ndi.label(al > 0, np.ones((3, 3))); sz = ndi.sum(al > 0, lab, range(1, n + 1))
    al[(lab > 0) & (lab != int(np.argmax(sz)) + 1)] = 0
    i = ndi.distance_transform_edt(al < 1, return_distances=False, return_indices=True); e = al < 1; c = a[..., :3]; c[e] = np.where((al[e] > 0)[:, None], .4 * c[e], 0) + c[i[0], i[1]][e] * np.where(al[e] > 0, .6, 1)[:, None]
    o = np.zeros(SH + (4,), np.float32); o[PT:, PL:, :3] = c; o[PT:, PL:, 3] = al * 255
    return o

def clone(o, m, box, ban, ring=5, step=3, soft=1.0):
    """each masked patch takes the best matching clean piece of the same wall"""
    x0, y0, x1, y1 = box[0] + PL, box[1] + PT, box[2] + PL, box[3] + PT; lab, n = ndi.label(cv2.dilate(m, np.ones((9, 9), np.uint8))); src = o[..., :3].copy()
    for k, sl in enumerate(ndi.find_objects(lab), 1):
        ys, xs = sl; y, x = ys.start - ring, xs.start - ring; h, w = ys.stop - ys.start + 2 * ring, xs.stop - xs.start + 2 * ring
        mk = (lab[y:y+h, x:x+w] == k).astype(np.uint8); r = (cv2.dilate(mk, np.ones((2*ring+1,)*2, np.uint8)) > 0) & (mk == 0); best = (1e18, None); t = cv2.GaussianBlur(src[y:y+h, x:x+w], (0, 0), 1)
        for yy in range(y0, y1 - h, step):
            for xx in range(x0, x1 - w, step):
                if ban[yy:yy+h, xx:xx+w][mk > 0].any(): continue
                d = ((cv2.GaussianBlur(src[yy:yy+h, xx:xx+w], (0, 0), 1) - t)[r] ** 2).mean() + .02 * abs(yy - y)
                if d < best[0]: best = (d, (yy, xx))
        if best[1] is None: raise RuntimeError(f'no clean wall for patch {k} {w}x{h}')
        yy, xx = best[1]; f = cv2.GaussianBlur(cv2.dilate(mk, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), soft)
        o[y:y+h, x:x+w, :3] = mix(o[y:y+h, x:x+w, :3], src[yy:yy+h, xx:xx+w], f)
    return o

def shaft(o):
    """front of the brick shaft: pale stone patches, slits and the single upper window out; four windows in a 2 x 2 grid"""
    box = (257, 326, 496, 494); wall = poly([(256, 326), (496, 354), (496, 520), (256, 500)], 0) > .5
    s = cv2.GaussianBlur(o[..., :3], (0, 0), .8); pale = ((s.min(-1) > 118) & (s[..., 0] - s[..., 2] < 88) & wall).astype(np.uint8); pale = cv2.morphologyEx(pale, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    win = [(317.5, 455), (434.5, 465)]; keep = np.zeros(SH, np.uint8)
    for x, y in win: keep |= (poly([(x-11, y-20), (x+11, y-20), (x+11, y+18), (x-11, y+18)], 0) > .5).astype(np.uint8)
    old = np.zeros(SH, np.uint8)
    for p in ([(358, 344), (394, 344), (394, 400), (358, 400)], [(296, 338), (306, 338), (306, 374), (296, 374)], [(450, 356), (461, 356), (461, 396), (450, 396)]): old |= (poly(p, 0) > .5).astype(np.uint8)
    m = ((pale | old) & (1 - keep)).astype(np.uint8); turrets = (poly([(200, 484), (348, 484), (348, 520), (200, 520)], 0) + poly([(415, 494), (480, 494), (480, 540), (415, 540)], 0) > .5).astype(np.uint8)
    ban = cv2.dilate(m | keep, np.ones((3, 3), np.uint8)) | turrets | (1 - wall.astype(np.uint8)); m &= 1 - turrets
    # large patches cut into courses, so that a clean piece of wall is always long enough
    yy, xx = np.mgrid[0:SH[0], 0:SH[1]]
    for q in range(4):
        cell = (((yy // 22) % 2) * 2 + (xx // 30) % 2 == q); mm = (m > 0) & cell
        if mm.any(): o = clone(o, cv2.erode(mm.astype(np.uint8), np.ones((1, 1))), box, ban, ring=4)
    for (x, y), (X, Y) in zip(win, [(317.5, 379), (434.5, 393)]):
        dx, dy = int(round(X - x)), int(round(Y - y)); b = o[int(y)-24+PT:int(y)+22+PT, int(x)-16+PL:int(x)+16+PL, :3].copy(); k = np.zeros(b.shape[:2], np.float32); k[4:-4, 4:-4] = 1; k = cv2.GaussianBlur(k, (0, 0), 1.2)
        t = o[int(y)-24+PT+dy:int(y)+22+PT+dy, int(x)-16+PL+dx:int(x)+16+PL+dx, :3]; t[:] = mix(t, b, k)
    return o

def arch(o):
    """pointed passage arch -> round"""
    y, x = np.mgrid[0:SH[0], 0:SH[1]].astype(np.float32); u = x - PL - 463; v = y - PT
    b = np.clip((v - 690) / 26, 0, 1) * np.clip((775 - v) / 48, 0, 1); b = b * b * (3 - 2 * b)
    d = (8 * np.exp(-(u / 25) ** 2) - 3.5 * np.exp(-((np.abs(u) - 42) / 16) ** 2)) * b
    m = cv2.remap(o, x, y - d, cv2.INTER_CUBIC); r = poly([(385, 650), (545, 650), (545, 805), (385, 805)], 2); o[..., :3] = mix(o[..., :3], m[..., :3], r); return o

def tone(o):
    """masonry: from orange to the browner, greyer brick of the real gate; shaft greyer than the foregate"""
    c = o[..., :3]; g = poly([(196, 300), (506, 300), (506, 495), (626, 495), (628, 660), (672, 868), (600, 868), (372, 872), (232, 872), (232, 486), (196, 480)], .8)
    r = c[..., 0] / (cv2.GaussianBlur(c, (0, 0), .8)[..., 2] + 4); b = np.clip((r - 1.25) / .35, 0, 1) * g; b *= 1 - poly([(436, 584), (472, 584), (472, 655), (436, 655)], .8)
    sh = poly([(196, 300), (504, 300), (504, 540), (480, 528), (418, 528), (344, 522), (344, 484), (236, 484), (236, 470), (196, 470)], 1.0) * (1 - poly([(236, 486), (345, 486), (345, 540), (236, 540)], 1) * 1) * (1 - poly([(418, 494), (482, 494), (482, 560), (418, 560)], 1))
    b *= 1 - poly([(180, 250), (520, 250), (520, 341), (503, 339.5), (251.7, 304), (194, 362), (180, 362)], .4); l = lum(c); k = (.76 - .20 * sh)[..., None]; t = l + (c - l) * k; t *= np.array([.985, .965, 1.0], np.float32); t *= (1 - .02 * sh)[..., None]
    o[..., :3] = c * (1 - b[..., None]) + t * b[..., None]; return o

def plaster(o):
    p = o[PT+212:PT+300, PL+314:PL+335, :3]; d = np.clip(p - cv2.GaussianBlur(p, (0, 0), 9), -5, 4); d = np.concatenate([d, d[:, ::-1]], 1); d = np.concatenate([d, d[::-1]], 0)
    return np.tile(d, (SH[0] // d.shape[0] + 1, SH[1] // d.shape[1] + 1, 1))[:SH[0], :SH[1]]
def quad(o, src, s, d, f, m):
    H = cv2.getPerspectiveTransform(np.float32(s) + np.float32([PL, PT]), np.float32(d) + np.float32([PL, PT])); return mix(o, np.clip(cv2.warpPerspective(src, H, (SH[1], SH[0]), flags=cv2.INTER_AREA) * np.asarray(f, np.float32), 0, 255), m)

def finial():
    """rod, ball and the gilded openwork ornament, drawn 12 x and reduced"""
    k = 12; w, h = 40, 100; im = Image.new('RGBA', (w * k, h * k)); d = ImageDraw.Draw(im); c = 20
    E = lambda x, y, a, b, col: d.ellipse([(x-a)*k, (y-b)*k, (x+a)*k, (y+b)*k], fill=col); P = lambda p, col: d.polygon([(x*k, y*k) for x, y in p], fill=col)
    dk, md, hi, br = (112, 78, 30, 255), (176, 130, 56, 255), (226, 188, 104, 255), (70, 52, 46, 255)
    P([(c-1.5, 97), (c-.9, 62), (c+.9, 62), (c+1.5, 97)], br); E(c, 62, 3.6, 3.6, dk); E(c-.3, 61.7, 3.1, 3.1, md); E(c-1, 60.8, 1.3, 1.3, hi)
    P([(c-.8, 60), (c-.8, 14), (c+.8, 14), (c+.8, 60)], dk)
    for s in (-1, 1):                                   # leaves and scrolls round the oval
        for y, a, b in ((52, 6.2, 2.6), (45.5, 8.0, 3.0), (37, 8.6, 2.8), (29.5, 6.8, 2.6), (23.5, 4.2, 2.2)):
            P([(c, y+b*.8), (c+s*a*.6, y+b*.7), (c+s*a, y-b*1.3), (c+s*a*.5, y-b*.5), (c, y-b*.6)], md if s < 0 else dk)
            E(c+s*a*.78, y-b*.45, 1.1, 1.1, hi if s < 0 else md)
    E(c, 39, 5.0, 8.2, dk); E(c-.3, 38.8, 4.3, 7.4, md); E(c-.2, 39, 2.7, 5.3, (128, 92, 40, 255)); E(c-.9, 36.6, 1.1, 2.3, hi)
    P([(c-3.2, 25), (c-3.8, 19.5), (c-1.6, 21.6), (c, 18), (c+1.6, 21.6), (c+3.8, 19.5), (c+3.2, 25)], hi)
    P([(c-.75, 19), (c-.75, 8), (c+.75, 8), (c+.75, 19)], md); P([(c-3, 13.4), (c-3, 11.9), (c+3, 11.9), (c+3, 13.4)], md)
    a = np.asarray(im, np.float32); q = a.copy(); q[..., :3] *= q[..., 3:] / 255; q = q.reshape(h, k, w, k, 4).mean((1, 3)); q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-3); return q

def tower(o):
    """cap (octagon with helmet) lifted on a white square storey with a balcony"""
    c = o[..., :3]; dome = poly([(180, -PT), (520, -PT), (520, 226), (454, 220), (412, 193), (336, 184.5), (261, 194), (232, 225), (180, 226)], .5)
    l = lum(c); green = np.clip((np.maximum(c[..., 1], c[..., 2]) - c[..., 0] + 14) / 14, 0, 1) * dome; br = l * np.array([1.03, .80, .715], np.float32) * .90 + np.array([7, 3, 2], np.float32); o[..., :3] = mix(c, br, green)
    o[:PT+27, :, 3] = 0; tip = poly([(344.6-9, -PT), (344.6+9, -PT), (344.6+9, 38), (344.6-9, 38)], 0); o[..., 3] *= 1 - tip
    cut = poly([(180, -PT), (520, -PT), (520, 343), (497, 352.6), (254, 322.6), (201, 373.5), (180, 373.5)], .4); cap = o.copy(); cap[..., 3] *= cut
    f = finial(); y0, x0 = PT + 31 - 62, PL + 345 - 20; F = np.zeros_like(o); F[y0:y0+100, x0:x0+40] = f; F[PT+58:, :, 3] = 0; cap = over(F, cap)
    k = .955; M = [[k, 0, PL + 257 - k*(PL+254)], [0, k, PT + 243 - k*(PT+322.5)]]; cap = warp(cap, M, (SH[1], SH[0]))
    lo = o.copy(); lo[..., 3] *= 1 - poly([(180, -PT), (520, -PT), (520, 337), (503, 339.2), (251.7, 304), (194, 362), (180, 362)], .4); base = o[..., :3].copy()
    st = np.zeros_like(o); tex = plaster(o); front = np.array([227, 214, 203], np.float32) + tex; left = np.array([196, 184, 176], np.float32) + tex * .8
    Fq = [(259, 238), (489, 272), (489, 326), (259, 294)]; Lq = [(259, 236), (205, 290), (205, 349), (259, 294)]; mF, mL = poly(Fq, .3), poly(Lq, .3)
    y, x = np.mgrid[0:SH[0], 0:SH[1]].astype(np.float32); x -= PL; y -= PT
    top = np.where(x > 259, 243 + (x-259)*.127, 243 + (259-x)*1.06); shd = 1 - .34*np.exp(-np.clip(y-top, 0, None)/3.2); bot = np.where(x > 259, 291 + (x-259)*.139, 291 + (259-x)*1.02); shd *= 1 - .10*np.exp(-np.clip(bot-y, 0, None)/4)
    st[..., :3] = mix(front, left, (x < 259).astype(np.float32)) * shd[..., None]; st[..., 3] = np.clip(mF + mL, 0, 1) * 255
    # tiled skirt: own roof tiles
    sk = np.zeros_like(o); q = base.copy(); sq = [(1000, 562), (1120, 549), (1120, 586), (1000, 600)]
    A, B, C, D = (251, 305), (503.5, 340), (489, 322), (259, 290.5); G, E = (205, 345.5), (193.5, 363)
    sk[..., :3] = quad(sk[..., :3], q, [(880, 577), (1140, 548), (1140, 586), (880, 609)], [D, C, B, A], (.80, .80, .82), poly([D, C, B, A], 0) > 0)
    sk[..., :3] = quad(sk[..., :3], q, [(1040, 560), (1100, 553), (1100, 588), (1040, 595)], [G, D, A, E], (.66, .60, .62), (poly([G, D, A, E], 0) > 0) & (x < 257)); sk[..., 3] = np.clip(poly([D, C, B, A], .3) + poly([G, D, A, E], .3), 0, 1) * 255
    e = poly([(193.5, 361.5), (251.5, 303.5), (503.5, 338.6), (503.5, 340.6), (251.5, 305.6), (194, 364)], .35); sk[..., :3] = mix(sk[..., :3], (92, 66, 58), e * .7); sk[..., 3] = np.maximum(sk[..., 3], e * 255)
    out = over(over(over(lo, st), sk), cap)
    # clock bay runs down to the balcony without the upper cornice
    c = out[..., :3]; X0, X1 = 338.5, 407.5; bay = poly([(X0, 228), (396, 228), (404, 240), (X1, 243), (X1, 312), (X0, 303)], .3); cb = np.array([232, 218, 206], np.float32) + tex; c[:] = mix(c, cb, bay * np.clip((y - 229) / 9, 0, 1))
    for xx, s in ((X0, .80), (X1, .86)): e = poly([(xx-.6, 243), (xx+.6, 243), (xx+.6, 310), (xx-.6, 302)], .3); c[:] = mix(c, c * s, e)
    # door: own window glass and frame, seen behind the railing
    dr = [(361.5, 273), (385, 276.2), (385, 316), (361.5, 312)]; w = base; c[:] = mix(c, (176, 165, 157), poly([(359.3, 270.5), (387.2, 274.3), (387.2, 316), (359.3, 312)], .35)); c[:] = quad(c, w, [(1255, 632), (1286, 632), (1286, 700), (1255, 700)], dr, (.86, .86, .86), poly(dr, .3))
    # slab, consoles, iron railing (10 x supersampled)
    k = 10; bx, by = 325, 280; im = Image.new('RGBA', (96*k, 70*k)); d = ImageDraw.Draw(im); T = lambda p: [((a-bx)*k, (b-by)*k) for a, b in p]; sl = lambda a: (a - 373) * .125
    for xx in (343, 373, 402): d.polygon(T([(xx-3, 324+sl(xx)), (xx+3, 324.8+sl(xx)), (xx+2.4, 331+sl(xx)), (xx-1.6, 335+sl(xx)), (xx-3, 334+sl(xx))]), fill=(168, 156, 146, 255)); d.polygon(T([(xx+1.6, 324.6+sl(xx)), (xx+3, 324.8+sl(xx)), (xx+2.4, 331+sl(xx)), (xx+.8, 333+sl(xx))]), fill=(120, 108, 101, 255))
    a, b = 335, 411; d.polygon(T([(a, 319+sl(a)), (b, 319+sl(b)), (b, 325+sl(b)), (a, 325+sl(a))]), fill=(196, 186, 177, 255)); d.polygon(T([(a, 319+sl(a)), (b, 319+sl(b)), (b, 320.4+sl(b)), (a, 320.4+sl(a))]), fill=(222, 213, 204, 255)); d.polygon(T([(a, 323.8+sl(a)), (b, 323.8+sl(b)), (b, 325.2+sl(b)), (a, 325.2+sl(a))]), fill=(126, 116, 110, 255))
    ir = (52, 50, 50, 255); a, b = 336.5, 409.5
    for h_, t in ((293, 1.5), (296.8, .8), (316.6, 1.0)): d.polygon(T([(a, h_+sl(a)), (b, h_+sl(b)), (b, h_+t+sl(b)), (a, h_+t+sl(a))]), fill=ir)
    for xx in np.linspace(a, b, 19): d.polygon(T([(xx-.33, 293+sl(xx)), (xx+.33, 293+sl(xx)), (xx+.33, 319+sl(xx)), (xx-.33, 319+sl(xx))]), fill=ir)
    for xx in (a, 361, 385, b): d.polygon(T([(xx-.75, 292+sl(xx)), (xx+.75, 292+sl(xx)), (xx+.75, 319+sl(xx)), (xx-.75, 319+sl(xx))]), fill=ir)
    q = np.asarray(im, np.float32).copy(); q[..., :3] *= q[..., 3:] / 255; q = q.reshape(70, k, 96, k, 4).mean((1, 3)); q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-3); R = np.zeros_like(out); R[PT+by:PT+by+70, PL+bx:PL+bx+96] = q
    # soft contact shade of the slab on the brick
    c = out[..., :3]; c[:] = c * (1 - .30 * cv2.GaussianBlur(poly([(337, 322), (412, 331), (412, 343), (339, 334)], 0), (0, 0), 3))[..., None]; return over(out, R)

BASE_LINE = [(-PL, 886.5), (0, 875), (70, 873), (170, 871), (232, 870), (258, 870), (266, 874.6), (373, 872), (376, 870), (400, 869), (400.01, 848), (446, 848), (446.01, 856.5), (480, 857.5), (500, 862), (523, 867.5), (560, 867), (562, 868.5), (604, 870), (674, 867.5),
             (674.01, 862), (740, 862.5), (840, 865.5), (1000, 867.5), (1166, 869.5), (1320, 873), (1440, 876.6), (1560, 873), (1570, 872), (1600, 866), (1624, 859.5), (1641, 849), (1672, 843.5)]
BOLLARDS = [(739, 754.5, 836.5, 736, 757.5, 874.5), (825, 841, 837, 821.5, 843.5, 877.5), (936, 953.5, 837.5, 933, 956, 880), (1052, 1070, 837.5, 1048.5, 1073.5, 882.5), (1179.5, 1200, 837, 1176.5, 1202.5, 885), (1306, 1326, 838.5, 1302.5, 1329.5, 887.5), (1466, 1486, 840, 1462.5, 1490.5, 892.5)]
CHAINS = [((753, 847), (788, 865), (825, 847)), ((840, 847), (892, 869), (937, 848)), ((951, 848), (1003, 870), (1053, 848)), ((1067, 848), (1121, 871), (1180, 848)), ((1197, 848), (1255, 868.5), (1307, 849)), ((1324, 850), (1395, 877.5), (1467, 850))]
def base(x): return np.interp(x, [q[0] for q in BASE_LINE], [q[1] for q in BASE_LINE])
def chain_mask(o, c, bw=5.5):
    (x0, y0), (x1, y1), (x2, y2) = c; y, x = np.mgrid[0:SH[0], 0:SH[1]].astype(np.float32); x -= PL; y -= PT
    yc = np.where(x < x1, y1 - (y1-y0) * (np.abs(x-x1) / (x1-x0)) ** 1.75, y1 - (y1-y2) * (np.abs(x-x1) / (x2-x1)) ** 1.75)
    d = np.clip((np.median([cv2.GaussianBlur(lum(o[..., :3])[..., 0], (0, 0), 7)] * 1, 0) - lum(o[..., :3])[..., 0] - 14) / 26, 0, 1)
    return d * (np.abs(y - yc) < bw) * (x >= x0 - 1) * (x <= x2 + 1)

def chain_fix(o):
    """the fourth chain stopped at the drainpipe: its end is continued to the bollard with links of the third one"""
    m = chain_mask(o, CHAINS[2], 4.5); y, x = np.mgrid[0:SH[0], 0:SH[1]]; m = m * ((x - PL) >= 1039); m = cv2.GaussianBlur(np.clip(m * 1.6, 0, 1).astype(np.float32), (0, 0), .4)
    d = 125; M = np.roll(m, d, 1); o[..., :3] = mix(o[..., :3], np.roll(o[..., :3], d, 1), M); return o

def left_side(o):
    """tenement continued by whole bays of the same facade, paving by whole panels of the same perspective grid"""
    y, x = np.mgrid[0:SH[0], 0:SH[1]].astype(np.float32); X = x - PL; Y = y - PT; c = .00025; P = 100.; src = o.copy(); src[:, PL-8:PL] = src[:, PL:PL+1]; src[PT+938:, :] = src[PT+937:PT+938, :]
    # version of the bay without a chimney
    nc = src.copy(); q = slice(PT + 395, PT + 462); nc[q, PL+54:PL+106] = src[PT+395-5:PT+462-5, PL+2:PL+54]
    def bay(n, s):
        sy = (Y + P*n*(.062 + 472*c)) / (1 + P*n*c); return cv2.remap(s, X + P*n + PL, sy + PT, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    out = src.copy()
    for n in (1, 2, 3, 4):
        m = np.clip((-(n-1)*P + 3 - X) / 6, 0, 1) * (X > -n*P - 4); out = out * (1 - m[..., None]) + bay(n, src if n % 2 == 0 else nc) * m[..., None]
    out[..., 3] = np.clip(out[..., 3], 0, 255); k = 310 / 119.; per = np.maximum(k * (Y - 822), 40); g = np.clip(Y - base(X) + .5, 0, 1) * (X < 6)
    gs = src.copy(); h0 = PT + 876
    for xx in range(0, 420):                                    # shade and wall above the ground line do not leak into the copy
        b = int(base(xx) + 3) + PT; gs[b-14:b, PL+xx, :3] = gs[b:b+14, PL+xx, :3][::-1]
    gr = src.copy()
    for n in (1, 2, 3):
        f = np.clip((-(n-1)*per + 4 - X) / 8, 0, 1) * (X > -n*per - 5); r = cv2.remap(gs, X + n*per + PL, np.minimum(Y, 937) + PT, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); gr = gr * (1 - f[..., None]) + r * f[..., None]
    gr[..., 3] = 255; con = 1 - .22 * np.exp(-np.clip(Y - base(X), 0, None) / 2.5) * (X < 0); gr[..., :3] *= con[..., None]
    return out * (1 - g[..., None]) + gr * g[..., None]

def ownership(o):
    """soft class masks in working coordinates: 1 far, 2 gate and houses, 3 square with bollards"""
    y, x = np.mgrid[0:SH[0], 0:SH[1]].astype(np.float32); X = x - PL; Y = y - PT
    near = np.clip(Y - base(X) + .5, 0, 1)
    for a, b, t, c, d, e in BOLLARDS: near = np.maximum(near, poly([(a, t+5), (a+3, t+1), ((a+b)/2, t-.5), (b-3, t+1), (b, t+5), (b-.5, t+9.5), (d, e), (c, e), (a+.5, t+9.5)], .3))
    for c in CHAINS: near = np.maximum(near, cv2.GaussianBlur((chain_mask(o, c) > .25).astype(np.float32), (0, 0), .7) * 1.5)
    far = poly([(818, 360), (930, 360), (930, 540), (918, 534), (896, 536), (893, 530), (865, 529), (858, 541), (840, 556), (818, 560)], 0)          # Trinitarian Tower
    far = np.maximum(far, poly([(1634, 640), (1632, 676), (1624, 684), (1624.5, 770), (1625, 860), (1674, 860), (1674, 640)], 0))
    rear = np.asarray(Image.open(REPO / 'assets/wallpapers/fixtures/lublin-brama-krakowska-recovery/portal-rear-mask.png').convert('L'), np.float32) / 255; far[PT:, PL:] = np.maximum(far[PT:, PL:], rear)
    return far * (1 - np.clip(near, 0, 1)), np.clip(near, 0, 1)

def build():
    """RGBA master and the hard ownership map: 1 far, 2 gate with houses, 3 square"""
    o = load(); o = chain_fix(o); o = arch(o); o = shaft(o); o = tone(o); o = tower(o); o = left_side(o); o = np.clip(o, 0, 255); far, near = ownership(o)
    y, x = np.mgrid[0:Hh, 0:W].astype(np.float32); sy = np.where(y > 900, (900-OY)/S + (y-900) * (937.5 - (900-OY)/S) / 40., (y - OY) / S); mx, my = (x - OX) / S + PL, (sy + PT).astype(np.float32); mx = np.minimum(mx.astype(np.float32), SH[1] - 1.)
    p = o.copy(); p[..., :3] *= p[..., 3:] / 255; f = cv2.remap(p, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); al = np.clip(f[..., 3], 0, 255) / 255; rgb = np.clip(f[..., :3] / np.maximum(al, 1e-3)[..., None], 0, 255)
    al = np.where(al < .06, 0, np.where(al > .97, 1, al)); lab, n = ndi.label(al > 0, np.ones((3, 3))); sz = ndi.sum(al > 0, lab, range(1, n + 1)); al[(lab > 0) & (lab != int(np.argmax(sz)) + 1)] = 0
    F, N = (cv2.remap(q.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for q in (far, near)); own = np.where(N > .5, 3, np.where(F > .5, 1, 2)); own[al == 0] = 0
    m = np.dstack([rgb, al * 255]); m[al == 0] = 0; return m.round().clip(0, 255).astype(np.uint8), own

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True)
    m, own = build(); Image.fromarray(m).save(q.out / 'master.png', optimize=True); a = m[..., 3]
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png')
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
