#!/usr/bin/env python3
"""Kaszuby, Lake Ostrzyckie from Jastrzebia Gora BASE V2: the project's own master of 24 November 2026 rebuilt for the high viewpoint. No generation, no outside pixels.

1. Magenta key -> true alpha of the tree tops.
2. High mountains behind the bay become the nearly flat moraine upland: belts of the same forest, smaller and hazier with distance, with a few fields.
3. The single wooded hill becomes two headlands and a spit, laid out after the inspected reference photo; the lake bends between them and turns right behind the spit.
4. The lake is seen from above: a larger, evenly tilted surface; its far end lies well below the horizon.
5. The straight lawn becomes a curved meadow slope. Lupins belong to the seasons, not to BASE.
Planes: back = upland beyond the lake, main = lake and headlands, front = meadow slope.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]; SRC = REPO / 'assets/wallpapers/candidates/region-kaszuby-v1/source_master.png'
H, W = 941, 1672; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); x_ = X[0]; L = np.array([.299, .587, .114], np.float32); g = ndi.gaussian_filter
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
CREST = [(0, 742), (160, 731), (340, 727), (560, 738), (800, 757), (1040, 776), (1260, 786), (1460, 782), (1672, 768)]      # meadow slope
TOP_L = [(0, 385), (120, 380), (270, 396), (400, 415), (520, 434), (640, 462), (720, 486), (768, 503), (800, 516)]; FOOT_L = [(0, 566), (200, 571), (400, 569), (540, 560), (640, 545), (720, 531), (800, 517)]
SPIT_L = [(400, 568), (450, 575), (520, 573), (620, 560), (700, 544), (780, 529), (850, 518), (905, 512)]                                 # low reedy tip of the left headland
TOP_R = [(1120, 599), (1128, 588), (1150, 573), (1200, 545), (1270, 519), (1370, 484), (1480, 450), (1580, 429), (1672, 418)]; FOOT_R = [(1120, 596), (1180, 606), (1280, 616), (1420, 626), (1560, 633), (1672, 638)]
TOP_S = [(1058, 522), (1066, 511), (1090, 499), (1150, 488), (1240, 478), (1330, 470), (1430, 462)]; FOOT_S = [(1058, 520), (1100, 528), (1200, 536), (1320, 541), (1430, 545)]
END = [(0, 474), (700, 471), (900, 468), (1100, 470), (1400, 474), (1672, 476)]                                                 # far shore of the lake


def noise(s, seed): v = g(np.random.default_rng(seed).normal(size=(H, W)), s); return (v / v.std()).astype(np.float32)


def line(s, seed): v = ndi.gaussian_filter1d(np.random.default_rng(seed).normal(size=W + 400), s)[200:-200]; return v / v.std()


def curve(p, s=9): return ndi.gaussian_filter1d(np.interp(x_, *zip(*p)), s, mode='nearest').astype(np.float32)


def over(dst, src): a = src[..., 3:]; b = dst[..., 3:]; o = a + b * (1 - a); return np.dstack([(src[..., :3] * a + dst[..., :3] * b * (1 - a)) / np.maximum(o, 1e-4), o])


def master():
    """Master with keyed sky: colour carried outwards from solid trees, alpha 0-1."""
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); key = np.median(c[:200].reshape(-1, 3), 0); m = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; al = np.where(Y > 335, 1, 1 - np.clip((m - 4) / (min(key[0], key[2]) - key[1] - 16), 0, 1)).astype(np.float32)
    solid = (al > .97) & (m < 5); j = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); return np.where(((al < 1) | (m > 5))[..., None] & (Y < 335)[..., None], c[j[0], j[1]], c), al


class Wood:
    """Forest of the master unrolled: rows count down from the tree line, 1205-1671 has a true silhouette against the key."""
    def __init__(s, c, al):
        first = np.argmax(al > .5, 0).astype(np.float32); t = ndi.gaussian_filter1d(ndi.percentile_filter(first, 50, 31), 12); hill = np.interp(x_, [685, 720, 800, 900, 1000, 1100, 1204], [452, 436, 404, 378, 362, 338, 306]); s.top = np.where(x_ < 1205, hill, t).astype(np.float32); s.foot = np.interp(x_, [685, 720, 800, 930, 1672], [464, 472, 480, 484, 484]).astype(np.float32)
        s.p = np.dstack([c, al]); s.p[..., :3] *= al[..., None]
        k = np.arange(1210, 1666); y = np.arange(-14, 176, dtype=np.float32)[:, None] + s.top[None, k]; q = cv2.remap(s.p, np.repeat(k[None].astype(np.float32), len(y), 0), y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); s.u = np.concatenate([q, q[:, ::-1]], 1).astype(np.float32)      # 14 px of air, then the slope; mirrored tile

    def get(s, sx, sy): return cv2.remap(s.p, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def belt(s, z, off, top, flip=0):
        """Belt of forest with tree line `top` at scale z, true crown silhouette, continuing downwards."""
        u = s.u[:, ::-1] if flip else s.u; u = cv2.resize(u, (max(8, round(u.shape[1] * z)), max(8, round(u.shape[0] * z))), interpolation=cv2.INTER_AREA); h, w = u.shape[:2]; d = Y - top[None] + 14 * z; lim = h - 3; d = np.where(d > lim, lim - np.abs((d - lim) % (2 * lim * .6) - lim * .6) , d)
        q = cv2.remap(np.concatenate([u, u[:, :40]], 1), ((X + off + 3 * np.sin(d / 9)) % w).astype(np.float32), d.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); a = np.clip(q[..., 3], 0, 1); return np.dstack([q[..., :3] / np.maximum(a, 1e-2)[..., None], ss(.10, .85, a)])

    def mass(s, top, foot, x0, x1, sx, z, off, flip):
        """Headland: slope of the master's hill between two outlines, its tree line cut from the keyed part."""
        t, f = curve(top, 3), curve(foot, 6); xs = np.interp(x_, *sx).astype(np.float32); v = (Y - t[None]) / np.maximum(f - t, 4)[None]; T, F = np.interp(xs, x_, s.top), np.interp(xs, x_, s.foot); sy = T[None] + 5 + np.clip(v, 0, 1) * (F - T - 5)[None]; q = s.get(np.repeat(xs[None], H, 0), sy)[..., :3]
        inside = ((Y > t[None] + 8 * z) & (x_ > x0) & (x_ < x1)).astype(np.float32); inside = g(inside, (1.2, .3)); o = np.dstack([q, inside]); b = s.belt(z, off, t, flip); b[..., 3] *= ss(24 * z, 13 * z, Y - t[None]) * (x_ > x0) * (x_ < x1); o = over(o, b); edge = f[None] + .55 * line(7, 7 + int(off))[None] + .45 * line(2, 8 + int(off))[None]; o[..., 3] *= np.clip(edge - Y + .5, 0, 1); return o, f, t


def haze(o, k, col=(150, 170, 186)): t = (o[..., :3] @ L)[..., None]; o = o.copy(); o[..., :3] = (o[..., :3] * (1 - .45 * k) + t * .45 * k) * (1 - k) + np.array(col, np.float32) * k; return o


def grade(c, k=1.10): t = (c @ L)[..., None]; return (t + (c - t) * .92) * k * np.array([1.03, 1.0, .98], np.float32)


def upland(wood, c):
    """Moraine upland: flat skyline, belts of wood and a few fields."""
    o = np.zeros((H, W, 4), np.float32); o[..., :3] = 90; fields = np.zeros((H, W), np.float32)
    B = [  # tree line, scale, offset, haze, fields (x0, x1, y, half height)
        (333 + 1.8 * line(120, 1) + .8 * line(18, 2), .11, 30, .56, []), (341 + 3.0 * line(90, 3) + 1.0 * line(14, 4), .15, 200, .46, [(150, 470, 349, 5.0), (980, 1230, 351, 3.2)]), (355 + 3.6 * line(80, 5) + 1.0 * line(16, 6), .21, 90, .35, [(270, 560, 367, 4.4), (1290, 1560, 368, 5.0)]),
        (373 + 4.5 * line(90, 7) + 1.3 * line(20, 8), .29, 330, .26, [(560, 800, 391, 4.5)]), (397 + 5 * line(100, 9) + 1.5 * line(24, 10), .39, 60, .18, [(1010, 1180, 417, 5.5)]), (426 + 5 * line(110, 11) + 2 * line(30, 12), .52, 420, .11, [])]
    for i, (t, z, off, hz, fs) in enumerate(B):
        b = wood.belt(z, off, t.astype(np.float32), i % 2); b[..., :3] = grade(b[..., :3], 1.12) * (1 + .05 * noise((8, 60), 60 + i)[..., None]); o = over(o, haze(b, hz)); fields *= 1 - b[..., 3]
        for x0, x1, y, h in fs:
            u = (x_ - (x0 + x1) / 2) / ((x1 - x0) / 2); half = h * np.sqrt(np.clip(1 - np.abs(u) ** 2.6, 0, 1)) * np.clip(.8 + .45 * line(22, int(x0) + 5), .12, 1.5); d = np.clip(half[None] - np.abs(Y - y - 3 * u[None] - 1.2 * line(26, int(x0) + 6)[None]) + .5 - 1.6 * np.clip(line(3, int(x0) + 7), 0, 2)[None], 0, 1) * (np.abs(u) < 1); col = c[800:900, 300:1300].mean((0, 1)); col = col * .55 + (col @ L) * .45 * np.array([1.0, 1.06, .78]); q = np.broadcast_to(col * 1.10, (H, W, 3)) + 4 * noise((1, 9), int(x1))[..., None]; o = over(o, haze(np.dstack([q, d * .92]).astype(np.float32), hz * .8)); fields = np.maximum(fields, d)
    return o, fields


def lake(c):
    """Tilted lake: every row of the master's water used once, ripples kept, brightness evened out so that no weather is baked in."""
    e = 468; c = g(c, (.75, .9, 0)); s = np.interp(Y[:, 0], [e, 560, 800, 941], [492, 546, 708, 712]); w = cv2.remap(c, 836 + (X - 836) * 1.0, np.repeat(s[:, None], W, 1).astype(np.float32), cv2.INTER_CUBIC); low = g(w, (14, 60, 0)); det = w - low; t = ss(e, 800, Y)[..., None]; col = np.array([120, 142, 152], np.float32) * (1 - t) + np.array([92, 119, 132], np.float32) * t
    big = .8 * noise((5, 90), 21) + .6 * noise((14, 220), 22); return col + det * (.35 + .5 * t) + 2.2 * big[..., None]


def build():
    c, al = master(); wood = Wood(c, al); far, fields = upland(wood, c); end = curve(END, 9) + 1.0 * line(9, 13) + .5 * line(3, 14); far[..., 3] *= Y < end[None] + 4; w = lake(c)
    parts = [wood.mass(TOP_S, FOOT_S, 1056, 1672, ([1056, 1430, 1672], [700, 1100, 1300]), .50, 90, 0), wood.mass(TOP_L, FOOT_L, -1, 801, ([0, 800], [1660, 700]), .74, 210, 1), wood.mass(TOP_R, FOOT_R, 1118, 1673, ([1118, 1672], [690, 1420]), .86, 560, 0)]
    land = np.zeros((H, W, 4), np.float32); land[..., :3] = 90; sp = curve(SPIT_L, 6) + .8 * line(6, 31); tip = np.interp(x_, *zip(*FOOT_L)) - 6; spit = np.clip(sp[None] - Y + .5, 0, 1) * np.clip(Y - tip[None] + .5, 0, 1) * ((x_ > 400) & (x_ < 912))
    refl = np.zeros((H, W), np.float32)      # soft dark band of the wooded shore on the water: shape of the land, not weather
    for (o, f, t), depth in zip(parts, (26, 44, 60)): m = (o[..., 3].max(0) > .5); refl = np.maximum(refl, np.where(m[None], ss(depth, 0, Y - f[None]) * (Y > f[None] - 3), 0) * .55)
    refl = np.maximum(refl, ss(16, 0, Y - end[None]) * .45 * (Y > end[None] - 2)); refl = g(refl, (1.5, 7)) * (1 + .22 * noise((1.2, 16), 33)); w = w * (1 - np.clip(refl, 0, .7)[..., None]) + np.array([46, 63, 62], np.float32) * np.clip(refl, 0, .7)[..., None]
    turf = c[770:930, 60:1600]; tq = cv2.remap(turf, (X * .9 % 1500).astype(np.float32), ((Y - 480) * 3 % 150).astype(np.float32), cv2.INTER_AREA); tl = (g(tq, (.6, 1.6, 0)) @ L)[..., None]; reed = (g(tq, (.6, 1.6, 0)) * .45 + tl * .55 * np.array([1.02, 1.10, .74])) * .95 * (1 + .07 * noise((1, 3), 35))[..., None]
    hz = (.10, .05, .0)
    for i, (o, f, t) in enumerate(parts):
        if i == 1: land = over(land, np.dstack([haze(reed, .06), spit]).astype(np.float32))
        o = o.copy(); o[..., :3] = grade(o[..., :3], 1.12); b = ss(5.5, 1, f[None] - Y) * (.55 + .3 * np.clip(line(16, 40 + i), -1, 1))[None]; o[..., :3] = o[..., :3] * (1 - b[..., None]) + reed * .92 * b[..., None]; land = over(land, haze(o, hz[i]))
    cr = curve(CREST, 40) + 1.6 * line(26, 51) + .7 * line(3, 52); d = Y - cr[None]; near = np.clip(d + .5 + .7 * noise((.5, .9), 53), 0, 1) * (d > -3)
    # meadow of the master laid along the new slope; coarser towards the viewer
    mc = curve([(0, 716), (400, 736), (836, 757), (1250, 776), (1672, 781)], 20); sy = mc[None] + 5 + np.clip(d, 0, 230) * np.interp(x_, [0, 1672], [1.0, .74])[None]; soft = g(c, (.7, .8, 0)); m = cv2.remap(soft + .55 * (soft - g(c, (2.2, 2.2, 0))), X, np.clip(sy, 0, 939).astype(np.float32), cv2.INTER_CUBIC); m = m * (.93 + .10 * ss(0, 160, d))[..., None] * (1 + .035 * noise((16, 60), 54))[..., None] * np.array([.96, 1.0, 1.0], np.float32)
    base_w = Y > end[None]; A = np.clip(Y - end[None] + .5, 0, 1); n = w * (1 - land[..., 3:]) + land[..., :3] * land[..., 3:]; A = np.maximum(A, land[..., 3]); n = n * (1 - near[..., None]) + m * near[..., None]; A = np.maximum(A, near)
    rgba = lambda v, q: (lambda z: np.where(z[..., 3:] == 0, 0, z))(np.dstack([np.clip(v, 4, 246), np.where(q < .02, 0, q) * 255]).round().clip(0, 255).astype(np.uint8)); F, N = rgba(far[..., :3], far[..., 3]), rgba(n, A); im = Image.fromarray(F); im.alpha_composite(Image.fromarray(N)); B = np.array(im); B[B[..., 3] == 0] = 0
    lake_m = (land[..., 3] < .5) & (near < .5) & (N[..., 3] > 127) & base_w; nr = np.where(near < .02, 0, near)
    return dict(base=B, far=F, near=N, occ=dict(back=F[..., 3] / 255., main=N[..., 3] / 255., front=nr), water=lake_m, d=d, crest=cr, land=land[..., 3] * (1 - near), spit=spit * (1 - near), front=near, fields=fields)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum()), 'water_px': int(r['water'].sum())}))
