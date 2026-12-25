#!/usr/bin/env python3
"""Szczecin Waly Chrobrego BASE V2: bounded repair of the field-batch-v1 master. No generation, no photo pixels.

1. Fountain: invented shell, dolphins and lion mask replaced by the real plain niche with a thin sheet of basin water.
2. Two smooth piers beside the arch, each with a small round-headed niche and a standing figure
   (figures: own Czestochowa master, scaled and retoned).
3. The two columns become the real stone light towers: tapered ashlar shaft, slit windows, corbelled gallery with
   globes, glazed lantern band and stepped dark cap (surface of revolution, stone grain from the master).
4. Pavilion openings cut clean, foliage behind the right pavilion removed, sky silhouettes smoothed, key spill removed.
5. Centre stretches of the museum roof retoned from copper green to slate grey.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W, Q = 941, 1672, 6
LUM = np.array([.299, .587, .114])
YY, XX = np.mgrid[0:H, 0:W].astype(float)
TOWERS = (475.0, 1195.0)
AX = 840.0          # fountain axis
WATER_Y = 823.5
RIM_Y = 831.6
OPEN = [  # see-through parts of the pavilions
 [(207.6, 534), (211.4, 534), (211.4, 570.6), (207.8, 569.6)], [(223.6, 533), (225, 531.8), (236, 531.8), (238.4, 535), (238.2, 571), (223.4, 570.6)], [(247.4, 535), (250.6, 533.4), (250.4, 571), (247.2, 571)],
 [(259.2, 535), (262, 531.6), (264.8, 531.6), (264.8, 572), (259.4, 571)], [(277.2, 532), (280, 531.6), (280, 573), (277.8, 573)], [(291.8, 532), (294.2, 533), (294, 573), (292, 573)], [(-2, 528), (3, 528), (2.4, 551), (-2, 551)],
 [(1376, 534), (1378, 532), (1380, 532), (1380.2, 575), (1375.8, 575)], [(1390.6, 532), (1394.2, 532), (1394, 574), (1391.2, 574)], [(1406.4, 533), (1409, 533.4), (1409.8, 572), (1406.8, 572.6)], [(1420, 534), (1422, 534), (1422, 572), (1420, 572)],
 [(1431, 537), (1434, 533.6), (1446, 533.6), (1446, 571.6), (1431.4, 572)], [(1457.6, 535), (1461, 537), (1461, 569), (1457.8, 570)], [(1665.6, 529), (1669, 529), (1669.4, 551.6), (1666, 552)],
 [(346.6, 505), (346.4, 575), (344, 588), (339.4, 589.6), (333.6, 585.6), (336.4, 583), (337.4, 527), (337.4, 509), (343, 501)],
 [(1323.4, 503), (1323.4, 575), (1329.4, 577), (1329.6, 588.6), (1337.4, 586), (1335.2, 583), (1334.6, 527), (1333, 515), (1327.6, 503)]]
FILL = [(24, 28, 530, 555), (103, 108, 535, 560), (157, 161, 533, 565), (302, 304.5, 527, 565), (310, 314, 527, 555), (12, 16, 527, 553), (1366, 1369.5, 530, 575), (1508, 1511.5, 533, 563), (1561.5, 1564.5, 536, 562), (1642.4, 1645.6, 531, 560), (1651, 1654.5, 531, 556)]


def cover(draw):
    im = Image.new('L', (W * Q, H * Q)); draw(ImageDraw.Draw(im)); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def polys(ps): return cover(lambda g: [g.polygon([(x * Q, y * Q) for x, y in p], fill=255) for p in ps])


def mix(c, t, m): c[:] = c * (1 - m[..., None]) + t * m[..., None]


def nearest(c, ok, where):
    i = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True); c[where] = c[i[0], i[1]][where]


def grain(c, box, seed=0):
    """Stone grain with the spectrum of one smooth block of the master and random phase: no copied marks, no tiling."""
    x0, x1, y0, y1 = box; L = c[y0:y1, x0:x1] @ LUM; g = L - ndi.gaussian_filter(L, 2.2); g = np.clip(g, *np.percentile(g, (4, 96))); g -= g.mean()
    n = np.random.default_rng(seed).normal(size=(H, W)); f = np.abs(np.fft.fft2(g * np.outer(np.hanning(y1 - y0), np.hanning(x1 - x0)), (H, W))); t = np.fft.ifft2(np.fft.fft2(n) * f).real
    return np.clip(t / t.std() * g.std(), -9, 9)


def stains(seed, sx=26, sy=14):
    n = np.random.default_rng(seed).normal(size=(H, W)); n = ndi.gaussian_filter(n, (sy, sx)); return n / n.std()


def ashlar(tone, gr, seed, course, block, y0, slope=lambda x: 0 * x):
    """Smooth dressed masonry: joints, per-block tone and soft weathering, matched to the master's palette."""
    r = np.random.default_rng(seed); v = (YY - y0 - slope(XX)) / course; row = np.floor(v).astype(int); off = np.where(row % 2, .5, 0.); u = XX / block + off + 10
    col = np.floor(u).astype(int); tab = r.normal(size=(200, 400)); t = 1 + .032 * tab[row % 200, col % 400] + .035 * stains(seed + 1) + .02 * stains(seed + 2, 6, 9)
    dj = np.minimum(v - row, row + 1 - v) * course; dv = np.minimum(u - col, col + 1 - u) * block
    t *= 1 - .24 * np.exp(-(dj / .75) ** 2) - .15 * np.exp(-(dv / .7) ** 2); t *= 1 + .05 * np.exp(-((v - row) * course - 1.8) ** 2)
    warm = .030 * stains(seed + 5, 18, 9); return np.array(tone) * (t[..., None] + warm[..., None] * [.45, 0, -.6]) + (gr * .9)[..., None]


# ---- fountain -------------------------------------------------------------------------------------------------
BACK = [(658.6, 797), (658.8, 785), (661.5, 766), (667, 750.5), (676, 735.5), (689, 721), (704, 708.6), (722, 697.6), (744, 687.4), (768, 678.6), (800, 671.6), (840, 669)]


def fountain(c):
    P = [(652.5, 824), (652.5, 797)] + BACK + [(2 * AX - x, y) for x, y in BACK[::-1]] + [(2 * AX - 652.5, 797), (2 * AX - 652.5, 824)]
    m = polys([P]); gr = grain(c, (575, 632, 800, 829), 1); d = ndi.distance_transform_edt(np.pad(m > .5, ((0, 40), (0, 0)), mode='edge'))[:H]
    top = ndi.distance_transform_edt(np.where(YY < 797, m > .5, True))        # arch shadow only, the bottom is open
    t = ashlar((173, 147, 119), gr, 11, 19.2, 47, 670.5); u = (XX - AX) / 190
    sh = (1 - .40 * np.exp(-top / 5.) - .20 * np.exp(-top / 22.)) * (1 - .13 * u ** 2) * (.93 + .10 * np.clip((YY - 670) / 150, 0, 1))
    run = np.exp(-((XX - AX) / 9) ** 2) * np.clip((YY - 752) / 20, 0, 1) * (1 + .35 * stains(31, 2.2, 30)); wet = np.clip((YY - 806 + 3 * stains(33, 14, 3)) / 12, 0, 1)
    sh *= (1 - .20 * run) * (1 - .24 * wet); t = t * sh[..., None]
    mix(c, t, m)
    # single stone spout, as in the reference photograph
    s = cover(lambda g: g.ellipse([(AX - 4.2) * Q, 743.6 * Q, (AX + 4.2) * Q, 752 * Q], fill=255)); mix(c, np.array([150, 130, 103.]) * (1.08 - .05 * (YY - 744))[..., None], s)
    s = cover(lambda g: g.ellipse([(AX - 2.1) * Q, 746 * Q, (AX + 2.1) * Q, 750.4 * Q], fill=255)); mix(c, np.array([52, 45, 37.]) * np.ones((H, W, 3)), s)
    # basin water seen above the rim
    w = water_cover(); src = c.copy(); yy = np.clip(2 * WATER_Y - YY - 1 + 1.3 * np.sin(XX * .33 + YY * 2.1) * (YY - WATER_Y) / 8, 0, H - 1)
    ref = np.stack([ndi.map_coordinates(ndi.gaussian_filter(src[..., k], (.6, 2.2)), [yy, XX], order=1) for k in range(3)], -1)
    rip = 1 + .08 * np.sin(XX * .21 + 3 * np.sin(YY * 1.7)) * np.sin(XX * .067 + YY * 1.1); wt = (ref * .46 + np.array([50, 59, 57.]) * .54) * rip[..., None]
    wt *= (1 - .30 * np.exp(-(YY - WATER_Y) / 1.3))[..., None]; mix(c, wt, w)


def water_cover():
    return cover(lambda g: g.polygon([(x * Q, y * Q) for x, y in [(652.5, WATER_Y), (2 * AX - 652.5, WATER_Y), (2 * AX - 646, RIM_Y), (646, RIM_Y)]], fill=255))


def figure(path, box):
    s = np.array(Image.open(path).convert('RGB')).astype(float)[box[1]:box[3], box[0]:box[2]]; r, g, b = (s[..., i] for i in range(3))
    k = np.clip((np.minimum(r, b) - g) / 190., 0, 1); al = np.clip(1 - 1.25 * k, 0, 1); lab, n = ndi.label(al > .5); sz = ndi.sum(np.ones(al.shape), lab, range(1, n + 1)); al *= ndi.binary_dilation(lab == int(np.argmax(sz)) + 1)
    L = s @ LUM; ok = al > .97; L2 = L[..., None].copy(); nearest(L2, ndi.binary_erosion(ok), ~ndi.binary_erosion(ok)); return L2[..., 0], al


def piers(c, donor):
    figs = [figure(donor, (284, 322, 344, 443)), figure(donor, (668, 339, 726, 459))]
    for k, cx in enumerate((557.5, 2 * AX - 557.5)):
        s = 1 if k == 0 else -1; X = lambda x: cx + s * (x - 557.5); slope = (lambda x: -.075 * (x - cx)) if k == 0 else (lambda x: .075 * (x - cx))
        cap = [(521.5, 634.5), (594, 629)]; panel = polys([[(X(521.5), 634.5), (X(594), 629), (X(594), 785.4), (X(558.4), 785.4), (X(558.4), 829), (X(556), 855), (X(521.5), 853)]])
        gr = grain(c, (575, 632, 800, 829), 5 + k); box = (np.abs(XX - cx) < 40) & (YY > 640) & (YY < 780); tone = np.median(c[box], 0) * 1.03
        t = ashlar(tone, gr, 41 + k, 21.5, 38, 641, slope); q = s * (XX - cx) + 557.5; t *= (1 - .10 * np.clip((YY - 790) / 50, 0, 1) - .16 * np.exp(-((q - 521.5) / 2.2) ** 2) + .07 * np.exp(-((q - 524.6) / 1.2) ** 2) - .20 * np.exp(-((q - 594) / 1.6) ** 2) - .15 * np.exp(-np.clip(YY - 632, 0, None) / 4.))[..., None]
        mix(c, t, panel)
        cast = np.exp(-np.clip(q - 594, 0, None) / 2.4) * (q >= 594) * (YY > 632) * (YY < 700) * .22; c *= (1 - cast)[..., None]
        # round-headed niche with a dressed surround
        def head(rad, y1, grow=0): return cover(lambda g: (g.ellipse([(cx - rad) * Q, (691 - rad) * Q, (cx + rad) * Q, (691 + rad) * Q], fill=255), g.rectangle([(cx - rad) * Q, 691 * Q, (cx + rad) * Q, y1 * Q], fill=255)))
        o, i = head(18.6, 745), head(14.6, 745); ring = o * (1 - i); lit = 1.09 - .10 * (s * (XX - cx) > 0) * 0 - .22 * np.exp(-((np.hypot(XX - cx, np.minimum(YY - 691, 0)) - 18.4) / .9) ** 2)
        mix(c, tone * lit[..., None] + gr[..., None], ring)
        dd = ndi.distance_transform_edt(i > .5); ux = (XX - cx) / 14.6; inn = tone * (.50 + .16 * ux + .10 * np.clip((YY - 691) / 50, 0, 1) - .20 * np.exp(-dd / 2.4))[..., None] + .6 * gr[..., None]; mix(c, inn, i)
        # figure
        L, al = figs[k]; h = 59; w = round(L.shape[1] * h / L.shape[0]); f = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((w, h), Image.LANCZOS)); Ls, As = f(L * al), np.clip(f(al), 0, 1); Ls = Ls / np.maximum(As, .05)
        x0, y0 = round(cx - w / 2), 743 - h; full = np.zeros((H, W)); lum = np.zeros((H, W)); full[y0:y0 + h, x0:x0 + w] = As; lum[y0:y0 + h, x0:x0 + w] = Ls
        sh = ndi.shift(ndi.gaussian_filter(full, 1.8), (2, 2.5)) * i; c *= (1 - .42 * sh)[..., None]
        tn = np.array([1.10, .98, .83]) * (np.clip((lum - 150) * .74 + 138, 36, 190))[..., None]; mix(c, tn, full)
        # console and plinth under the figure
        for pts, lv in (([(-17.5, 742), (17.5, 742), (17.5, 746.6), (-17.5, 746.6)], 1.20), ([(-15.5, 746.6), (15.5, 746.6), (13, 752), (-13, 752)], .60), ([(-13, 752), (13, 752), (9, 766), (-9, 766)], .86), ([(-9, 766), (9, 766), (4, 773), (-4, 773)], .56)):
            p = polys([[(cx + a, b) for a, b in pts]]); mix(c, tone * (lv * (1 - .16 * np.abs((XX - cx) / 17) ** 2 - .05 * (XX - cx) / 17))[..., None] + gr[..., None], p)
        u = polys([[(cx - 13, 773), (cx + 13, 773), (cx + 9, 780), (cx - 9, 780)]]); c *= (1 - .22 * ndi.gaussian_filter(u, 2.5))[..., None]


# ---- light towers ---------------------------------------------------------------------------------------------
PROFILE = [  # height, radius, material (0 stone, 1 dark cap, 2 lantern band, 3 gallery)
 (153.5, .2, 1), (154, 8.6, 1), (155.4, 10.6, 1), (160, 11.2, 1), (160, 14.5, 1), (162.4, 18.6, 1), (168, 19.4, 1), (168, 22, 1), (173.5, 30.4, 1), (176.5, 33.4, 1), (183, 34, 1), (185, 32.8, 1), (186, 29, 1), (190, 27.6, 1), (190, 26, 1),
 (190, 26, 2), (204.5, 26, 2), (204.5, 28.8, 0), (208, 29.2, 0), (209, 27.6, 0), (235, 28, 0), (235, 36, 3), (238, 37.5, 3), (242, 37.5, 3), (244, 34.5, 3), (248, 31, 3), (249, 28.4, 0), (447, 30.6, 0), (447, 32.4, 0), (451, 32.8, 0), (453, 31.4, 0), (507, 31.8, 0), (507, 33.4, 0), (515, 33.8, 0)]


def tower(c, a, cx, k, src):
    SS = 4; bw, y0, y1 = 48, 148, 524; tone = np.array([181, 156, 130.]); gr = grain(src, (456, 488, 262, 330), 21 + k); rnd = np.random.default_rng(60 + k)
    hs, rs, ms, nh = [], [], [], []
    for (h0, r0, _), (h1, r1, m1) in zip(PROFILE[:-1], PROFILE[1:]):
        n = max(3, int(np.hypot(h1 - h0, r1 - r0) * SS * 2.2)); t = (np.arange(n) + .5) / n; L = np.hypot(h1 - h0, r1 - r0) + 1e-6
        hs.append(h0 + (h1 - h0) * t); rs.append(r0 + (r1 - r0) * t); ms.append(np.full(n, m1)); nh.append(np.full(n, (r1 - r0) / L))     # +: faces up
    h, r, m, up = map(np.concatenate, (hs, rs, ms, nh)); phi = np.linspace(-np.pi / 2, np.pi / 2, 900); hh, pp = np.meshgrid(h, phi, indexing='ij'); rr = r[:, None]; mm = np.repeat(m[:, None], len(phi), 1); uu = up[:, None]
    tilt = .115 * (800 - hh) / 620; px = rr * np.sin(pp); py = hh - tilt * rr * np.cos(pp) + tilt * 18; dep = rr * np.cos(pp) + tilt * hh * .0
    side = np.sqrt(np.clip(1 - uu ** 2, 0, 1)); lam = .70 + .20 * uu + side * (.18 * np.cos(pp + .55) + .06 * np.cos(pp)) - .12 * side * np.abs(np.sin(pp)) ** 6
    # occlusion below each projection
    for hb, s, d in ((190, .34, 9), (208.6, .16, 4), (249, .34, 12), (453, .16, 4)): lam = lam * (1 - s * np.exp(-(hh - hb) / d) * (hh >= hb) * (rr < 34.9))
    shaft = (mm == 0); s = pp * rr; crs = 15.5; row = np.floor((hh - 209) / crs); off = (row % 2) * .5; blk = 23.; u = s / blk + off + 20; col = np.floor(u); tab = rnd.normal(size=(60, 80)); tn = 1 + .035 * tab[(row.astype(int)) % 60, col.astype(int) % 80]
    v = (hh - 209) / crs - row; tn *= 1 - .22 * np.exp(-(np.minimum(v, 1 - v) * crs / .7) ** 2) - .14 * np.exp(-(np.minimum(u - col, col + 1 - u) * blk / .65) ** 2)
    st = ndi.gaussian_filter(rnd.normal(size=hh.shape), (60, 14)); st /= st.std(); st2 = ndi.gaussian_filter(rnd.normal(size=hh.shape), (16, 30)); st2 /= st2.std(); tn = np.where(shaft, tn, 1) * (1 + .045 * st + .04 * st2)
    tn *= 1 - .13 * np.exp(-np.clip(hh - 249, 0, None) / 45) * (hh > 249) * (1 + .5 * st)
    col3 = np.where(shaft[..., None], tone, np.where((mm == 3)[..., None], [146, 131, 110.], [92, 84, 76.])) * (lam * tn)[..., None]
    # cap: standing seams of the stone courses; lantern: panes between stone posts
    cap = mm == 1; col3[cap] *= (1 - .10 * (np.abs(((pp / (np.pi / 9)) % 1) - .5) > .46))[cap][:, None]
    lan = mm == 2; ph = (pp / (np.pi / 6) + 6.5) % 1; post = (np.abs(ph - .5) > .33) | (hh < 192) | (hh > 203); pane = np.array([118, 126, 131.]) * (.80 + .35 * np.cos(pp + .8))[..., None] * (1 - .25 * np.exp(-(hh - 190) / 3))[..., None]
    col3 = np.where((lan & post)[..., None], tone * (lam * 1.0)[..., None], np.where((lan & ~post)[..., None], pane, col3))
    # slit windows of the base stage
    for a0 in (-.62, -.05, .52):
        sl = (np.abs((pp - a0) * rr) < 2.0) & (hh > 463) & (hh < 482); ed = (np.abs((pp - a0) * rr) < 3.2) & (hh > 461.4) & (hh < 484) & ~sl; col3[sl] = [44, 39, 34]; col3[ed] *= 1.10
    ix = np.floor((px + bw) * SS).astype(int).ravel(); iy = np.floor((py - y0) * SS).astype(int).ravel(); o = np.argsort(dep.ravel(), kind='stable'); hw, hh2 = 2 * bw * SS, (y1 - y0) * SS
    ok = (ix >= 0) & (ix < hw) & (iy >= 0) & (iy < hh2); o = o[ok[o]]; img = np.zeros((hh2, hw, 3)); hit = np.zeros((hh2, hw), bool); img[iy[o], ix[o]] = col3.reshape(-1, 3)[o]; hit[iy[o], ix[o]] = True
    solid = ndi.binary_closing(hit, iterations=3); nearest(img, hit, solid & ~hit)
    # brackets and globes under the gallery (unlit opal glass)
    gy, gx = np.mgrid[0:hh2, 0:hw]; gx = (gx + .5) / SS - bw; gy = (gy + .5) / SS + y0; sil = solid.astype(float)
    def disc(x, y, rad, col, sh=.35):
        d = np.hypot(gx - x, gy - y); q = d < rad; z = np.sqrt(np.clip(1 - (d / rad) ** 2, 0, 1)); l = .62 + .34 * z - .10 * ((gy - y) / rad) - .06 * (gx - x) / rad; img[q] = (np.array(col) * l[..., None])[q]; sil[q] = 1
    def bar(p, wd, col):
        for (xa, ya), (xb, yb) in zip(p[:-1], p[1:]):
            t = np.clip(((gx - xa) * (xb - xa) + (gy - ya) * (yb - ya)) / ((xb - xa) ** 2 + (yb - ya) ** 2), 0, 1); d = np.hypot(gx - xa - t * (xb - xa), gy - ya - t * (yb - ya)); q = d < wd; img[q] = col; sil[q] = 1
    iron = (50, 49, 47); glass = (226, 220, 206)
    for sg in (-1, 1):
        bar([(sg * 27, 262), (sg * 33, 259), (sg * 38, 254.5), (sg * 41, 252)], .8, iron); bar([(sg * 27, 254), (sg * 35, 252), (sg * 41, 252)], .8, iron); bar([(sg * 33, 252.5), (sg * 33, 257)], .8, iron)
        disc(sg * 41.4, 256.4, 4.0, glass); disc(sg * 33, 260.6, 4.0, glass)
    for x in (-12, 12): bar([(x, 250), (x, 256)], .8, iron); disc(x, 259.4, 4.0, glass)
    big = np.dstack([img * sil[..., None], sil]); sm = big.reshape(y1 - y0, SS, 2 * bw, SS, 4).mean((1, 3)); al = np.clip(sm[..., 3], 0, 1); rgb = sm[..., :3] / np.maximum(al, 1e-3)[..., None]
    x0 = int(round(cx)) - bw; ys, xs = slice(y0, y1), slice(x0, x0 + 2 * bw); rgb += gr[ys, xs][..., None] * .8 * (al > .9)[..., None]
    b = a[ys, xs].copy(); n = al + b * (1 - al); c[ys, xs] = (rgb * al[..., None] + c[ys, xs] * (b * (1 - al))[..., None]) / np.maximum(n, 1e-6)[..., None]; a[ys, xs] = n
    # contact shade on the old torus
    d = np.exp(-(((XX - cx) / 36) ** 4)) * np.exp(-((YY - 518) / 4.) ** 2) * (YY > 514); c *= (1 - .22 * d)[..., None]


# ---- silhouettes ----------------------------------------------------------------------------------------------
def spikes():
    def d(g):
        L = lambda p, w: g.line([(x * Q, y * Q) for x, y in p], fill=255, width=max(2, round(w * Q))); E = lambda x, y, rx, ry: g.ellipse([(x - rx) * Q, (y - ry) * Q, (x + rx) * Q, (y + ry) * Q], fill=255)
        x = 836.8; L([(x, 47), (x, 84)], 1.3); L([(x, 82), (x, 118)], 1.9); E(x, 51.5, 1.7, 2.6); L([(830.8, 82), (842.8, 82)], 1.1); E(831.2, 82, 1.3, 1.6); E(842.4, 82, 1.3, 1.6); E(x, 82, 1.9, 2.2)
        for sx, y0, y1 in ((821.6, 133.5, 145), (852.2, 133.5, 145), (781.6, 187, 202), (891.4, 187, 202)): g.polygon([(q * Q, y * Q) for q, y in ((sx - .4, y0), (sx + .4, y0), (sx + 1.3, y1), (sx - 1.3, y1))], fill=255); E(sx, y0 + 3.2, 1.3, 1.5)
    return cover(d)


def build(m, donor):
    a = m.astype(float); c = a[..., :3].copy(); al = a[..., 3] / 255; src = c.copy()
    # old lanterns, crest debris and loose finials go; body silhouette is smoothed
    body = al > .5; body &= ~((YY < 236) & ((np.abs(XX - TOWERS[0]) < 50) | (np.abs(XX - TOWERS[1]) < 50)))
    debris = (YY < 118) | ((YY < 143.2) & (np.abs(XX - 836.8) > 9) & (np.abs(XX - 836.8) < 25) & (YY < 144)) | ((YY > 180) & (YY < 200.6) & ((XX > 776) & (XX < 793.4) | (XX > 880.4) & (XX < 897)))
    keepc = (np.abs(XX - 836.8) < 5) & (YY > 113) & (YY < 145); roofc = np.abs(XX - 836.8) < (YY - 128) * 1.02; body &= ~(debris & ~keepc & ~((YY > 128) & (YY < 144) & roofc))
    lab, n = ndi.label(body); sz = ndi.sum(body, lab, range(1, n + 1)); body = lab == int(np.argmax(sz)) + 1
    op = polys(OPEN); solid = ndi.binary_fill_holes(body | (op > .02) | ((YY > 500) & (YY < 600) & ((XX > 200) & (XX < 336) | (XX > 1336) & (XX < 1470))))
    sm = np.clip((ndi.gaussian_filter(solid.astype(float), .95, mode='nearest') - .5) * 1.7 + .5, 0, 1); knob = ((np.abs(XX - 133.5) < 5) | (np.abs(XX - 1535.8) < 5)) & (YY < 366); sm = np.where(knob, np.where(solid, al, 0), sm)
    A = np.minimum(sm, 1 - op); A[YY > 600] = 1
    # colour: nothing from the 2 px next to a key edge or any spill survives
    r, g, b = (c[..., i] for i in range(3)); L = c @ LUM; spill = (np.minimum(r, b) - g > 9) & (YY < 600); core = ndi.distance_transform_edt(np.pad((al > .98) & (op < .02), 1, mode='edge'))[1:-1, 1:-1] >= 2.2
    dark = np.zeros((H, W), bool)
    for x0, x1, y0, y1 in FILL: dark |= (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)
    near = ndi.binary_dilation(al < .98, iterations=5) | ndi.binary_dilation(op > 0, iterations=5) | dark; sp2 = ndi.binary_dilation(spill & near, iterations=1); fol = polys([[(1322, 500), (1339, 500), (1339, 592), (1322, 592)], [(1404, 530), (1411, 530), (1411, 575), (1404, 575)]]) > .5; noisy = fol & (g > r - 6)
    ok = (core & ~sp2 & ~dark & ~noisy) | (YY > 600) | (knob & (al > .9)); nearest(c, ok, ~ok)
    # violet cast of the pavilion roof trims, green cast of finials
    r, g, b = (c[..., i] for i in range(3)); L = c @ LUM; w = np.clip(((r + b) / 2 - g) / 5, 0, 1) * (L < 105) * (YY < 480) * ((XX < 342) | (XX > 1328)); mix(c, L[..., None] * [.96, 1.01, 1.0], w)
    w = np.clip((g - np.maximum(r, b) - 6) / 10, 0, 1) * knob + ((np.abs(XX - 836.8) < 8) & (YY < 145)); mix(c, L[..., None] * [.97, 1.0, .985], np.clip(w, 0, 1))
    # blue sky scraps between the balusters
    r, g, b = (c[..., i] for i in range(3)); bl = (b - r > 2) & (YY > 556) & (YY < 592) & ((XX < 330) | (XX > 1345)); bl = ndi.binary_dilation(bl, iterations=1) & (b - r > -14); mix(c, np.array([72, 62, 53.]) * (.75 + .45 * (c @ LUM) / 110)[..., None], ndi.gaussian_filter(bl.astype(float), .5))
    # residual pink or green cast of stone close to a former key edge
    e = np.clip((9 - ndi.distance_transform_edt(A > .5)) / 3, 0, 1) * (YY < 604) * ~((YY < 480) & (g > r)); e = np.maximum(e, (YY > 500) & (YY < 600) & ((XX < 352) | (XX > 1322))); r, g, b = (c[..., i] for i in range(3)); L = c @ LUM; lo = np.where(r > b + 6, .5 * r + .5 * b - 1, 0); hi = np.where(r > b + 6, .5 * r + .5 * b + 4, 255); t = np.stack([r, np.clip(g, lo, hi), np.minimum(b, np.clip(g, lo, hi) * .93 + 2)], -1)
    t *= (L / np.maximum(t @ LUM, 1))[..., None]; mix(c, t, e * (r > g - 4))
    # museum roof: slate between the copper-covered end blocks
    rf = polys([[(494, 377), (712, 377), (712, 420), (494, 420)], [(960, 377), (1174, 377), (1174, 420), (960, 420)]]); r, g, b = (c[..., i] for i in range(3)); L = c @ LUM; gy = np.clip((g - r - 1) / 9, 0, 1) * rf; mix(c, (L * .70 + 6)[..., None] * [.98, 1.0, 1.045], gy)
    for x0, x1, y0, y1 in ((813, 821, 208, 217), (851, 861, 208, 217)):      # loose marks on the tower roof
        m = polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]); mix(c, np.roll(c, -10, 0), ndi.gaussian_filter(m, .7))
    bron = np.array([70, 69, 70.]) * np.ones((H, W, 3)); s = spikes(); nA = s + A * (1 - s); c = (bron * s[..., None] + c * (A * (1 - s))[..., None]) / np.maximum(nA, 1e-6)[..., None]; A = nA
    piers(c, donor); fountain(c)
    for k, cx in enumerate(TOWERS): tower(c, A, cx, k, src)
    A = np.where(A < .02, 0, np.where(A > .98, 1, A)); o = np.dstack([c, A * 255]); o[A == 0] = 0; return o.round().clip(0, 255).astype(np.uint8)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('far', 'architecture', 'near', 'figures', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); im = Image.new('RGBA', (W, H))
    for p in (q.far, q.architecture, q.near): im.alpha_composite(Image.open(p).convert('RGBA'))
    o = build(np.array(im), q.figures); Image.fromarray(o).save(q.out / 'master.png', optimize=True); al = o[..., 3]
    print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum())}))
