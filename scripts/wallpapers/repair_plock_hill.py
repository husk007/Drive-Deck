#!/usr/bin/env python3
"""Plock, Tumskie Hill: the buildings on the crest for BASE V2, put together from our own masters.

The generated master of 2026-12-06 had a generic church with a nave towards the river. The real skyline (looked at only, "Plock4(js).jpg", Wikimedia Commons; its licence page could not be
opened in this run, so no pixel of it is used) is: Clock Tower with a bulbous helm, corner turrets and a stepped annex, cathedral dome and two octagonal towers with copper spires, long
castle wing with a white gable, octagonal Noble Tower with a tiled roof. Coordinates below were read on the 1920 px view of that photo.
Materials: bricks and roof tiles from our Olsztyn master, copper dome, spires and helm from our Plock master, lantern from our Kielce master.
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, lum, matte

REPO = Path(__file__).resolve().parents[2]
D = REPO / 'assets/wallpapers'
PLOCK = D / 'candidates/plock-wzgorze-tumskie-local-intake-358b477e3a4f58f6/master.png'
OLSZTYN, KIELCE = D / 'scenes/olsztyn-zamek/base_reference.png', D / 'scenes/kielce-palac-biskupow/base_reference.png'
S, OX, OY, K, HH = 1., -538., 512. - 744., 4, 620                     # photo -> frame, supersampling, height of the working strip
F = lambda x, y: (x * S + OX, y * S + OY)
rd = lambda p: np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)


class Strip:
    """Premultiplied canvas K times larger than the frame; every shape is given in photo coordinates."""
    def __init__(s): s.c = np.zeros((HH * K, W * K, 3), np.float32); s.a = np.zeros((HH * K, W * K), np.float32); s.log = {}

    def pts(s, p): return np.float32([F(*q) for q in p]) * K - .5

    def mask(s, p): m = np.zeros(s.a.shape, np.uint8); cv2.fillPoly(m, [np.round(s.pts(p) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255

    def lay(s, v, m): m3 = m[..., None]; s.c = s.c * (1 - m3) + v * m3; s.a = s.a * (1 - m) + m

    def fill(s, p, col, k=1.): x0, y0, x1, y1 = s.box(p); m = s.mask(p)[y0:y1, x0:x1] * k; m3 = m[..., None]; s.c[y0:y1, x0:x1] = s.c[y0:y1, x0:x1] * (1 - m3) + np.float32(col) * m3; s.a[y0:y1, x0:x1] = s.a[y0:y1, x0:x1] * (1 - m) + m

    def box(s, p, r=3): q = s.pts(p); x0, y0 = np.floor(q.min(0) - r).astype(int); x1, y1 = np.ceil(q.max(0) + r).astype(int); return max(x0, 0), max(y0, 0), min(x1, W * K), min(y1, HH * K)

    def tex(s, quad, t, shade=1., clip=None, tint=(1, 1, 1), px=1.):
        """Texture t (px of its pixels per frame pixel, mirrored when too small) set into a quad: top left, top right, bottom right, bottom left."""
        q = s.pts(quad); w = max(np.hypot(*(q[1] - q[0])), np.hypot(*(q[2] - q[3]))) / K; h = max(np.hypot(*(q[3] - q[0])), np.hypot(*(q[2] - q[1]))) / K; w, h = max(2, round(w * px)), max(2, round(h * px)); v = np.pad(t, ((0, max(0, h - t.shape[0])), (0, max(0, w - t.shape[1])), (0, 0)), mode='symmetric')[:h, :w]
        x0, y0, x1, y1 = s.box(quad); M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]) - .5, np.float32(q - [x0, y0])); o = cv2.warpPerspective(v, M, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 255); m = s.mask(clip or quad)[y0:y1, x0:x1][..., None]; g = shade if np.isscalar(shade) else shade(np.linspace(0, 1, x1 - x0, dtype=np.float32))[None, :, None]
        s.c[y0:y1, x0:x1] = s.c[y0:y1, x0:x1] * (1 - m) + (o * g * np.float32(tint)).clip(0, 250) * m; s.a[y0:y1, x0:x1] = s.a[y0:y1, x0:x1] * (1 - m[..., 0]) + m[..., 0]

    def shape(s, spr, rows, x, col=None):
        """Sprite reshaped row by row: rows = (photo y, half width, sprite row, sprite centre, sprite half width)."""
        r = np.float32(rows); y0, y1 = r[0, 0], r[-1, 0]; b = r[:, 1].max(); p = [(x - b, y0), (x + b, y0), (x + b, y1), (x - b, y1)]; X0, Y0, X1, Y1 = s.box(p, 1); yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32); py = ((yy + .5) / K - OY) / S; pxx = ((xx + .5) / K - OX) / S; f = lambda i: np.interp(py, r[:, 0], r[:, i]).astype(np.float32); hw = f(1); u = (pxx - x) / np.maximum(hw, .3)
        o = cv2.remap(spr, f(3) + u.clip(-1, 1) * f(4) * .97 - .5, f(2) - .5, cv2.INTER_CUBIC).clip(0, 255); m = np.clip((hw - np.abs(pxx - x)) * S * K + .5, 0, 1) * np.clip((py - y0) * S * K + .5, 0, 1) * np.clip((y1 - py) * S * K + .5, 0, 1); m = m[..., None]; o = o if col is None else col(o, u, py)
        s.c[Y0:Y1, X0:X1] = s.c[Y0:Y1, X0:X1] * (1 - m) + o * m; s.a[Y0:Y1, X0:X1] = s.a[Y0:Y1, X0:X1] * (1 - m[..., 0]) + m[..., 0]

    def line(s, p, w, col, k=1.): p = np.float32(p); d = np.diff(p, axis=0); [s.fill([tuple(p[i] + n), tuple(p[i + 1] + n), tuple(p[i + 1] - n), tuple(p[i] - n)], col, k) for i in range(len(d)) for n in [np.float32([-d[i][1], d[i][0]]) / max(np.hypot(*d[i]), 1e-3) * w / 2]]

    def arch(s, x0, y0, x1, y1, col, k=1., sk=0., name=None):
        """Round-headed opening; sk = rise of its foot across its width."""
        r = (x1 - x0) / 2; p = [(x0, y1)] + [((x0 + x1) / 2 - r * np.cos(t), y0 + r - r * np.sin(t) + sk * (.5 - .5 * np.cos(t))) for t in np.linspace(0, np.pi, 12)] + [(x1, y1 + sk)]; s.fill(p, col, k)
        if name: s.log[name] = [F(*q) for q in p]

    def out(s):
        c = s.c.reshape(HH, K, W, K, 3).mean((1, 3)); a = s.a.reshape(HH, K, W, K).mean((1, 3)); c = c / np.maximum(a, 1e-3)[..., None]; z = lambda v: np.concatenate([v, np.zeros((H - HH,) + v.shape[1:], np.float32)]); return z(c), z(a)


def sharp(v, k=.7, r=1.1): return (v + k * (v - cv2.GaussianBlur(v, (0, 0), r))).clip(0, 255)


def materials():
    o = rd(OLSZTYN)[..., :3]; even = lambda t: (t * (lum(t).mean() / np.maximum(lum(cv2.GaussianBlur(t, (0, 0), 14)), 1)) ** .7).clip(0, 255); small = lambda t, k: cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    y, x = np.mgrid[0:58, 0:500].astype(np.float32); b = cv2.remap(o, x + 672, y + np.interp(x + 672, [672, 770, 850, 1000, 1180], [566, 567, 578, 586, 594]).astype(np.float32), cv2.INTER_CUBIC); b = even(b); lo = cv2.GaussianBlur(b, (0, 0), 3); b = np.where(lum(b) < lum(lo) - 26, lo - 14, b); b = cv2.GaussianBlur(b, (0, 0), 14) * .15 + b * .85; brick = sharp(small(b, .62), .35); brick = brick.mean((0, 1)) * .25 + brick * .75
    y, x = np.mgrid[0:66, 0:112].astype(np.float32); t = cv2.remap(o, x + 676, y + 412 + x * .078, cv2.INTER_CUBIC); tile = sharp(small(even(t), .72), .5) * np.float32([.86, .84, .88]); return brick, tile


BR = np.float32([.80, .84, .90]); DARK, REV = (44, 36, 34), (196, 178, 156)


def spire(s, spr, x, top, eave, brick, faces, bottom, name):
    """Octagonal cathedral tower: copper spire, belfry with twin windows, three visible faces."""
    x0, x1, x2, x3 = faces; sh = (.60, .98, .80); up = eave + 1
    for (a, b), g, n in zip(((x0, x1), (x1, x2), (x2, x3)), sh, 'abc'):
        s.tex([(a, up), (b, up), (b, bottom), (a, bottom)], brick, g, tint=BR, px=1.3); w = b - a; c = (a + b) / 2; d = min(w * .36, 8.4)
        s.fill([(a, up), (b, up), (b, up + 1.6), (a, up + 1.6)], (92, 58, 46), .8); s.fill([(a + w * .06, up + 24.4), (b - w * .06, up + 24.4), (b - w * .06, up + 25.8), (a + w * .06, up + 25.8)], np.float32((172, 142, 120)) * g, .8)
        for i, j in ((-.62, 0), (.62, 0)): h = d * .42; m = c + i * d * .92; s.arch(m - h - .7, up + 6.2, m + h + .7, up + 24.4, np.float32((150, 104, 82)) * g, .8); s.arch(m - h, up + 7, m + h, up + 24, DARK, 1, name=f'{name}_{n}{1 if i < 0 else 2}')
        if n != 'c': m = c + (.02 * w); s.arch(m - 2.6, up + 47, m + 2.6, up + 59.5, np.float32((176, 144, 120)) * g, .8); s.arch(m - 1.7, up + 48.4, m + 1.7, up + 59, DARK, 1, name=f'{name}_{n}3')
    for a, g in ((x0 + 1, .5), (x1, .70), (x2, .92), (x3 - 1, .66)): s.line([(a, up), (a, bottom)], 2.0, np.float32((158, 92, 68)) * g, .75)
    # copper: panels of the master, three facets, patina
    cx = (x0 + x3) / 2; hw = (x3 - x0) / 2 + .8; e = (x1 - cx) / hw, (x2 - cx) / hw; q = (eave - top) / 91.; R = [(top, 1.0), (top + 9 * q, 3.2), (top + 41 * q, 14.5), (top + 68 * q, 22.5), (top + 82 * q, 29.5), (eave, hw)]
    def tint(o, u, y): g = np.where(u < e[0], .74, np.where(u < e[1], 1.12, .92)); seam = np.exp(-((u - e[0]) / .035) ** 2) * .22 + np.exp(-((u - e[1]) / .035) ** 2) * .16; ribs = .06 * np.cos((u * 9.) * np.pi); st = lum(o); n = st / np.maximum(cv2.GaussianBlur(st[..., 0], (0, 0), 9)[..., None], 1); return np.float32([132, 158, 140]) * (g + ribs)[..., None] * (.6 + .4 * n) * (1 + .7 * seam)[..., None]
    s.shape(spr, [(y, h, 268 + (y - top) / (eave - top) * 48, 992.6, 1.5 + 21 * (y - top) / (eave - top)) for y, h in R], cx, tint); s.fill([(x0 - 1.4, eave - .8), (x3 + 1.4, eave - .8), (x3 + .6, eave + 1.4), (x0 - .6, eave + 1.4)], (84, 98, 88)); cross(s, cx, top)


def cross(s, x, y, h=29., r=2.7): iron = (58, 52, 46); s.line([(x, y + 2), (x, y - h)], 1.25, iron); s.line([(x - 3.7, y - h + 6.5), (x + 3.7, y - h + 6.5)], 1.2, iron); s.fill([(x + r * np.cos(t), y - 8 + r * np.sin(t)) for t in np.linspace(0, 6.283, 20)], (92, 84, 62)); s.fill([(x - .9 + r * .45 * np.cos(t), y - 9 + r * .45 * np.sin(t)) for t in np.linspace(0, 6.283, 14)], (160, 148, 112))


def turret(s, x, base, foot, brick, apex, w=7.6):
    """Round corner turret with a small open lantern."""
    s.tex([(x - w, base), (x + w, base), (x + w, foot), (x - w, foot)], brick, lambda t: .52 + .60 * np.sin(np.pi * np.clip(t * .86 + .06, 0, 1)) * (.7 + .5 * t), tint=BR, px=1.3); s.fill([(x - w - .8, base - 1), (x + w + .8, base - 1), (x + w + .8, base + 1.5), (x - w - .8, base + 1.5)], (122, 72, 54))
    for y in (base + 24, base + 47): s.fill([(x - w - .4, y), (x + w + .4, y), (x + w + .4, y + 1.6), (x - w - .4, y + 1.6)], (128, 78, 58), .9)
    lt = apex + 12
    for d, g in ((-6.2, .7), (-2.2, .9), (2.4, 1.05), (6.2, .9)): s.line([(x + d, lt), (x + d, base - .5)], 1.5, np.float32((150, 160, 146)) * g)
    s.fill([(x - 7, base - 3.4), (x + 7, base - 3.4), (x + 7, base - .6), (x - 7, base - .6)], (104, 122, 110)); s.fill([(x - w - .6, lt), (x + w + .6, lt), (x + w + .2, lt + 2), (x - w - .2, lt + 2)], (92, 110, 98)); s.fill([(x, apex), (x - w - .6, lt), (x - 1.5, lt)], (98, 120, 106)); s.fill([(x, apex), (x - 1.5, lt), (x + w + .6, lt)], (142, 166, 148)); s.line([(x, apex + 1), (x, apex - 4)], .9, (62, 60, 54))


def clock_tower(s, cu, lan, brick, tile):
    b = 806.
    s.tex([(628, 517), (690, 512), (690, b), (628, b)], brick, .70, tint=BR, px=1.3); s.tex([(690, 512), (760, 514), (760, b), (690, b)], brick, .92, tint=BR, px=1.3)
    for n, x in enumerate((636.5, 649.5, 660.5, 672.5)):                      # tall blind arches, windows in the middle pair
        y = 526 - .08 * (x - 628); s.arch(x, y, x + 9.5, y + 66, (72, 42, 34), .55); s.line([(x + 9.5, y + 5), (x + 9.5, y + 66)], .9, (150, 96, 74), .7)
        if n in (1, 2):
            for j, (u, v) in enumerate(((4, 21), (27, 43), (48, 62))): s.arch(x + 2.2, y + u, x + 7.6, y + v, DARK, 1, name=f'clock_l{n}{j + 1}')
    for x in (703, 717.5): s.arch(x, 526, x + 10.5, 560, (112, 62, 48), .55); s.line([(x, 531), (x, 560)], .9, (90, 50, 40), .6)
    s.arch(706.5, 531, 711.5, 546, DARK, 1, name='clock_r1'); s.fill([(626, 515), (690, 510.5), (762, 513), (762, 516), (690, 513.5), (626, 518)], (124, 76, 58))
    s.fill([(630, 516), (655, 503), (738, 503), (756, 513), (690, 511)], (112, 136, 120)); s.fill([(690, 511), (694, 503), (738, 503), (756, 513)], (134, 158, 140))
    turret(s, 634.7, 497, b, brick, 470); turret(s, 758.5, 496, 560, brick, 470)
    # annex: tiled lean-to roof, front with a stepped gable
    s.tex([(704, 556), (719, 526), (742, 514), (738, 556)], tile, .86, px=1.4); s.tex([(702, 556), (734, 556), (734, b), (702, b)], brick, .66, tint=BR, px=1.3); s.line([(702, 556), (736, 556)], 1.6, (84, 50, 40))
    st = [(732, 543), (732, 536), (737, 536), (737, 523), (742.6, 523), (742.6, 514), (747.4, 514), (747.4, 506.5), (751, 506.5), (751, 501), (766, 501), (766, 514), (770, 514), (770, 525), (774.4, 525), (774.4, 540), (778.6, 540), (778.6, b), (732, b)]; s.tex([(732, 500), (779, 500), (779, b), (732, b)], brick, 1.04, st, BR, px=1.3)
    for (x0, y0), (x1, y1) in zip(st[1:-3], st[2:-2]):
        if y0 == y1: s.fill([(x0 - .7, y0 - 1.2), (x1 + .7, y0 - 1.2), (x1 + .7, y0 + 1), (x0 - .7, y0 + 1)], (176, 108, 80))
    for x, y, h in ((738.6, 538, 15), (750.4, 538, 15), (763, 538, 15), (750.4, 517, 14)): s.arch(x, y, x + 9, y + h, (120, 70, 54), .62); s.line([(x, y + 4.5), (x, y + h)], 1., (86, 48, 38), .7); s.line([(x, y + h), (x + 9, y + h)], .9, (196, 132, 100), .8)
    s.arch(752.6, 585, 757, 601, DARK, 1, name='annex_1'); s.arch(752.6, 618, 757, 634, DARK, 1, name='annex_2'); s.line([(732, 626), (779, 626)], 1.6, (150, 90, 68))
    # helm
    x = 698.; prof = [(428, 13.8), (436, 14.6), (443, 17), (453, 24), (463, 35.5), (473, 45), (483, 50.4), (491, 51.4), (497, 49.4), (502, 44.5), (508, 36)]
    def tint(o, u, y): g = .62 + .56 * np.sqrt(np.clip(1 - ((u - .26) / 1.32) ** 2, 0, 1)) ** 1.3; r = sum(np.exp(-((u - np.sin(q)) / .022) ** 2) for q in np.linspace(-1.35, 1.35, 9)); f = .80 + .28 * np.clip((506 - y) / 40, 0, 1); st = lum(o); n = st / np.maximum(cv2.GaussianBlur(st[..., 0], (0, 0), 12)[..., None], 1); return np.float32([136, 158, 138]) * (g * f * (1 - .24 * r) + .06 * np.roll(r, 3, 1))[..., None] * (.68 + .32 * n)
    s.shape(cu, [(y, h, 317 + (y - 428) / 80 * 34, 1345, 6 + 23 * np.clip((y - 428) / 55, 0, 1)) for y, h in prof], x, tint)
    turret(s, 690.8, 491, b, brick, 466, 8.2)
    # lantern of our Kielce master (rows 128 to 328, half width 51), small onion on top
    h, w = lan.shape[:2]; q = 17.4 / 51.; s.sprite(lan, x, 428.5, q, 52, 199, ky=.31)
    s.line([(x, 372), (x, 330)], 1.2, (62, 58, 50)); s.fill([(x + 3.1 * np.cos(t), 350 + 3.1 * np.sin(t)) for t in np.linspace(0, 6.283, 20)], (112, 102, 70)); s.fill([(x - 10.5, 333), (x - .4, 332), (x - .4, 337.4), (x - 10.5, 338)], (86, 84, 72))


def sprite(s, spr, x, foot, k, cx, cy, ky=None):
    """Straight-alpha sprite scaled down in photo units, its point (cx, cy) at (x, foot)."""
    ky = ky or k; a, b = F(x, foot); M = np.float32([[k * S * K, 0, a * K - cx * k * S * K], [0, ky * S * K, b * K - cy * ky * S * K]]); v = spr.copy(); v[..., :3] *= v[..., 3:] / 255; o = cv2.warpAffine(v, M, (W * K, HH * K), flags=cv2.INTER_LINEAR if k * S * K < 1.6 else cv2.INTER_CUBIC); a = (o[..., 3] / 255).clip(0, 1); s.c = s.c * (1 - a[..., None]) + o[..., :3].clip(0, 255); s.a = s.a * (1 - a) + a


Strip.sprite = sprite


def castle(s, brick, tile):
    b = 806.; white = np.float32([214, 211, 203]); n = lambda h, w, q: white + np.random.default_rng(q).normal(0, 1, (h, w, 1)).astype(np.float32) * 2.4
    # low houses between the tower and the castle
    s.tex([(778, 640), (940, 642), (940, b), (778, b)], brick, .84, tint=BR, px=1.3); s.tex([(778, 622), (896, 621), (900, 643), (778, 642)], tile, .84, px=1.4); s.line([(778, 642.5), (900, 643.5)], 1.6, (92, 56, 44))
    for x, y in ((795, 607), (858, 609)): s.tex([(x - 4, y), (x + 4, y), (x + 4, 632), (x - 4, 632)], n(30, 12, 3), lambda t: .80 + .22 * t); s.fill([(x - 5.4, y - 1.6), (x + 5.4, y - 1.6), (x + 5.4, y + 1.2), (x - 5.4, y + 1.2)], (186, 180, 168))
    for i, x in enumerate((800, 822, 844, 866)): s.arch(x - 1.4, 655, x + 8.4, 674, REV, .8); s.arch(x, 656.6, x + 7, 673, DARK, 1, name=f'house_{i + 1}')
    # castle: shaded end wall, long wall, white upper band, gable, roof
    s.tex([(937, 622), (964, 630), (964, b), (937, b)], brick, .60, tint=BR, px=1.3); s.tex([(963.5, 634), (1226, 636), (1226, b), (963.5, b)], brick, 1.0, tint=BR, px=1.3)
    s.tex([(892, 625), (930, 570), (968, 620), (964.5, 637.5)], n(80, 90, 5), .92, [(929.5, 570), (970, 618.5), (965, 638), (937.5, 637), (937.5, 623), (892, 625)]); s.fill([(964.5, 618), (1226, 626), (1226, 640), (964.5, 637.6)], white * 1.03); s.tex([(964.5, 620), (1226, 628), (1226, 640), (964.5, 637.6)], n(20, 260, 7), 1.02)
    s.tex([(936, 571), (1224, 580), (1226, 630), (971, 621.5)], tile, 1.0, px=1.4); s.line([(970, 622.4), (1226, 631)], 1.7, (104, 62, 48)); s.line([(934, 571), (1224, 579.6)], 2.0, (150, 66, 46)); s.line([(929.4, 568.6), (970.6, 619.6)], 3.2, (196, 128, 104)); s.line([(931.8, 569.8), (973, 620.4)], 1.1, (108, 62, 50), .8)
    s.tex([(1099, 586), (1112, 584), (1112, 634), (1099, 636)], n(50, 14, 9), 1.02); s.fill([(1112, 584), (1117, 587), (1117, 634), (1112, 634)], white * .74); s.fill([(1098, 585), (1112, 582.4), (1118, 586), (1118, 588.4), (1112, 585.4), (1098, 588)], white * .86); s.line([(1208, 581), (1208, 563)], 9, white * .82); s.fill([(1202, 561), (1215, 561), (1215, 564), (1202, 564)], white * .66)
    for i, x in enumerate(range(984, 1216, 29)):
        if abs(x + 4 - 1108) > 14: s.arch(x - 1.8, 657, x + 9.8, 681.6, REV, .8); s.arch(x, 659, x + 8, 680, DARK, 1, name=f'castle_{i + 1}')
    # Noble Tower: buttressed foot, four visible faces, tiled roof
    s.tex([(1222, 636), (1368, 650), (1376, b), (1222, b)], brick, .80, [(1222, 640), (1340, 632), (1352, 640), (1369, 654), (1369, b), (1222, b)], BR, px=1.3); s.line([(1336, 634), (1369, 654.5)], 2.6, (176, 108, 84))
    for (a, c), (y0, y1), g in zip(((1223, 1240), (1240, 1289), (1289, 1335), (1335, 1353)), ((563, 560), (560, 560), (560, 562), (562, 565)), (.56, .66, 1.02, .82)): s.tex([(a, y0), (c, y1), (c, 640 if a > 1240 else 646), (a, 640)], brick, g, tint=BR, px=1.3)
    for a, g in ((1240, .7), (1289, .8), (1335, 1.0)): s.line([(a, 562), (a, 640)], 1.5, np.float32((150, 90, 68)) * g, .7)
    r = np.random.default_rng(4); [s.fill([(x, y), (x + 1.8, y), (x + 1.8, y + 2), (x, y + 2)], DARK, .7) for x in (1251, 1266, 1280, 1300, 1322, 1343) for y in (576, 592, 608, 624) if r.random() < .8]; s.arch(1307, 588, 1312, 603, DARK, 1, name='noble_1'); s.arch(1262, 596, 1266.6, 610, DARK, 1, name='noble_2')
    ap = (1286.5, 494.); ea = [(1221, 566), (1240, 563), (1289, 562.5), (1335, 564), (1356, 567.5)]
    for (p, q), g in zip(zip(ea, ea[1:]), (.70, .80, 1.02, .86)): u, v = min(p[0], ap[0]), max(q[0], ap[0]); s.tex([(u, ap[1]), (v, ap[1]), (v, 568), (u, 568)], tile, g, [ap, q, p], px=1.4)
    for q in ea[1:4]: s.line([ap, q], 1.8, (188, 104, 78), .85)
    for p, q in zip(ea, ea[1:]): s.line([p, q], 1.8, (96, 54, 42))
    s.line([(1286.5, 498), (1286.5, 465)], 1.2, (58, 54, 48)); s.fill([(1286.5 + 2.2 * np.cos(t), 490 + 2.2 * np.sin(t)) for t in np.linspace(0, 6.283, 18)], (84, 80, 62))


def hill():
    """Colour, alpha and window outlines of the whole group in frame pixels."""
    s = Strip(); brick, tile = materials(); raw, a = matte(np.asarray(Image.open(PLOCK).convert('RGB')).astype(np.float32)); cu = sharp(raw, .6); lan = rd(KIELCE)[128:330, 1180 + 100:1180 + 206].copy(); lan[..., :3] = lan[..., :3] * np.float32([1.12, 1.03, 1.0]) + 6
    # dome of the cathedral, mostly behind the castle and the left tower
    s.tex([(890, 612), (990, 612), (990, 660), (890, 660)], brick, .74, tint=BR, px=1.3); dome = [(562, 9), (565, 20), (570, 29), (580, 40), (592, 47.5), (606, 52), (618, 53.4)]
    def tint(o, u, y): g = .60 + .5 * np.sqrt(np.clip(1 - ((u - .3) / 1.35) ** 2, 0, 1)); r = sum(np.exp(-((u - np.sin(q)) / .02) ** 2) for q in np.linspace(-1.3, 1.3, 11)); st = lum(o); n = st / np.maximum(cv2.GaussianBlur(st[..., 0], (0, 0), 12)[..., None], 1); return np.float32([112, 140, 126]) * (g * (1 - .2 * r))[..., None] * (.68 + .32 * n)
    s.shape(cu, [(y, h, 340 + (y - 562) / 56 * 26, 1119.5, 33 * h / 53.4) for y, h in dome], 938.5, tint); s.fill([(884, 617), (993, 617), (993, 620.6), (884, 620.6)], (78, 92, 84)); s.sprite(lan, 938.5, 564, .19, 52, 199, ky=.27); cross(s, 938.5, 508, 17, 1.9)
    spire(s, cu, 975, 412, 503, brick, (941.6, 971.6, 995, 1010), 640, 'left'); spire(s, cu, 1117, 417, 507, brick, (1084.4, 1118.4, 1140.8, 1152.6), 640, 'right'); castle(s, brick, tile); clock_tower(s, cu, lan, brick, tile); c, a = s.out(); return c, a, s.log


if __name__ == '__main__':
    import sys; c, a, log = hill(); o = c * a[..., None] + np.float32([120, 170, 225]) * (1 - a[..., None]); v = Image.fromarray(o.clip(0, 255).astype(np.uint8)).crop((70, 90, 840, 583)); v.resize((1875, 1200), Image.LANCZOS).save(sys.argv[1]); print(len(log))
