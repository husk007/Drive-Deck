#!/usr/bin/env python3
"""Katowice Spodek BASE V2: bounded repair of the field-batch-v1 master. No generation, no photo pixels.

1. Roof lantern: the flat drum becomes the hall's real form, a glazed conical band under a dark rounded cap
   (solid of revolution, seen from the plaza's low eye level; grain sampled from the master).
2. Skyline: green/magenta chroma-key residue and saw-tooth alpha removed.
3. Left terrace: keyed-out flower remnants removed, both railings against the sky rebuilt.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.signal import savgol_filter

H, W = 941, 1672
LUM = np.array([.299, .587, .114])
YY, XX = np.mgrid[0:H, 0:W].astype(float)
# top edge of the roof in front of the lantern
ROOF = ([600, 660, 680, 700, 740, 780, 880, 940, 980, 1020, 1060, 1080, 1140], [274, 269, 268, 267, 265, 264, 264, 265, 267, 270, 272, 273, 279])
PARAPET = ([42, 43, 51, 67, 105, 118, 136], [581, 579, 570, 560.5, 549, 545.5, 542.5])
DECK = ([0, 20, 44], [610.5, 608, 607])


def lantern(a, q=4):
    """Forward-projected solid of revolution with a z-buffer. Pixels at the lantern's distance, k = sine of the view elevation."""
    cx, y0, k = 874., 284., .205
    x0, x1, y1 = 690, 1060, 300; top = 180; w, h = (x1 - x0) * q, (y1 - top) * q
    zb = np.full(w * h, -1e9); col = np.zeros((w * h, 3)); hit = np.zeros(w * h, bool)
    phi = np.linspace(0, np.pi, 5200)[None]
    def part(r, z, nr, nz, shade):
        n = np.hypot(nr, nz); nr, nz = (nr / n)[:, None], (nz / n)[:, None]; r, z = r[:, None], z[:, None]
        x = cx + r * np.cos(phi); y = y0 - z - k * r * np.sin(phi); d = r * np.sin(phi) - z * k
        N = np.stack([nr * np.cos(phi), nz * np.ones_like(phi), nr * np.sin(phi)], -1)
        c = shade(N, np.broadcast_to(phi, x.shape), np.broadcast_to(np.linspace(0, 1, len(r))[:, None], x.shape))
        ix, iy = ((x - x0) * q).astype(int), ((y - top) * q).astype(int); ok = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)
        i = (iy * w + ix)[ok]; d = d[ok]; o = np.argsort(d, kind='stable'); i, d, c = i[o], d[o], c[ok][o]
        new = d > zb[i]; i, d, c = i[new], d[new], c[new]; zb[i] = d; col[i] = c; hit[i] = True
    L = np.array([-.35, .82, .45]); L /= np.linalg.norm(L); lit = lambda N: .55 + .45 * np.clip(N @ L, 0, 1) + .10 * np.clip(N[..., 1], -1, 1)
    line = lambda phi, n, wd: np.exp(-((((phi * n / np.pi) % 1) - .5) / wd) ** 2)
    def cap(N, p, t):
        s = 1 - .34 * line(p, 26, .05) + .10 * line(p + .009, 26, .05); s = s * (1 - .28 * np.exp(-((t - .52) / .012) ** 2)); s = s * (1 - .3 * np.exp(-(t / .02) ** 2) + .32 * np.exp(-((t - .035) / .018) ** 2))
        return np.array([84, 87, 92.]) * (lit(N) * s)[..., None]
    def glass(N, p, t):
        rng = np.random.default_rng(4); pane = rng.uniform(.88, 1.1, (3, 64))[np.minimum((t * 2).astype(int), 2), (p * 40 / np.pi + .5).astype(int)]
        m = np.maximum(line(p, 40, .07), np.exp(-((t - .5) / .02) ** 2)); s = (.72 + .30 * t) * pane * (.82 + .18 * np.sin(p))
        return np.array([128, 141, 148.]) * s[..., None] * (1 - m[..., None]) + np.array([66, 69, 73.]) * m[..., None]
    rim = lambda N, p, t: np.array([46, 48, 51.]) * np.ones(p.shape + (1,))
    # glazed band, narrowing upwards; soffit of the cap; cap: flared skirt running into a rounded top
    s = np.linspace(0, 1, 420); part(174 - 28 * s, -34 + 53 * s, np.full(420, .9), np.full(420, .45), glass)
    s = np.linspace(0, 1, 60); part(146 + 13 * s, 19 - 0 * s, np.zeros(60), -np.ones(60), rim)
    s = np.linspace(0, 1, 20); part(np.full(20, 159.), 19 + 3 * s, np.ones(20), np.zeros(20), rim)
    t = np.linspace(0, 1, 900); rr = np.interp(t, np.linspace(0, 1, 9), [159, 143, 127, 111, 94, 76, 55, 30, 0]); zz = np.interp(t, np.linspace(0, 1, 9), [22, 32, 42.5, 53, 63, 71.5, 78.5, 83, 84.5])
    rr, zz = (ndi.gaussian_filter1d(v, 45, mode='nearest') for v in (rr, zz)); rr -= rr[-1] * t; dr, dz = np.gradient(rr), np.gradient(zz); part(rr, zz, np.maximum(dz, 1e-6), -dr, cap)
    hit2 = ndi.binary_closing(hit.reshape(h, w), iterations=2); idx = ndi.distance_transform_edt(~hit.reshape(h, w), return_distances=False, return_indices=True)
    c = col.reshape(h, w, 3)[idx[0], idx[1]] * hit2[..., None]
    f = lambda z: z.reshape(y1 - top, q, x1 - x0, q, -1).mean((1, 3)); al = f(hit2.astype(float))[..., 0]; c = f(c) / np.maximum(al, 1e-6)[..., None]
    c = np.dstack([ndi.gaussian_filter(c[..., i], .45) for i in range(3)])
    g = a[420:420 + y1 - top, 620:620 + x1 - x0, :3] @ LUM; g = g - ndi.gaussian_filter(g, 2.2); c += (g * .10)[..., None]          # master grain
    # contact shade of the roof surface
    edge = np.interp(np.arange(W), *ROOF); e = edge[x0:x1][None]; yy = np.arange(top, y1)[:, None]
    c *= (1 - .22 * np.exp(-np.clip(e - yy, 0, None) / 4.5))[..., None]
    # drum out, lantern in, roof edge in front
    old = (XX > 655) & (XX < 1095) & (YY < edge[None]); a[old] = 0
    sl = (slice(top, y1), slice(x0, x1)); b = a[sl]; ba = b[..., 3:] / 255; la = al[..., None] * np.clip(e - yy + 3, 0, 1)[..., None]
    oa = ba + la * (1 - ba); rgb = (b[..., :3] * ba + c * la * (1 - ba)) / np.maximum(oa, 1e-6); a[sl] = np.dstack([rgb, oa * 255])


def terrace(a):
    par = np.interp(XX, *PARAPET); bowl = 513 + (XX - 93) * .68
    gone = (XX < 133) & (XX > 40) & (YY < par) & (YY > np.where(XX > 93, bowl + .5, 517)); a[gone] = 0
    deck = np.interp(XX, *DECK); a[(XX < 42.5) & (YY < deck) & (YY > 575)] = 0
    blob = (XX > 1390) & (XX < 1404) & (YY > 550) & (YY < 566) & (a[..., :3] @ LUM > 190); a[blob, :3] = [96, 97, 99]
    q = 6; ov = Image.new('L', (150 * q, 140 * q)); g = ImageDraw.Draw(ov); P = lambda x, y: ((x + .5) * q, (y - 500 + .5) * q)
    xs = np.arange(44, 134.); py = np.interp(xs, *PARAPET)
    for dy, wd in ((6.2, 1.3), (3.2, .8)): g.line([P(x, y - dy) for x, y in zip(xs, py)], fill=255, width=round(wd * q))
    for x in (46, 51, 58, 67, 78, 91, 105, 120, 132): y = np.interp(x, *PARAPET); g.line([P(x, y - 6.4), P(x, y + 1)], fill=255, width=round(1.1 * q))
    for y0, y1, wd in ((592.6, 589.6, 2.), (598.2, 595.6, 1.2), (603.4, 601., 1.2)): g.line([P(-2, y0), P(44, y1)], fill=255, width=round(wd * q))
    for x in (11, 25.5, 41.5): g.line([P(x, 592), P(x, np.interp(x, *DECK) + 1)], fill=255, width=round(2 * q))
    m = np.zeros((H, W)); m[500:640, 0:150] = np.array(ov.resize((150, 140), Image.BOX)) / 255.
    keep = (XX < 44) & (YY > 585) | gone; m *= keep; c = np.array([66, 69, 74.])
    al = a[..., 3] / 255; oa = al + m * (1 - al); a[..., :3] = np.where((m > 0)[..., None], (a[..., :3] * (al * (1 - m))[..., None] + c * m[..., None]) / np.maximum(al * (1 - m) + m, 1e-6)[..., None], a[..., :3]); a[..., 3] = oa * 255


def skyline(a):
    al = a[..., 3]; al[al < 20] = 0
    lab, n = ndi.label(al > 0); al[(ndi.sum(al > 0, lab, range(n + 1)) < 400)[lab]] = 0
    zone = (YY < 660) & (ndi.maximum_filter(al, 5) > 0) & (ndi.minimum_filter(al, 7) < 255)
    c = a[..., :3]; keep = ndi.distance_transform_edt(np.pad(al >= 250, 1, mode='edge'))[1:-1, 1:-1] >= 2.
    idx = ndi.distance_transform_edt(~keep, return_distances=False, return_indices=True); edge = (YY < 660) & ~keep & zone; c[edge] = c[idx[0], idx[1]][edge]
    ax = np.pad(al, 6, mode='edge'); s = (np.clip((ndi.gaussian_filter(ax / 255, 1.3) - .5) * 2.4 + .42, 0, 1) * 255)[6:-6, 6:-6]; al[zone] = s[zone]
    solid = np.pad(al > 0, 1, mode='edge'); near = (YY < 660) & (al > 0) & (ndi.distance_transform_edt(solid)[1:-1, 1:-1] < 9)
    L = c @ LUM; warm = c - L[..., None]; w = ndi.gaussian_filter(near.astype(float), 1.) * near
    a[..., :3] = c - warm * w[..., None] + (L[..., None] * np.array([-.004, 0, .014])) * w[..., None]
    # pale halo left by the key along the roof rim
    top = np.where(al > 100, YY, H).min(0); rim = (YY >= top) & (YY < top + 4) & (top < 470) & ~((XX > 690) & (XX < 1060))
    a[..., :3] *= np.where(rim & (a[..., :3] @ LUM > 128), 128 / np.maximum(a[..., :3] @ LUM, 1), 1)[..., None]


def flashing(a):
    """Zinc flashing: the broken white line on the roof rim becomes one continuous, evenly lit strip with a smooth outline."""
    al = a[..., 3]; x = np.arange(36, 1550); hidden = (x > 690) & (x < 1060)
    cov = np.array([al[max(int(t) - 6, 0):int(t) + 12, i].sum() / 255 for i, t in zip(x, np.where(al[:, x] > 0, YY[:, x], H).min(0))])
    first = np.where(al[:, x] > 0, YY[:, x], H).min(0); top = np.floor(first) + 12 - cov; top[hidden] = np.interp(x[hidden], *ROOF)
    fit = top.copy(); w = np.ones(len(x))
    for _ in range(4): fit = savgol_filter(np.where(w > 0, top, fit), 41, 2, mode='interp'); w = np.abs(top - fit) < 1.5
    slope = np.sqrt(1 + np.gradient(fit) ** 2); t = np.full(W, H, float); t[x] = fit; sl = np.ones(W); sl[x] = slope
    d = (YY - t[None]) / sl[None]; dom = (XX >= 36) & (XX < 1550) & (d > -6) & (d < 5)
    c = np.clip(d + .5, 0, 1) * 255; ctr = (XX > 690) & (XX < 1060); out = dom & ~ctr; a[..., 3] = np.where(out, c, al)
    band = np.clip((4.2 - d) / 1.2, 0, 1) * dom * (d > -1.5) * np.clip(np.minimum(XX - 36, 1550 - XX) / 70, 0, 1); tone = np.array([118, 122, 127.]) * (1 - .30 * np.clip((d - 1.4) / 2, 0, 1))[..., None] * (.80 + .20 * np.exp(-((XX - 760) / 520) ** 2))[..., None]
    a[..., :3] = a[..., :3] * (1 - band[..., None]) + tone * band[..., None]
    a[(d <= -1) & out] = 0


def build(m):
    a = m.astype(float); terrace(a); skyline_zone(a); flashing(a); lantern(a)
    joint = (XX > 127) & (XX < 137) & (YY > 535) & (YY < 545) & (a[..., :3] @ LUM > 120); a[joint, :3] = [92, 92, 93]
    gap = (XX >= 1394) & (XX <= 1403) & (YY >= 562) & (YY < 566); a[gap] = a[566, 1394:1404][None].repeat(4, 0).reshape(-1, 4)      # keyed-out notch in the parapet
    a[(XX >= 1394) & (XX <= 1400) & (YY >= 559) & (YY < 562)] = [70, 70, 71, 255]
    a[a[..., 3] < 6] = 0; a[..., 3][a[..., 3] > 250] = 255
    return a.round().clip(0, 255).astype(np.uint8)


def skyline_zone(a):
    """Rebuilt thin rails stay out of the edge smoothing."""
    rails = (XX < 134) & (YY > 536) & (YY < 612) & (np.where(XX < 44, YY < np.interp(XX, *DECK) - .5, YY < np.interp(XX, *PARAPET) - .5)) & (YY > 513 + (XX - 93) * .68 + .5)
    k = a[rails].copy(); a[(XX > 655) & (XX < 1095) & (YY < np.interp(XX, *ROOF))] = 0; a[rails] = 0; skyline(a); a[rails] = k


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('far', 'architecture', 'near', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); im = Image.new('RGBA', (W, H))
    for p in (q.far, q.architecture, q.near): im.alpha_composite(Image.open(p).convert('RGBA'))
    o = build(np.array(im)); Image.fromarray(o).save(q.out / 'master.png', optimize=True); al = o[..., 3]
    print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum())}))
