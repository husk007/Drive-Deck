#!/usr/bin/env python3
"""Grodzisk Mazowiecki BASE V5: deterministic RGB repairs on the registered V4 master.

Only pixels of the same illustration are used (no photograph pixels, no new generation):
1. lantern: false see-through arches become blind panels (reference: solid dark panelled lantern)
2. gilded ball under the tower cross; cross on the porch ridge (donor: tower cross)
3. evergreen hedge and two shrubs removed; churchyard wall, third brick post and houses continued
   behind them. The removed planting is written separately for the vegetation stages.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

KEY = np.array([252., 3., 252.]); L = np.array([.299, .587, .114])


def poly(shape, pts, s=8):
    ys = [p[1] for p in pts]; xs = [p[0] for p in pts]
    x0, y0, x1, y1 = int(min(xs)) - 2, int(min(ys)) - 2, int(max(xs)) + 3, int(max(ys)) + 3
    im = Image.new('L', ((x1 - x0) * s, (y1 - y0) * s))
    ImageDraw.Draw(im).polygon([((x - x0) * s, (y - y0) * s) for x, y in pts], fill=255)
    a = np.array(im.resize((x1 - x0, y1 - y0), Image.BOX)) / 255.
    out = np.zeros(shape); X0, Y0 = max(x0, 0), max(y0, 0)
    a = a[Y0 - y0:, X0 - x0:][:shape[0] - Y0, :shape[1] - X0]
    out[Y0:Y0 + a.shape[0], X0:X0 + a.shape[1]] = a
    return out


def key_share(c):
    return np.clip((np.minimum(c[..., 0], c[..., 2]) - c[..., 1] - 4) / 245, 0, 1)


def put(c, m, new):
    return c * (1 - m[..., None]) + new * m[..., None]


def lantern(c):
    h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    arch = lambda x0, x1, top, spring, b0, b1: [(x0, b0), (x0, spring)] + [
        ((x0 + x1) / 2 - np.cos(t) * (x1 - x0) / 2, spring - np.sin(t) * (spring - top)) for t in np.linspace(0, np.pi, 24)] + [(x1, spring), (x1, b1)]
    rng = np.random.default_rng(5); noise = ndi.gaussian_filter(rng.normal(size=(h, w)), (1.6, .5)); noise *= 2.2 / noise.std()
    for (x0, x1, top, spring, b0, b1), P, (r0, r1) in (
            ((523.6, 547.6, 141, 153, 205, 202), (54, 59, 58), (175.5, 171)),
            ((565, 579.4, 144.6, 156, 200, 207), (70, 69, 64), (169.5, 178))):
        m = poly((h, w), arch(x0, x1, top, spring, b0, b1))
        base = np.array(P, float) * (1 + .10 * (yy - 175) / 30)[..., None] + noise[..., None]
        # recess shadow along the arch intrados and the left reveal
        d = ndi.distance_transform_edt(m > .5)
        sh = 1 - .55 * np.exp(-((d - .5).clip(0) / 1.5)) * ((yy < spring + 4) | (xx < (x0 + x1) / 2))
        base = base * sh[..., None]
        rail = r0 + (r1 - r0) * (xx - x0) / (x1 - x0)
        t = key_share(c)
        un = np.clip(c - t[..., None] * KEY, 0, 255)
        # railing zone: keep wrought iron, replace the key by the panel
        soft = np.clip(t + .30 * np.clip((40 - un @ L) / 40, 0, 1), 0, 1)
        low = un + soft[..., None] * base * .85
        above = np.clip(rail - yy - .4, 0, 1)
        c = put(c, m, np.where(above[..., None] > 0, base * above[..., None] + low * (1 - above[..., None]), low))
    # residual key fringe directly beside the openings
    z = np.zeros((h, w), bool); z[150:204, 516:580] = True
    k = key_share(c) * z; g = c - k[..., None] * KEY + k[..., None] * np.array([52, 56, 55.])
    lu = (g @ L)[..., None]  # wrought iron over panel is neutral: drop key-tinted chroma
    zz = ndi.gaussian_filter(((yy > 160) & (yy < 206) & (xx > 519) & (xx < 582) & (g.max(-1) - g.min(-1) > 9)).astype(float), .5) * z
    g = g * (1 - zz[..., None]) + np.minimum(lu, 74) * np.array([.98, 1.01, .99]) * zz[..., None]
    return np.where(z[..., None], g, c)


def ball(c):
    yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
    m = np.clip(8.6 - np.hypot(xx - 547.8, yy - 77.2), 0, 1) * (1 - key_share(c))
    lum = (c @ L)[..., None]
    return put(c, m, np.clip(lum * np.array([1.95, 1.5, .72]) + np.array([22, 14, 2]), 0, 255))


def porch_cross(c, src):
    don = src[9:70, 524:572]; a = 1 - np.clip((np.minimum(don[..., 0], don[..., 2]) - don[..., 1] + 12) / 262, 0, 1)
    a[a < .06] = 0
    s = .84; W, H = round(don.shape[1] * s), round(don.shape[0] * s)
    A = np.array(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)) / 255.
    dark = np.array([46, 45, 44.]); x0, y0 = 765 - round((547.4 - 524) * s), 560 - H
    m = np.zeros(c.shape[:2]); m[y0:y0 + H, x0:x0 + W] = np.clip(A * 1.12, 0, 1)
    return put(c, m, dark), m


def small_fixes(c):
    # gable cross stem reaches the ridge; muddy key remnant beside the gate post becomes plain key again
    c = put(c, poly(c.shape[:2], [(798.6, 286), (800.4, 286), (800.6, 297), (798.4, 297)]), np.array([47, 47, 45.]))
    z = c[762:778, 324:337]; bad = (np.minimum(z[..., 0], z[..., 2] + 60) - z[..., 1] > 45) & (z[..., 0] - z[..., 1] > 55)
    z[bad] = KEY
    return c


def planting(c):
    o = c.copy(); h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    new = c.copy()
    # --- houses behind the wall ---
    refl = lambda x, a, b: a + np.abs((x - a) % (2 * (b - a)) - (b - a))
    for x in range(1434, 1532):
        sx = int(refl(x, 1413, 1429)); new[768:792, x] = o[768:792, sx]
    # brown roof of the middle house stays in front of the lower strip, down to its eave
    roof = np.median(o[769:777, 1420:1430], (0, 1)); rng = np.random.default_rng(7)
    grain = ndi.gaussian_filter(rng.normal(size=(h, w)), (.5, 1.4)); grain /= grain.std()
    for x in range(1434, 1532):
        q = np.clip((x - 1474) / 34, 0, 1); r = o[760:765, max(x, 1486)].mean(0) * q + roof * (1 - q)
        t = np.linspace(0, 1, 12)[:, None]
        new[767:779, x] = r * (1 - t) + roof * .95 * t + grain[767:779, x][:, None] * 2.5
    for x in range(1531, w):
        col = o[757:765, x]
        new[766:792, x] = col.mean(0) + grain[766:792, x][:, None] * 1.3
    # ground-floor window bottom: frame and sill
    wx = slice(1591, 1617); frame = o[756, 1600]
    new[783:785, wx] = np.array([214, 209, 203.]); new[785:787, 1588:1620] = np.array([120, 110, 101.]); new[787:792, 1588:1620] = o[757:765, 1575].mean(0)
    # --- churchyard wall ---
    P = 209
    y1 = 890
    for x in range(1398, w):
        sx = x - P if x < 1545 else x - 2 * P
        t = np.clip((x - 1402) / 18, 0, 1)
        tv = np.full(y1 - 791, t); tv[880 - 791:] = np.clip((x - 1398) / 6, 0, 1); tv[859 - 791:880 - 791] = np.clip((x - 1402) / 3, 0, 1); tv[:8] = np.clip((x - 1402) / 3, 0, 1)
        new[791:y1, x] = o[791:y1, x] * (1 - tv[:, None]) + o[790:y1 - 1, sx] * tv[:, None]
        new[791, x] = o[791, x] * (1 - tv[0]) + o[792, sx] * tv[0]  # coping starts at 791 here
    # --- third brick post, cut out along its real outline ---
    pm = poly((h, w), [(1329.5, 768.5), (1350.5, 756.5), (1372, 768.2), (1370, 770), (1370, 776), (1369.4, 777), (1370, 855), (1373, 862), (1374, 881.5), (1337, 881.5), (1337, 862), (1335.5, 855), (1334, 777), (1333, 776), (1333, 770)])
    pm[:, P:] = pm[:, :-P].copy(); pm[:, :P] = 0
    sh = np.zeros_like(o); sh[:, P:] = o[:, :-P]
    new = put(new, pm, sh)
    # --- edit domain: hedge, its fuzzy rimand the bed curb; paving meets the wall foot like in the other bays ---
    top = np.interp(xx, [1424, 1433, 1440, 1462, 1500, 1530, w], [791, 774, 768, 766.4, 766.4, 766, 766])
    bot = np.interp(xx, [1396, 1402, w], [881, 888, 888.5])
    dom = np.clip(yy - top + 1, 0, 1) * np.clip(bot - yy + .5, 0, 1) * np.clip((xx - 1398) / 4, 0, 1)
    dom = np.maximum(dom, pm)
    c = put(o, dom, new)
    # --- left shrub: facade columns continued to the wall coping ---
    n2 = c.copy()
    tex = o[745:785, 88:98] - ndi.gaussian_filter(o[745:785, 88:98], (6, 6, 0))
    for x in range(7, 72):
        ref = o[738:750, x] if x < 54 else o[738:764, 61 + (x - 60) % 4 if x >= 60 else x]
        n2[750:791, x] = np.median(ref, 0) + tex[np.arange(41) % 40, x % 10]
        n2[785:791, x] = o[785:791, 74 + (x - 7) % 24] - (0 if x >= 38 else 8)
    sm = poly((h, w), [(9, 763), (9, 755), (20, 749), (40, 749), (54, 751), (54, 791), (18.2, 791), (18.2, 780.5), (20, 780), (20, 774), (24.5, 772.5)])
    sm = np.maximum(sm, poly((h, w), [(60, 762), (64, 766), (73, 776), (73, 786), (69, 791), (60, 791)]))
    c = put(c, sm, n2)
    # --- small shrub between presbytery and second post ---
    n3 = c.copy()
    for x in range(1317, 1336):
        n3[768:791, x] = np.median(o[757:764, x if x < 1328 else 1327], 0)
    tm = poly((h, w), [(1317.5, 768), (1332.6, 770.5), (1333.4, 776), (1334, 777), (1335, 791), (1317.5, 791)])
    c = put(c, tm, n3)
    return c, np.maximum.reduce([dom, sm, tm]), dom


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    src = np.array(Image.open(a.master).convert('RGB')).astype(float)
    c = small_fixes(ball(lantern(src))); c, _ = porch_cross(c, src); c, _, dom = planting(c)
    out = c.round().clip(0, 255).astype(np.uint8); s8 = src.astype(np.uint8)
    Image.fromarray(out).save(a.out / 'master.png', optimize=True)
    # registered evergreen hedge cut-out for the vegetation stages (not part of BASE)
    g = ndi.gaussian_filter(src, (.7, .7, 0)); green = (g[..., 1] > g[..., 2] + 12) & (g[..., 1] > g[..., 0] - 4)
    leaf = ndi.binary_closing(green & (dom > 0), iterations=5) & (dom > 0)
    lab, n = ndi.label(leaf); leaf = lab == 1 + int(np.argmax(ndi.sum(leaf, lab, range(1, n + 1))))
    leaf = ndi.binary_fill_holes(leaf)
    al = (ndi.gaussian_filter(leaf.astype(float), .6) * leaf * 255).round()
    hd = np.dstack([src * (al[..., None] > 0), al]).astype(np.uint8)
    Image.fromarray(hd).save(a.out / 'hedge-evergreen-rgba.png', optimize=True)
    d = (out != s8).any(-1); yy, xx = np.nonzero(d)
    print(json.dumps({'changed_pixels': int(d.sum()), 'bbox': [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1]}))
