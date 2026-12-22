#!/usr/bin/env python3
"""Wiskitki BASE V5: deterministic RGB repairs on the registered V4 master.

Only pixels of the same illustration are used (no photograph pixels, no new generation):
1. both belfry octagons: the pixel-stepped gable band is replaced by a clean pointed gable on every
   facet, centred over its louvre, with a dark coping; the slate helm (donor: the earlier master of the
   same illustration, still intact there) continues down between the gables
2. matching red-brown louvres on every facet, as on the reference photographs
3. parapet embrasures: coloured key remnants become the plain inner side of the far parapet
4. separate belfry: the stray dormer blobs on the slate roof are removed
5. churchyard fence: the rectangular key hole in the distant tree line is closed
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_grodzisk_base_v5 import poly, key_share, put, KEY, L

COPING = np.array([72, 67, 62.])
# x of facet corners, gable peaks (x, y), valley y, first clean plaster row, eave end of the donor helm
TOWERS = [
    dict(corners=[877.6, 892, 922, 951.4, 961.6], peaks=[(885.4, 183), (907.4, 177), (936.4, 178), (956.2, 184)], valley=202.5, plaster=(213, 218), join=219, cut=186, foot=296, box=slice(862, 977)),
    dict(corners=[1296, 1318.6, 1354.4, 1374.4], peaks=[(1308.4, 195), (1336.6, 190), (1364.2, 195)], valley=219, plaster=(233, 236), join=235, cut=198, foot=311, box=slice(1281, 1389)),
]


def seg(shape, p, q, w):
    p, q = np.array(p, float), np.array(q, float); n = np.array([-(q - p)[1], (q - p)[0]]) / np.hypot(*(q - p)) * w / 2
    return poly(shape, [p + n, q + n, q - n, p - n], 12)


def tower(c, src, t):
    h, w = c.shape[:2]; shp = (h, w); cor, pk, va = t['corners'], t['peaks'], t['valley']; x0, x1 = cor[0], cor[-1]
    y0, yj = t['cut'], t['join']; X = slice(int(x0) - 14, int(x1) + 15); yy, xx = np.mgrid[0:h, 0:w]
    k = key_share(src)
    c = c.copy(); c[y0 - 20:t['foot'], t['box']] = src[y0 - 20:t['foot'], t['box']]; out = c.copy()
    # helm continued behind the gables: rows below the cut repeat the slate above it, spread to the body width
    solid = lambda y: np.nonzero(k[y, X] < .02)[0] + X.start
    helm = out.copy(); per = 14
    ref = np.nonzero(k[y0, X] < .5)[0] + X.start
    for y in range(y0, yj):
        sy = y0 - 1 - int(per - abs((y - y0) % (2 * per) - per)); s = solid(sy); a, b = s.min() + 2, s.max() - 2
        ya = min((y - y0) / 8, 1); L0 = ref.min() + (x0 - ref.min()) * ya; R0 = ref.max() + 1 + (x1 - ref.max() - 1) * ya
        u = np.arange(X.start, X.stop); q = a + (u - L0) / (R0 - L0) * (b - a)
        for i in range(3):
            helm[y, X, i] = np.interp(q, np.arange(w), src[sy, :, i])
    outline = poly(shp, [(ref.min(), y0), (x0, y0 + 8), (x0, yj + 4), (x1, yj + 4), (x1, y0 + 8), (ref.max() + 1, y0)])
    zone = np.zeros(shp); zone[y0:yj, X] = 1
    new = np.where(zone[..., None] > 0, KEY, out)
    new = put(new, outline * zone, helm)
    # plaster columns below the cornice carry the facet edges upwards and calm down towards the gable
    r0, r1 = t['plaster']; col = np.median(c[r0:r1], 0); col = np.where((key_share(col[None])[0] > .02)[:, None], np.nan, col)
    ok = np.isfinite(col[:, 0]); idx = np.arange(w)
    good = ok & (idx >= x0 + 2.2) & (idx <= x1 - 2.2)
    for i in range(3): col[:, i] = np.interp(idx, idx[good], col[good, i])
    rng = np.random.default_rng(11); g = ndi.gaussian_filter(rng.normal(size=shp), .8); g *= 1.3 / g.std()
    plast = np.zeros_like(c)
    for a, b in zip(cor[:-1], cor[1:]):
        m = (idx >= round(a)) & (idx < round(b)) if b < x1 else (idx >= round(a))
        if a == x0: m |= idx < round(a)
        seg_ = (idx > a + 2) & (idx < b - 2); mean = np.median(col[seg_], 0)
        soft = ndi.gaussian_filter1d(col, 1.2, axis=0) * .45 + mean * .55
        f = np.clip((yj - yy) / 14, 0, 1)[..., None]
        plast = np.where(m[None, :, None], col[None] * (1 - f) + soft[None] * f, plast)
    plast = plast + g[..., None]
    gz = np.zeros(shp); gz[y0 - 20:yj, X] = 1  # gable tips rise above the helm cut
    for i, (px, py) in enumerate(pk):
        a, b = cor[i], cor[i + 1]; ya = va - 6 if a == x0 else va; yb = va - 6 if b == x1 else va
        pts = [(a, yj + 1), (a, ya), (px, py), (b, yb), (b, yj + 1)]
        # shadow of the gable on the slate, then plaster, then coping
        sh = ndi.gaussian_filter(np.maximum(seg(shp, (a, ya), (px, py), 3), seg(shp, (px, py), (b, yb), 3)), 1.2) * np.where(yy >= y0, outline * zone, k < .02) * gz
        new = new * (1 - .28 * sh[..., None])
        new = put(new, poly(shp, pts) * gz, plast)
    for i, (px, py) in enumerate(pk):
        a, b = cor[i], cor[i + 1]; ya = va - 6 if a == x0 else va; yb = va - 6 if b == x1 else va
        lo = np.maximum(seg(shp, (a, ya + 2.3), (px, py + 2.6), 1.2), seg(shp, (px, py + 2.6), (b, yb + 2.3), 1.2)) * gz
        new = put(new, lo * .45, np.array([170, 142, 104.]))
        cp = np.clip(np.maximum(seg(shp, (a, ya), (px, py - .3), 1.9), seg(shp, (px, py - .3), (b, yb), 1.9)), 0, 1) * gz
        cp *= np.clip(xx + 1.2 - x0, 0, 1) * np.clip(x1 + .2 - xx, 0, 1)
        new = put(new, cp * .92, COPING)
    j = np.clip((yj - yy) / 3, 0, 1)[..., None]
    res = np.where(gz[..., None] > 0, new * j + c * (1 - j), out)
    # stray hook, faint arcs and the wider body rim beside the clean silhouette
    side = (yy >= y0) & (yy < yj) & (((xx < x0 - 1) & (xx > x0 - 16)) | ((xx > x1 + 1) & (xx < x1 + 16)))
    res[side] = KEY
    return res


def louvres(c):
    lu = c @ L; m = np.zeros(lu.shape)
    for x0, y0, x1, y1 in ((901, 218, 913, 288), (930, 219, 943, 288), (1329, 236, 1344, 304), (1305, 235, 1313, 308), (1359, 233, 1366, 306)):
        z = (slice(y0, y1), slice(x0, x1)); s = np.clip((95 - lu[z]) / 35, 0, 1)
        sat = c[z].max(-1) - c[z].min(-1); m[z] = s * (sat < 60)
    m = ndi.gaussian_filter(m, .35)
    red = np.clip(lu[..., None] * np.array([1.62, .72, .62]) + np.array([16, 2, 1.]), 0, 255)
    return put(c, m, red)


def embrasures(c):
    o = c.copy(); shp = c.shape[:2]; yy, xx = np.mgrid[0:shp[0], 0:shp[1]]
    wall = np.array([206, 186, 154.]); rng = np.random.default_rng(3); g = ndi.gaussian_filter(rng.normal(size=shp), .8); g *= 1.4 / g.std()
    wall = wall + g[..., None]
    # (left x, right x, slope top y, sill y)
    for a, b, t, s in ((848, 858, 306.5, 316), (1284, 1297, 319, 330.6)):
        z = (yy >= t - 5) & (yy < s) & (xx >= a) & (xx < b)
        o[z] = KEY
        pts = [(a, t), (b - 3.5, s - 1.5), (b - 3.5, s + 1), (a, s + 1)]
        m = poly(shp, pts) * z; o = put(o, m, wall)
        ln = seg(shp, (a - .5, t), (b - 3, s - 1.2), 1.7) * z; o = put(o, ln, COPING)
    # narrow gap between the second merlon and the octagon of the clock tower
    z = (yy >= 298) & (yy < 313) & (xx >= 874) & (xx < 878); ks = key_share(c)
    o[z] = np.where(xx[z][:, None] >= 876, wall[z] * .86, KEY * 0 + wall[z] * .74)
    return o


def belfry_roof(c):
    o = c.copy(); shp = c.shape[:2]
    for pts, dx in (([(427, 474), (434, 473), (437, 480), (434, 488), (432.5, 499), (421.5, 499), (423.5, 488), (425, 480)], -15), ([(469.5, 474), (474, 475), (489, 504), (483, 505), (475, 492)], 11)):
        m = ndi.gaussian_filter(poly(shp, pts), .7)
        o = put(o, m, np.roll(c, dx, 1))
    return o


def far_trees(c):
    o = c.copy(); Y = slice(773, 787); X = slice(696, 736)
    z = c[Y, X]; t = key_share(z); lu = (z - t[..., None] * KEY).clip(0, 255) @ L
    # dark crowns on top, paler undergrowth below: same vertical profile as the neighbouring bays
    lo = c[788:797, 698:733].reshape(-1, 3); lo = np.median(lo[lo @ L > 78], 0); f = np.linspace(0, 1, 14)[:, None]
    tone = np.array([66, 75, 66.]) * (1 - f) + lo * f
    rng = np.random.default_rng(9); n = ndi.gaussian_filter(rng.normal(size=t.shape), (1.4, 1)); n *= 5 / n.std()
    bg = tone[:, None] + n[..., None]
    un = (z - t[..., None] * KEY).clip(0, 255)
    # iron bars stay (neutral, unmixed from the key); everything else touched by the key becomes tree line
    lu = (un @ L) / np.maximum(1 - t, .25); bar = np.clip((88 - lu) / 30, 0, 1) * np.clip((1 - t) * 1.25 - .12, 0, 1)
    v = bar[..., None] * lu.clip(24, 60)[..., None] * np.array([.97, 1.03, .98]) + (1 - bar[..., None]) * bg
    e = np.clip(ndi.maximum_filter(t, (5, 3)) * 5, 0, 1)[..., None]
    o[Y, X] = z * (1 - e) + v * e
    return o


def key_remnants(c):
    o = c.copy(); yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]; kk = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]
    # small darkened key pocket above the bell yoke: the vault behind it is solid plaster
    rng = np.random.default_rng(4); g = ndi.gaussian_filter(rng.normal(size=yy.shape), .8); g *= 1.5 / g.std()
    vault = np.median(c[570:578, 424:433], (0, 1)) * (1 - .012 * (yy - 576))[..., None] + g[..., None]
    m = poly(yy.shape, [(432.6, 597), (433, 589), (436, 583), (440.5, 577.5), (443.4, 582), (445.4, 588), (446, 596.6)])
    o = put(o, ndi.gaussian_filter(m, .5) * (yy < 597), vault)
    # darkened slits of open sky beside the nave and beside the fourth post
    for x0, y0, x1, y1, lim in ((1515, 690, 1527, 752, 48), (798, 744, 808, 758, 150)):
        z = (slice(y0, y1), slice(x0, x1)); q = o[z]; q[kk[z] > lim] = KEY; e = np.clip(np.minimum(q[..., 0], q[..., 2]) - q[..., 1], 0, None)[..., None]; q = np.where((kk[z] > lim)[..., None], q, q - e * np.array([1, 0, 1.])); o[z] = q
    z = (slice(752, 772), slice(1517, 1527)); q = o[z]; e = np.clip(np.minimum(q[..., 0], q[..., 2]) - q[..., 1], 0, None)[..., None]
    o[z] = q - e * np.array([1, 0, 1.])
    # unlit lamp glass is neutral
    z = (slice(606, 634), slice(684, 705)); q = o[z]; n = (q @ L)[..., None] * np.array([1.0, 1.0, .97]); w = np.clip((kk[z] - 2) / 8, 0, 1) * (kk[z] < 90)
    o[z] = q * (1 - w[..., None]) + n * w[..., None]
    return o


def back_post_cap(c):
    # colour-noise on the cap of the middle rear post: same cap taken from the next rear post
    don = c[761:771, 739:758]; im = lambda a: np.array(Image.fromarray(a.round().clip(0, 255).astype(np.uint8)).resize((13, 9), Image.LANCZOS)).astype(float)
    o = c.copy(); o[762:771, 639:652] = im(don); return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--helm-donor', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    s8 = np.array(Image.open(a.master).convert('RGB')); c = s8.astype(float); don = np.array(Image.open(a.helm_donor).convert('RGB')).astype(float)
    for t in TOWERS: c = tower(c, don, t)
    c = back_post_cap(key_remnants(far_trees(belfry_roof(embrasures(louvres(c))))))
    out = c.round().clip(0, 255).astype(np.uint8); Image.fromarray(out).save(a.out / 'master.png', optimize=True)
    d = (out != s8).any(-1); yy, xx = np.nonzero(d)
    print(json.dumps({'changed_pixels': int(d.sum()), 'bbox': [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1]}))
