#!/usr/bin/env python3
"""Mazury, Lake Sniardwy from the Luknajno shore BASE V2: repair of the project's own master. No generation, no outside pixels.

1. Magenta key -> true alpha of the forest edge.
2. The near, straight forest with a strip of beach becomes a low far shore: a thin hazy line of land and two wooded headlands, scaled so that trees agree with the horizon and the eye height.
3. Reeds lifted off with their own alpha; continuous water and sand lie under them.
4. The straight beach across the frame becomes two low banks with a curved waterline; the lake runs down to the lower edge between them.
5. Reed islands on the open water, made of the same reeds at the size their distance asks for.
Planes: back = far shore and headlands, main = lake and banks, front = the two near banks. near covers far.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]; SRC = REPO / 'assets/wallpapers/candidates/region-mazury-v2/source_master.png'
H, W = 941, 1672; HOR = 421.; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); L = np.array([.299, .587, .114], np.float32); g = ndi.gaussian_filter
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
SHORE = [(0, 800), (120, 806), (240, 812), (330, 822), (390, 838), (440, 850), (500, 872), (545, 890), (600, 902), (650, 926), (690, 960), (900, 1010), (985, 960), (1030, 930), (1075, 914), (1120, 884), (1165, 856), (1205, 823), (1290, 816), (1400, 814), (1520, 812), (1672, 800)]
BEDS = [  # reed beds on the open water: x0, x1, row of the waterline, density
    (-20, 150, 450, 1.), (90, 262, 455, .9), (-30, 118, 466, 1.), (240, 316, 452, .55), (1050, 1196, 460, .9), (1170, 1262, 466, .8), (1296, 1352, 457, .6), (1420, 1700, 449, 1.), (1530, 1700, 456, .9)]


def noise(s, seed):
    v = g(np.random.default_rng(seed).normal(size=(H, W)), s); return (v / v.std()).astype(np.float32)


def line(s, seed): v = ndi.gaussian_filter1d(np.random.default_rng(seed).normal(size=W + 400), s)[200:-200]; return v / v.std()


def over(dst, src):
    """Straight-alpha source over destination, both float 0-255 / alpha 0-1."""
    a = src[..., 3:]; b = dst[..., 3:]; o = a + b * (1 - a); return np.dstack([(src[..., :3] * a + dst[..., :3] * b * (1 - a)) / np.maximum(o, 1e-4), o])


def tone(c): t = (c @ L)[..., None]; return (c * .5 + t * np.array([1.05, 1.0, .86], np.float32) * .5) * .93      # greyer lake sand


def reeds(c):
    """Reeds of both banks with alpha; colour of water taken out of the edges."""
    lu = c @ L; col = lambda x0, x1: ndi.gaussian_filter1d(np.median(c[:, x0:x1], 1), 6, axis=0); wat = col(560, 1000)[:, None]; warm = (c[..., 0] + c[..., 1]) / 2 - c[..., 2]; w0 = (wat[..., 0] + wat[..., 1]) / 2 - wat[..., 2]
    zone = np.maximum(ss(372, 352, X), ss(1188, 1212, X)) * ss(515, 530, Y); side = np.maximum(ss(300, 200, X), ss(1290, 1400, X))
    dark = np.clip(wat @ L - lu - 14, 0, 60); s = np.maximum(warm - w0 - 7, 0) + .5 * dark + 1.2 * np.maximum(np.abs(c[..., 1] - (c[..., 0] + c[..., 2]) / 2) - 5, 0); a = np.clip(s / 30, 0, 1)
    lab, _ = ndi.label(a > .35, np.ones((3, 3))); n = np.bincount(lab.ravel()); n[0] = 0; a = a * ndi.binary_dilation(n[lab] > 30, iterations=2)
    # on the sand only what is greener, darker or more straw-like than the sand itself
    sd = np.median(c[840:930, 560:1000].reshape(-1, 3), 0); e = c[..., 1] - (c[..., 0] + c[..., 2]) / 2; e0 = sd[1] - (sd[0] + sd[2]) / 2; q = np.maximum(e - e0 - 5, 0) * 2.2 + 1.1 * np.maximum((c[..., 0] - c[..., 2]) - (sd[0] - sd[2]) - 16, 0) + .55 * np.maximum(sd @ L - lu - 26, 0)
    b = np.clip(g(q, .6) / 26, 0, 1); dens = g(b * (Y > 805), (7, 11)); b = np.maximum(b, ss(.62, .84, dens)) * ss(.10, .30, dens); foot = np.interp(X[0], [0, 110, 230, 300, 372, 1205, 1290, 1400, 1520, 1672], [900, 906, 872, 842, 826, 822, 836, 852, 890, 906])[None] + 5 * line(5, 3)[None]; b = b * ss(8, -8, Y - foot)
    k = ss(806, 822, Y); a = a * (1 - k) + b * k; core = ss(.80, .95, g(a, (5, 5))); a = np.maximum(a, core) * zone; old = ss(804, 810, Y) * ss(832, 824, Y) * np.maximum(ss(230, 262, X) * (X < 400), ss(1300, 1272, X) * (X > 1100)); a = a * (1 - old * ss(5, 1, e));      # the old straight waterline goes
    lab, _ = ndi.label(a > .12, np.ones((3, 3))); n = np.bincount(lab.ravel()); n[0] = 0; a = np.where((old > .05) & ~ndi.binary_dilation(n[lab] > 90, iterations=1), 0, a)
    a = np.where(a < .05, 0, a)
    c = c * (1 - (q0 := (ss(46, 18, np.abs(c - sd).max(2)) * ss(800, 815, Y))[..., None])) + tone(c) * q0; sd = tone(sd[None, None])[0, 0]; f = np.clip((c - (1 - a[..., None]) * np.where((Y < 815)[..., None], wat, sd)) / np.maximum(a, .25)[..., None], 0, 235); f[..., 2] = np.minimum(f[..., 2], .5 * (f[..., 0] + f[..., 1]) * .90); return a.astype(np.float32), f.astype(np.float32)


def lake(c, a):
    """Open water: gaps under the reeds from the same rows, then a zoom about the horizon, which keeps the perspective and fills the frame down to its lower edge."""
    o = c.copy(); bad = (ndi.binary_dilation(a > .04, iterations=5) | (X < 372) & (Y > 520) | (X > 1190) & (Y > 520)) * 1.; bad = g(bad, (3, 9)); bad = np.clip(bad * 1.6, 0, 1) * (Y > 505); lo = np.dstack([ndi.gaussian_filter1d(np.median(c[:, 400:1180, i], 1), 5) for i in range(3)])[0]
    x1 = np.where(X < 836, 400 + np.abs((X * 1.0 + 7 * np.sin(Y / 23)) - 372) % 780, 1180 - np.abs(X - 1190 + 7 * np.sin(Y / 19)) % 780); d = cv2.remap(c, x1.astype(np.float32), Y, cv2.INTER_LINEAR); o = o * (1 - bad[..., None]) + d * bad[..., None]
    t = np.arange(H); s = 1 - .345 * ss(520, 941, t.astype(np.float32)); ys = HOR + (t - HOR) * s; ys = np.maximum.accumulate(np.clip(ys, HOR + 1.5, 776)); S = np.repeat(s[:, None], W, 1).astype(np.float32); YS = np.repeat(ys[:, None], W, 1).astype(np.float32)
    w = cv2.remap(o, 836 + (X - 836) * S, YS, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); w[:426] = w[426:432].mean(0)[None] + 1.5 * noise((.6, 6), 8)[:426, :, None]      # the sandy strip is gone
    mist = ss(470, 421, Y)[..., None] * .30; return w * (1 - mist) + np.array([150, 168, 184]) * mist


def shore(c, al):
    """Far line of land and two headlands from the forest of the master."""
    top, bot = 352, 414; F = np.dstack([c[top:bot], al[top:bot] * 255]); F[..., :3] *= F[..., 3:] / 255; out = np.zeros((H, W, 4), np.float32); out[..., :3] = 90
    def strip(z, x0, off, flip, foot, prof, haze, seed):
        nonlocal out
        q = F[:, ::-1] if flip else F; h = max(4, round((bot - top) * z)); w = round(W * z); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA); q = np.concatenate([q, q[:, ::-1]] * 12, 1)[:, off:off + W]; v = np.zeros((H, W, 4), np.float32); yy = foot[None] - (foot[None] - Y - .5) / np.maximum(prof, .02)[None]      # height of the wood along the shore
        m = cv2.remap(q, X, (yy - foot[None] + h - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); a = m[..., 3:] / 255; rgb = m[..., :3] / np.maximum(a, 1e-3); a = a * np.clip(foot[None] - Y + .5, 0, 1)[..., None] * (prof > .06)[None, :, None]
        base = ss(3.2 * z + 1.2, .2, foot[None] - Y)[..., None] * .75; rgb = rgb * (1 - base) + np.array([112, 118, 74]) * (.86 + .10 * line(3, seed)[None, :, None]) * base      # reeds along the foot of the wood
        t = (rgb @ L)[..., None]; rgb = (rgb * (1 - .5 * haze) + t * .5 * haze) * (1 - haze) + np.array([139, 158, 173]) * haze; out = over(out, np.dstack([rgb, a]))
    x = X[0]; strip(.20, 0, 40, 0, np.full(W, 423.9), .95 + .16 * line(70, 21) + .05 * line(6, 22), .62, 23); strip(.27, 0, 420, 1, np.full(W, 424.3), np.clip(ss(1250, 1080, x) * ss(560, 760, x) * (.95 + .12 * line(40, 24)), 0, 1.3), .50, 25)
    strip(.42, 0, 300, 1, 425.2 + .3 * line(60, 26), np.clip(ss(1010, 1270, x) * (.92 + .10 * line(36, 27)), 0, 1.2), .30, 28); strip(.60, 0, 130, 0, 427.2 + .5 * line(60, 29), np.clip(ss(452, 230, x) ** .8 * (.94 + .08 * line(34, 30)), 0, 1.2), .16, 31); strip(.56, 0, 60, 0, 427.0 + .5 * line(60, 32), np.clip(ss(1395, 1560, x) ** .8 * (.94 + .08 * line(34, 33)), 0, 1.2), .17, 34)
    return out


def beds(a, f):
    """Reed islands: whole clumps of the near reeds, their height .6 of the distance between waterline and horizon; a short broken reflection belongs to the plant layer."""
    r = np.random.default_rng(77); P = np.dstack([f * a[..., None], a]); PF = lambda q: q * (np.clip(np.minimum(np.arange(q.shape[1]), np.arange(q.shape[1])[::-1]) / (.30 * q.shape[1]), 0, 1)[None] ** .6 > (1 - np.arange(q.shape[0]) / q.shape[0])[:, None] * .95)[..., None] * np.clip(np.minimum(np.arange(q.shape[1]), np.arange(q.shape[1])[::-1]) / 9, 0, 1)[None, :, None]      # rounded clumps, no cut sides
    parts = [PF(q) for q in (P[572:850, 0:262], P[600:830, 120:300], P[540:850, 1380:1672], P[610:838, 1290:1470], P[575:850, 0:262][:, ::-1], P[540:850, 1380:1672][:, ::-1])]; out = np.zeros((H, W, 4), np.float32)
    for x0, x1, foot, dens in sorted(BEDS, key=lambda b: b[2]):
        h0 = .60 * (foot - HOR); n = int((x1 - x0) / (h0 * .30) * dens)
        for i in np.argsort(r.random(n)):
            u = (i + r.random()) / n; q = parts[r.integers(len(parts))]
            if min(u, 1 - u) < .05: continue
            edge = min(1, .30 + 3.2 * min(u, 1 - u)) * (.86 + .14 * np.sin(u * 17 + foot)); h = h0 * r.uniform(.78, 1.08) * edge; z = h / q.shape[0]; w = max(3, round(q.shape[1] * z * 1.15)); h = max(3, round(h)); v = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA); al = v[..., 3:]; v = np.dstack([v[..., :3] / np.maximum(al, 1e-3), np.clip(al * 1.35, 0, 1)])
            fy = round(foot + r.uniform(-1.5, 1.5)); fx = round(x0 + u * (x1 - x0) - w / 2); m = v[::-1][::2]; k = np.linspace(.50, 0, len(m))[:, None] * (.75 + .25 * np.sin(np.arange(len(m)) * 2.1 + i))[:, None]; m = np.dstack([m[..., :3] * .62 + np.array([44, 56, 60]) * .38, m[..., 3] * k])
            for s, y in ((m, fy), (v, fy - h)):
                xa, xb = max(fx, 0), min(fx + w, W)
                if xb > xa: t = s[:, xa - fx:xb - fx]; out[y:y + len(t), xa:xb] = over(out[y:y + len(t), xa:xb], t)
    return out


SPROUTS = {'a': (1212, 716, 1275, 824), 'b': (318, 736, 350, 822), 'c': (284, 758, 316, 820)}
SPOTS = [('b', 402, 851, 1.0, 0), ('c', 376, 846, .95, 1), ('c', 428, 855, .8, 0), ('a', 466, 868, .78, 1), ('b', 498, 878, .62, 1), ('c', 540, 893, .8, 0), ('c', 566, 900, .55, 1), ('b', 618, 914, .6, 0), ('c', 352, 868, .6, 1), ('b', 300, 886, .5, 0),
         ('a', 1172, 872, .95, 0), ('c', 1126, 888, .85, 1), ('b', 1146, 880, .7, 1), ('c', 1092, 908, .75, 0), ('b', 1062, 922, .62, 1), ('c', 1024, 936, .7, 0), ('c', 1232, 862, .6, 0), ('b', 1300, 880, .5, 1)]      # sprout, foot x, foot y, scale, mirrored


def sprouts(a, f):
    """Single young reeds and sedge tufts of the master repeated along the new waterline."""
    P = np.dstack([f * a[..., None], a]); out = np.zeros((H, W, 4), np.float32)
    for k, x, y, z, flip in sorted(SPOTS, key=lambda s: s[2]):
        x0, y0, x1, y1 = SPROUTS[k]; q = P[y0:y1, x0:x1].copy(); q = q * np.minimum(1, np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]) / 3)[None, :, None] * np.minimum(1, (np.arange(y1 - y0)[::-1] + 1) / 7)[:, None, None]; q = q[:, ::-1] if flip else q
        q = cv2.resize(q.astype(np.float32), None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); h, w = q.shape[:2]; al = np.clip(q[..., 3:], 0, 1); q = np.dstack([np.clip(q[..., :3] / np.maximum(al, .02), 0, 235), al]); X0, Y0 = round(x - w / 2), round(y - h); h = min(h, H - Y0); out[Y0:Y0 + h, X0:X0 + w] = over(out[Y0:Y0 + h, X0:X0 + w], q[:h])
    return out


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); key = np.median(c[:300].reshape(-1, 3), 0); m = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; al = np.where(Y > 420, 1, 1 - np.clip((m - 4) / (key[0] - key[1] - 14), 0, 1)); solid = (al > .97) & (m < 6); j = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); c = np.where(((al < 1) | (m > 6))[..., None] & (Y < 420)[..., None], c[j[0], j[1]], c)
    a, f = reeds(c); water = lake(c, a); far = shore(c, al)
    # continuous sand: clean middle of the old beach, mirrored under both reed beds
    xs = np.where(X < 836, 380 + np.abs(X - 380 + 6 * np.sin(Y / 9)), 1190 - np.abs(X - 1190 + 6 * np.sin(Y / 11))); don = cv2.remap(c, xs.astype(np.float32), np.maximum(Y, 830 + np.abs(Y - 830) % 60).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); k = np.clip(g(ndi.binary_dilation(a > .03, iterations=4) * 1., 3) * 1.5, 0, 1); k = np.maximum.reduce([k, ss(836, 824, Y), ss(372, 330, X), ss(1225, 1270, X)])[..., None]; sand = c * (1 - k) + don * k; sand = tone(sand)
    sl = np.interp(X[0], *zip(*SHORE)); sl = ndi.gaussian_filter1d(sl, 9) + 3.2 * line(13, 41) + 1.2 * line(4, 42); d = Y - sl[None]; land = np.clip(d + .5 + .5 * noise((.6, 2), 43), 0, 1); land = g(land, .5) * (Y > 780); sc = (Y - HOR) / 420
    d[~np.isfinite(d)] = 0; sc = np.maximum(sc, .02); damp = ss(9, 0, d / sc + 3 * noise((3, 14), 44))[..., None]; sand = sand * (1 - .27 * damp * np.array([.92, 1, 1.05])); under = ss(-34, 2, d / sc + 5 * noise((4, 26), 45))[..., None] ** 1.5; bed = g(sand, (2, 3, 0)) * np.array([.86, .93, .90]); water = water * (1 - .58 * under) + bed * .58 * under; rim = np.exp(-((d + 1.6) / 1.1) ** 2)[..., None] * ss(-.6, 1.0, noise((2, 12), 46))[..., None]; water = water + 16 * rim
    near = water * (1 - land[..., None]) + sand * land[..., None]; na = np.clip(Y - 422.6, 0, 1)
    rgba = lambda v, q: np.dstack([np.clip(v, 4, 246), q * 255]).round().clip(0, 255).astype(np.uint8); F = rgba(far[..., :3], np.where(far[..., 3] < .02, 0, far[..., 3]) * (Y < 432)); N = rgba(near, na); F[F[..., 3] == 0] = 0; N[N[..., 3] == 0] = 0
    vis = (far[..., 3] > .97) * (Y >= 422) * (Y < 432); q = np.dstack([N[..., :3], N[..., 3] * (1 - vis * (Y < 428.6))]).round().astype(np.uint8); q[q[..., 3] == 0] = 0; N = q      # waterline of the headlands lies a little nearer than the horizon
    F2 = F.copy(); im = Image.fromarray(F2); im.alpha_composite(Image.fromarray(N)); B = np.array(im); B[B[..., 3] == 0] = 0; bd = beds(a, f); near_ = over(np.dstack([f, a]), sprouts(a, f))
    return dict(base=B, far=F, near=N, occ=dict(back=F[..., 3] / 255., main=N[..., 3] / 255., front=np.where(land < .02, 0, land)), water=(land < .5) & (N[..., 3] > 127), land=land, d=d, reed=near_[..., 3], blade=near_[..., :3], beds=bd, raw=c)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum()), 'water_px': int(r['water'].sum()), 'reed_px': int((r['reed'] > .3).sum())}))
