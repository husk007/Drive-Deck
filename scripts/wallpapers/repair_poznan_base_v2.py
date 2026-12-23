#!/usr/bin/env python3
"""Poznan Town Hall BASE V2: bounded repair of the field-batch-v1 master. Own master only: no generation, no photo pixels.

1. Loggia rhythm of the real east front: middle storey 6 -> 5 arcades, top storey 6 -> 10. Arches, columns and parapets
   are resampled from this master's own bays; the wall and windows behind them stay in place.
2. The goat turret above the clock gets its missing belfry stage with an open arch; its own eave and lantern move up.
3. The spire flag becomes the white eagle, and the spire is lowered to leave a clear top margin.
4. Outer pilasters get the pale green of the master's own portal pilasters.
5. Green/magenta chroma-key residue on roof edges, merlons and turrets is removed; pinholes inside walls are closed.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W, Q = 941, 1672, 8
LUM = np.array([.299, .587, .114])
COL = [724.2, 780.3, 836.2, 891.7, 947.]            # column axes of the master's six-bay storeys
X0, X1 = 668.6, 1002.6                              # arcade span between the inner pilasters
STONE = np.array([1.049, .99, .919])


def poly(pts, q=4):
    im = Image.new('L', (W * q, H * q)); ImageDraw.Draw(im).polygon([(x * q, y * q) for x, y in pts], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) / 255.


def over(a, src, m):
    m = m[..., None]; sa, da = src[..., 3:] / 255 * m, a[..., 3:] / 255; o = sa + da * (1 - sa)
    a[..., :3] = np.where(o > 0, (src[..., :3] * sa + a[..., :3] * da * (1 - sa)) / np.maximum(o, 1e-6), 0); a[..., 3:] = o * 255


def limit(c, k, lo, hi):
    g = c[..., 1] - (c[..., 0] + c[..., 2]) / 2
    up = np.where(k, np.clip(g - hi, 0, None), 0); dn = np.where(k, np.clip(lo - g, 0, None), 0)
    c[..., 1] -= up; c[..., 0] -= dn; c[..., 2] -= dn


def clean(a):
    al = a[..., 3]; hole = ndi.binary_fill_holes(al > 250) & (al < 255); hole[185:212, 810:865] = False; al[hole] = 255; al[al < 30] = 0   # the spire lantern stays open
    lab, n = ndi.label(al > 0); size = ndi.sum(al > 0, lab, range(n + 1)); al[(size < 400)[lab]] = 0
    c = a[..., :3]; yy, xx = np.mgrid[0:H, 0:W]; near = ndi.distance_transform_edt(al >= 250); lu = c @ LUM
    g = c[..., 1] - (c[..., 0] + c[..., 2]) / 2; zone = (al > 0) & (yy < 700) & (near < 9)
    copper = ((xx > 785) & (xx < 895) & (yy > 55) & (yy < 325)) | (((xx < 678) | (xx > 985)) & (xx > 610) & (xx < 1056) & (yy > 288) & (yy < 326))
    # reference chroma from the untouched material a few pixels further in
    core = (near > 7) & (al == 255) & (lu > 45); sm = lambda v: ndi.gaussian_filter(np.where(core, v, 0.), 4) / np.maximum(ndi.gaussian_filter(core.astype(float), 4), 1e-4)
    ref = np.dstack([sm(c[..., i]) for i in range(3)]); idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True)
    ref /= np.maximum(ref @ LUM, 1)[..., None]; ref = ref[idx[0], idx[1]]
    stone = ((xx > 602) & (xx < 1068) & (yy > 326) & (yy < 620) & ~((xx > 790) & (xx < 880) & (yy < 336)))
    ref[stone] = STONE
    odd = np.where(copper, np.clip(-4 - g, 0, None), np.maximum(np.clip(g - 5, 0, None), np.clip(-9 - g, 0, None)))
    w = np.where(zone, np.clip(odd / 10 + np.clip((4 - near) / 4, 0, .7), 0, 1), 0); w[(xx > 672) & (xx < 1000) & (yy > 378) & (yy < 409) & (al > 0) & ((xx < 782) | (xx > 902))] = .92
    gold = (c[..., 0] - c[..., 2] > 45) & (((yy > 40) & (yy < 56) & (abs(xx - 840) < 7)) | ((yy > 272) & (yy < 288) & ((abs(xx - 646) < 9) | (abs(xx - 1019) < 9)))); w[gold] = 0
    ball = ndi.binary_dilation(gold, iterations=2) & ~gold & (((yy > 40) & (yy < 54)) | ((yy > 272) & (yy < 286))); ref[ball] = (1.25, .98, .45); w[ball] = np.maximum(w[ball], .8)
    # pale chimney pots carry the key colour through their whole width
    pot = (yy > 560) & (yy < 660) & (xx > 1060) & (xx < 1320) & (g < -14) & (near < 14); ref[pot & (lu > 105)] = STONE; w[pot] = 1
    for x0, y0, x1, y1 in ((1067, 644, 1087, 664), (1294, 568, 1312, 590)):           # two small pots by the roof edge are brick
        k = np.zeros((H, W), bool); k[y0:y1, x0:x1] = True; k &= al > 0; ref[k] = (1.36, .92, .68); w[k] = .85
    k = (xx > 1064) & (xx < 1115) & (yy > 640) & (yy < 692) & (c[..., 2] > c[..., 0] * .85) & (al > 0); ref[k] = (1.2, .95, .8); w[k] = 1
    a[..., :3] = c * (1 - w[..., None]) + np.minimum(lu, 225)[..., None] * ref * w[..., None]
    limit(a[..., :3], zone & ~copper & (near < 6), -12, 8)


def arcade(a, src, n, top, spring, cap, sill, foot, joined):
    """One storey: n bays from the master's own, arch and capital in proportion, shaft fitted down to the sill."""
    p = (X1 - X0) / n; s = p / 55.8; yt, yb, xl, xr = int(top), int(foot) + 1, int(X0) - 1, int(X1) + 2
    # opening mask of the old storey, then the wall behind it continued across the old columns
    y, x = np.mgrid[yt:yb, xl:xr] + .5; old = [X0 - .2] + COL + [1003.]; d = np.min([abs(x - c) for c in old], 0)
    k = np.zeros(x.shape, bool)
    for l, r in zip(old, old[1:]):
        c, b = (l + r) / 2, (r - l) / 2 - 7.2; k |= (abs(x - c) < b) & (y > cap) & (y < sill - .5) | (((x - c) / b) ** 2 + ((y - spring) / 17.6) ** 2 < 1) & (y <= spring) | (abs(x - c) < b - 1) & (y > spring - 1) & (y <= cap + 1)
        k &= ~((abs(x - c) < 4.5) & (y < cap + 9))                                     # hanging lanterns belonged to the old rhythm
    for cx, cy in ((757, 654), (753, 677)): k &= (abs(x - cx) > 6) | (abs(y - cy) > 5)       # two stray marks on the wall
    k &= (x < 991) & ((d > 8.6) | (y > cap + 9))
    wall = src[yt:yb, xl:xr, :3].copy(); win = (y > cap + 8) & ((wall[..., 2] > wall[..., 0] - 3) | (wall @ LUM < 40)); win = ndi.binary_dilation(win, iterations=2)
    mid = (abs(x - 836.2) < 8) & (y > cap + 7); f, need = np.zeros_like(wall), np.ones(k.shape, bool)
    for sy, sx in ((.8, 4), (1.5, 9), (5, 20), (15, 60)):
        for z, zone in ((k & ~win, ~mid), (k, mid)):                                 # windows are continued only across the middle axis
            den = ndi.gaussian_filter(z.astype(float), (sy, sx)); t = np.dstack([ndi.gaussian_filter(np.where(z, wall[..., i], 0), (sy, sx)) for i in range(3)]) / np.maximum(den, 1e-6)[..., None]
            u = need & zone & (den > .06); f[u] = t[u]; need &= ~u
    wall = np.where(k[..., None], wall, f)
    if not joined: g = (abs(x - 836) < 1.1) & (y > 659) & (y < sill - .5); wall[g] = (58, 48, 40)      # the uncovered window gets its mullion
    # new front, 4x oversampled
    q = 4; Y, X = np.meshgrid((np.arange((yb - yt) * q) + .5) / q + yt, (np.arange((xr - xl) * q) + .5) / q + xl, indexing='ij')
    j = np.clip(((X - X0) // p).astype(int), 0, n - 1); u = (X - X0 - j * p); L = np.array(COL[:4])[[0, 1, 2, 3]]; R = np.array(COL[1:]); b = np.array([0, 3, 1, 2])[j % 4]
    if joined: v = np.where(u < p / 2, u / .8, 55.8 - (p - u) / .8)
    sx = L[b] + u / p * (R - L)[b]; sxp = L[b] + (v if joined else u / s) / 55.8 * (R - L)[b]
    ns = top + (spring - top) * s; nc = ns + (cap - spring) * s
    sy = np.where(Y < ns, top + (Y - top) / s, np.where(Y < nc, spring + (Y - ns) / s, cap + (Y - nc) * (sill - cap) / (sill - nc))); par = Y >= sill; sy = np.where(par, Y, sy)
    fr = np.dstack([ndi.map_coordinates(src[..., i], [sy - .5, np.where(par, sxp, sx) - .5], order=3, mode='nearest') for i in range(3)]).clip(0, 255)
    e = np.minimum(u, p - u) / s; c = 27.9 - e                                         # distance from column axis / bay axis in master pixels
    h = np.where(sy < spring + 3.5, 6.7, np.where(sy < cap, 6.7 - (sy - spring - 3.5) * .5, 4.3)); h = np.where(sy > sill - 4.5, 5.2, h)
    m = np.where(par, 1., np.where(sy < spring, ((c / 22.3) ** 2 + ((sy - spring) / 19.2) ** 2 > 1), e < h)).astype(float); m *= (X > X0) & (X < X1)
    B = lambda v: v.reshape(yb - yt, q, xr - xl, q, -1).mean((1, 3)); M = B(m); F = B(fr * m[..., None]) / np.maximum(M, 1e-6)
    # soft shade of the new arch line on the wall
    sh = 1 - .28 * np.clip(ndi.gaussian_filter(M[..., 0], 1.6) * (1 - M[..., 0]), 0, 1); inside = ((x > X0) & (x < X1))[..., None]
    a[yt:yb, xl:xr, :3] = np.where(inside, wall * sh[..., None] * (1 - M) + F * M, a[yt:yb, xl:xr, :3])


def spire(a, seam=252, down=9):
    """The spire above the balcony is compressed by a few rows; the flag is dropped."""
    a[:43, 790:900] = 0; t = a[43:seam, 780:900].astype(np.float32); t[..., :3] *= t[..., 3:] / 255; a[43:seam, 780:900] = 0
    r = np.dstack([np.array(Image.fromarray(t[..., i]).resize((120, seam - 43 - down), Image.LANCZOS)) for i in range(4)]).clip(0, 255); al = r[..., 3:]
    a[43 + down:seam, 780:900] = np.dstack([np.where(al > 0, r[..., :3] * 255 / np.maximum(al, 1e-6), 0).clip(0, 255), al])


def drawn(a, ox, oy, w, h, fn, m=None):
    im = Image.new('RGBA', (w * Q, h * Q)); fn(ImageDraw.Draw(im), lambda *p: [((x - ox) * Q, (y - oy) * Q) for x, y in p])
    r = np.array(im).astype(float); r[..., :3] *= r[..., 3:] / 255; r = r.reshape(h, Q, w, Q, 4).mean((1, 3)); v = np.zeros_like(a)
    v[oy:oy + h, ox:ox + w] = np.dstack([np.where(r[..., 3:] > 0, r[..., :3] * 255 / np.maximum(r[..., 3:], 1e-6), 0), r[..., 3]]); over(a, v, np.ones((H, W)))


def eagle(a, cx=840.4):
    iron, white, shade, gold = (58, 60, 58, 255), (226, 226, 220, 255), (158, 160, 158, 255), (190, 152, 74, 255)
    def fn(g, P):
        g.rectangle(P((cx - .7, 44), (cx + .7, 54)), fill=iron)
        for s in (-1, 1):
            X = lambda *p: P(*[(cx + s * x, y) for x, y in p])
            g.polygon(X((1, 33.5), (4.6, 30.5), (8.4, 28.2), (10.8, 28.6), (10.4, 32), (10.9, 35.2), (9.2, 38.6), (8, 37.2), (6.8, 40.4), (5.4, 38.6), (4, 41), (1, 39)), fill=white)
            for x, y0, y1 in ((9.2, 31.5, 37), (6.9, 32.5, 38.6), (4.6, 33.5, 39)): g.line(X((x - .8, y0), (x, y1)), fill=shade, width=round(.55 * Q))
            g.line(X((1.2, 41.4), (2.8, 44.4)), fill=gold, width=round(.8 * Q))
        g.ellipse(P((cx - 2.5, 32), (cx + 2.5, 43)), fill=white); g.polygon(P((cx - 1.2, 41.5), (cx + 1.2, 41.5), (cx + 2.6, 46.6), (cx, 47.6), (cx - 2.6, 46.6)), fill=white)
        g.ellipse(P((cx - 1.9, 28.6), (cx + 1.5, 32.4)), fill=white); g.rectangle(P((cx - 1, 31.5), (cx + 1, 34)), fill=white); g.polygon(P((cx - 1.7, 29.8), (cx - 3.4, 31), (cx - 1.5, 31.4)), fill=gold)
        g.polygon(P((cx - 1.6, 28.8), (cx - 1.8, 27), (cx - .8, 27.8), (cx - .2, 26.6), (cx + .4, 27.8), (cx + 1.4, 27), (cx + 1.2, 28.8)), fill=gold); g.line(P((cx + 1.4, 35), (cx + 1.8, 40)), fill=shade, width=round(.6 * Q))
    drawn(a, 825, 24, 32, 32, fn)


def turret(a, up=36):
    src = a.copy(); C = lambda *p: [(780 + x / 9, 270 + y / 9) for x, y in p]
    cap = np.maximum.reduce([poly(C(*p), 8) for p in (((505, 130), (522, 180), (552, 200), (552, 240), (530, 275), (482, 275), (460, 240), (460, 205), (488, 180)),
        ((386, 385), (386, 370), (408, 345), (425, 300), (465, 272), (545, 270), (585, 300), (606, 345), (612, 370), (612, 385), (600, 425), (612, 465), (640, 488), (690, 492), (696, 545), (684, 605), (668, 605), (660, 562), (350, 562), (350, 600), (318, 600), (298, 548), (292, 512), (330, 494), (395, 482), (425, 450), (430, 420), (394, 420)))])
    # belfry stage: plain stone of this master's corner turret between the turret's own pilaster strips
    x0, x1, y0, y1 = 818, 854, 331 - up + 1, 333; st = src[y0 - y0 + 358:358 + 27, 632:660, :3]; n = y1 - y0
    face = np.vstack([st, st[::-1]])[:n]; face = np.array(Image.fromarray(face.round().astype(np.uint8)).resize((x1 - x0, n), Image.BICUBIC)).astype(float)
    v = np.zeros_like(a); v[y0:y1, x0:x1, :3] = face; v[y0:y1, x0:x1, 3] = 255; body = np.vstack([src[336:368, :, :3]] * 2)[:n]
    v[y0:y1, 818:827, :3] = body[:, 818:827]; v[y0:y1, 847:854, :3] = body[:, 847:854]; yy = np.arange(H)[:, None, None]
    v[..., :3] *= 1 - .38 * np.clip(1 - (yy - (y0 + 3)) / 7, 0, 1)                      # shade under the eave
    over(a, v, ((v[..., 3] > 0)).astype(float))
    drawn(a, 818, y0, 36, n, lambda g, P: (
        g.rectangle(P((828.6, y0 + 15.5), (843.6, y1 - 3.4)), fill=(197, 180, 158, 255)), g.ellipse(P((828.6, y0 + 8), (843.6, y0 + 23)), fill=(197, 180, 158, 255)),
        g.rectangle(P((830.2, y0 + 15.5), (842, y1 - 5)), fill=(30, 26, 24, 255)), g.ellipse(P((830.2, y0 + 9.6), (842, y0 + 21.4)), fill=(30, 26, 24, 255)),
        g.rectangle(P((840.6, y0 + 15.5), (842, y1 - 5)), fill=(104, 88, 72, 255)), g.rectangle(P((827.6, y1 - 5), (844.6, y1 - 3)), fill=(214, 198, 176, 255)),
        g.polygon(P((834.2, y0 + 20.6), (838, y0 + 20.6), (839.4, y0 + 25), (832.8, y0 + 25)), fill=(96, 82, 52, 255)), g.rectangle(P((835.7, y0 + 12), (836.5, y0 + 21)), fill=(60, 50, 40, 255)),
        g.rectangle(P((818, y1 - 2.2), (854, y1)), fill=(120, 104, 88, 255))))
    over(a, np.roll(src, -up, 0), np.roll(cap, -up, 0))


def pilasters(a):
    g = np.array([.95, 1.03, .93]); yy, xx = np.mgrid[0:H, 0:W].astype(float); m = np.zeros((H, W))
    for y0, y1 in ((517, 595), (627, 699), (734, 802)):
        for x0, x1 in ((604.5, 613.5), (661, 668.5), (1003.5, 1011), (1055.5, 1064)): m = np.maximum(m, np.clip(xx - x0 + .5, 0, 1) * np.clip(x1 - xx + .5, 0, 1) * np.clip((yy - y0) / 2, 0, 1) * np.clip((y1 - yy) / 2, 0, 1))
    w = (m * .8)[..., None]; c = a[..., :3]; a[..., :3] = c * (1 - w) + (c @ LUM * .93)[..., None] * g * w


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('far', 'architecture', 'near', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); im = Image.new('RGBA', (W, H))
    for p in (q.far, q.architecture, q.near): im.alpha_composite(Image.open(p).convert('RGBA'))
    a = np.array(im).astype(float); clean(a); src = a.copy()
    arcade(a, src, 10, 511.3, 537.5, 546, 577.3, 597.5, True); arcade(a, src, 5, 619.3, 646.8, 655, 687.4, 702, False)
    pilasters(a); spire(a); eagle(a); turret(a)
    a[..., 3][a[..., 3] < 6] = 0; a[..., 3][a[..., 3] > 250] = 255; o = a.round().clip(0, 255).astype(np.uint8); o[o[..., 3] == 0] = 0
    Image.fromarray(o).save(q.out / 'master.png', optimize=True); al = o[..., 3]
    print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum())}))
