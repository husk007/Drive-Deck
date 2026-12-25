#!/usr/bin/env python3
"""Walbrzych, Ksiaz Castle TRUNKS, SPRING, SUMMER, AUTUMN, WINTER: closed broadleaf canopy over the bare woods of BASE, boughs of these woods as a separate layer, leaves on the far hills, creepers and shrubs of the terraces.

Layout after small previews of the same view (looked at only): a dense wood that climbs to the feet of the terraces and leaves the arches open; spruces stay dark between the crowns. Species of the sprites are generic.
Order: BASE back, crowns_<season>_back (far hills), BASE main, BASE front, trunks_front, crowns_<season>_front, ground_<season>. Every crown is cut out behind the spruces that stand nearer.
Bough structure that carries the leaves: Horst Bechtel, PanRedaktor (CC BY-SA 4.0). Leaves: ImreKiss (CC BY 3.0). Woods, spruces and creepers: own master.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_walbrzych_base_v2 as R
from export_mszczonow_trunks import H, W, L, bend, lime, over, place, save, ss
from export_pkin_seasons import tree
from export_town_seasons import HAZE, crown, noise, season
from export_town_trunks import HAZE as BARK_HAZE, LIME_MARKS
from export_wiskitki_trunks import ASH_MARKS, K, ash

SEASONS = ('spring', 'summer', 'autumn', 'winter')
X, Y = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float)); g = ndi.gaussian_filter
SIZE = lambda y: 64 + 150 * np.clip((y - 590) / 330., 0, 1.35)                 # tree height at a given foot row
KEEP = [(1262, 585, 1326, 652)]                                                 # bare crag that stays visible
VAR = [('lime', 11), ('ash', 12), ('lime', 13), ('lime', 14), ('ash', 15), ('lime', 16), ('lime', 17), ('ash', 18), ('lime', 19), ('lime', 20)]
VH, FX, FY = 300., 836., 640.                                                   # size and foot of the prepared variants


def evergreen(c, own, lo=-4):
    """Spruces, creepers and shrubs of BASE (greener than red), smooth."""
    d = c[..., 1] - c[..., 0]; m = ss(lo, lo + 9, g(d, 1.6)) * (Y > 430) * (g(c, (1, 1, 0)).max(2) < 150); m = ndi.binary_opening(m > .5, np.ones((3, 3))); lab, n = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0; m = sz[lab] > 260; m = ndi.binary_closing(np.pad(m, 9, mode='edge'), np.ones((3, 3)), 3)[9:-9, 9:-9]; return g(ndi.binary_fill_holes(m) * 1., .8) * (own > 1)


def spires(c, ev, own):
    """Whole spruces of the wood, gaps between their branches closed; low shrubs of the slope left out."""
    m = ndi.binary_closing(np.pad((np.maximum(ev, evergreen(c, own, -11)) > .5) & (own == 3), 12, mode='edge'), np.ones((5, 5)), 2)[12:-12, 12:-12]; m = ndi.binary_opening(m, np.ones((7, 7))); lab, n = ndi.label(m); out = np.zeros(m.shape, bool)
    for i, b in enumerate(ndi.find_objects(lab), 1):
        h, w = b[0].stop - b[0].start, b[1].stop - b[1].start
        if h > 58 and h > .95 * w and not (b[0].stop < 625 and b[1].start > 900 and b[1].start < 1260) and (lab[b] == i).sum() > 1100 and (b[0].start > 505): out[b] |= lab[b] == i
    return np.maximum(g(ndi.binary_fill_holes(out) * 1., .9), 0)


def stand(base, own, ex, ev):
    """Feet of the wood: rows from the terraces to the lower edge, tops kept below the visible foot of the castle."""
    rng = np.random.default_rng(3107); feet = np.where(own == 2, Y, 0).max(0); crest = np.where(own == 1, Y, 0).max(0); x = X[0]; lim = np.where((x > 378) & (x < 1392), np.maximum(feet - 5, 0), crest - 12); lim = np.maximum(ndi.maximum_filter1d(lim, 9), 470)
    # near the round tower and the crag of the right terrace the wood starts lower
    out = []; y = 600.
    while y < 1075:
        h = SIZE(y); x0 = rng.uniform(-.4, .4) * h
        while x0 < W + .4 * h:
            fx, fy = x0 + rng.uniform(-.13, .13) * h, y + rng.uniform(-.09, .09) * h; hh = h * rng.uniform(.84, 1.20); a, b = int(np.clip(fx - .30 * hh, 0, W - 1)), int(np.clip(fx + .30 * hh, 1, W)); top = lim[a:max(b, a + 1)].max()
            if fy - hh < top: hh = fy - top
            ok = hh > .60 * h and not any(fx + .36 * hh > k[0] and fx - .36 * hh < k[2] and fy - hh < k[3] and fy > k[1] for k in KEEP)
            if ok: out.append([round(float(fx), 1), round(float(fy), 1), round(float(hh), 1)])
            x0 += h * rng.uniform(.50, .66)
        y += h * .27
    return sorted(out, key=lambda t: t[1])


def spruces(ev):
    """Row of the lowest branch for every spruce, so that crowns can pass behind or in front of it."""
    lab, n = ndi.label(ev > .5); d = np.zeros((H, W))
    for i, b in enumerate(ndi.find_objects(lab), 1): d[b] = np.where(lab[b] == i, b[0].stop, d[b])
    i = ndi.distance_transform_edt(lab == 0, return_distances=False, return_indices=True); return d[i[0], i[1]]


def paste(dst, sp, x, y, h, flip, sx, cut):
    """Area-averaged copy of a prepared variant (premultiplied crop, foot row and column known)."""
    q, fx, fy = sp; k = h / VH; q = q[:, ::-1] if flip else q; fx = q.shape[1] - fx if flip else fx; x0, y0 = int(np.floor(x - fx * k * sx)) - 1, int(np.floor(y - fy * k)) - 1; w, hh = int(np.ceil(q.shape[1] * k * sx)) + 3, int(np.ceil(q.shape[0] * k)) + 3; n = 3
    M = np.float32([[k * sx * n, 0, (x - fx * k * sx - x0) * n], [0, k * n, (y - fy * k - y0) * n]]); s = max(.36 / k, .01); v = cv2.warpAffine(cv2.GaussianBlur(q, (0, 0), s) if k < .8 else q, M, (w * n, hh * n), flags=cv2.INTER_LINEAR); v = cv2.resize(v, (w, hh), interpolation=cv2.INTER_AREA)
    a0, b0, a1, b1 = max(y0, 0), max(x0, 0), min(y0 + hh, H), min(x0 + w, W)
    if a1 <= a0 or b1 <= b0: return None
    v = v[a0 - y0:a1 - y0, b0 - x0:b1 - x0]; v = v * cut[a0:a1, b0:b1, None]; dst[a0:a1, b0:b1] = v + dst[a0:a1, b0:b1] * (1 - v[..., 3:] / 255.); return (b0, a0, b1, a1), v[..., 3]


def woods(c, s, m, far):
    """Leaves over the bare woods: colour laid on the own light and dark of the picture."""
    lu = c @ L; k0 = (c.max(2) > 0) * 1.; loc = g(lu * k0, 9) / np.maximum(g(k0, 9), .1); rel = (lu / np.maximum(loc, 20)).clip(.5, 1.6); big = noise((H, W), (7, 12), 2741) if far else noise((H, W), (16, 22), 2742); n = big[..., None]
    col = {'spring': np.array([116, 136, 84.]) + n * [10, 6, 4], 'summer': np.array([70, 96, 56.]) + n * [6, 6, 2], 'autumn': np.array([158, 114, 58.]) + n * [9, -5, -3]}[s] * (1. if far else .62 + .38 * ss(600, 530, Y)[..., None])
    air = ss(520, 415, Y)[..., None] * .34; col = col * (1 - air) + np.array([136, 148, 146.]) * air
    return np.dstack([(col * rel[..., None]).clip(0, 235), m * {'spring': .74, 'summer': .90, 'autumn': .84}[s] * 255])


def creeper(c, s, m):
    lu = (c @ L)[..., None]; n = noise((H, W), (5, 7), 2751)[..., None]
    if s == 'spring': o = c * [1.0, 1.12, .84] + [4, 10, 0]
    elif s == 'summer': o = c * [.80, 1.0, .74]
    elif s == 'autumn': t = ss(-.4, 1.2, n); o = c * [1.06, .98, .86] * (1 - t) + lu * np.array([1.62, .86, .56]) * t
    else: o = (c * .55 + lu * .45) * [.98, .94, .88]
    return np.dstack([o.clip(0, 235), m * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); C = D / 'candidates'
    ap.add_argument('--scene', type=Path, default=D / 'scenes/walbrzych-ksiaz'); ap.add_argument('--lime', type=Path, default=C / 'mszczonow-trunks-v1-20261222/source-lime-bechtel-cc-by-sa-4.0-960.jpg'); ap.add_argument('--ash', type=Path, default=C / 'wiskitki-trunks-v1-20261222/source-ash-panredaktor-cc-by-sa-4.0-1920.jpg'); ap.add_argument('--photo', type=Path, default=C / 'grodzisk-seasons-v1-20261222/source-lime-crown-imrekiss-cc-by-3.0-960.jpg')
    ap.add_argument('--anchors', type=Path); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    m0, own, ex = R.build(); base = m0.astype(float); c = base[..., :3]; al = base[..., 3] / 255.; ev = evergreen(c, own); near = (own == 3) * 1.; tall = spires(c, ev, own); bottom = spruces(tall); lf = crown(Image.open(a.photo))
    s = np.pad(lime(Image.open(a.lime)), ((90, 0), (120, 120), (0, 0))); q = np.pad(ash(Image.open(a.ash)), ((0, 0), (160, 160), (0, 0))); k = 1236 / (1700 * K); p = q.copy(); p[..., :3] *= p[..., 3:] / 255.; size = (round(q.shape[1] * k), round(q.shape[0] * k)); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize(size, Image.BOX if k < .5 else Image.LANCZOS)) for i in range(4)]).clip(0, 255)
    p[..., :3] = (p[..., :3] * 255 / np.maximum(p[..., 3:], 1)).clip(0, 255); fy = 1752 * K * k; pad = round(1334 - fy); p = np.pad(p, ((max(pad, 0), 40), (0, 0), (0, 0))); SP = dict(lime=(s, (593, 1334)), ash=(p, ((716 * K + 160) * k, fy + max(pad, 0))))
    # prepared variants: one bough structure and its three leafy states each
    leafy = {m: [] for m in SEASONS[:3]}
    def crop(v): v = v.astype(np.float32); v[..., :3] *= v[..., 3:] / 255.; ys, xs = np.nonzero(v[..., 3] > 2); y0, y1, x0, x1 = max(ys.min() - 2, 0), ys.max() + 3, max(xs.min() - 2, 0), xs.max() + 3; return v[y0:y1, x0:x1].copy(), FX - x0, FY - y0
    for i, (kind, sd) in enumerate(VAR):
        r = np.random.default_rng(sd); src, foot = SP[kind]; b = (r.uniform(22, 36), r.uniform(160, 260) if kind == 'lime' else r.uniform(280, 330), r.uniform(0, 6), r.uniform(-24, 24)); v = place(bend(src, *b), foot, VH / 1236., 1.06 if kind == 'ash' else 1.16, (FX, FY), False); v[..., 3] = 255 * (1 - (1 - v[..., 3] / 255.) ** 1.5)
        full = tree(lf, v[..., 3] / 255., i, ('front', i, None, kind, FX, FY, VH, False, 0, 1.12 if kind == 'lime' else 1.02, b))
        for m in SEASONS[:3]: leafy[m].append(crop(season(full, m, 3300 + 7 * i, r.uniform(-.9, 1.0))))
    T = stand(base, own, ex, ev); rng = np.random.default_rng(3109); front = {m: np.zeros((H, W, 4), np.float32) for m in SEASONS[:3]}; anchors = []; back = {}
    veg = near * (1 - np.maximum(ev, tall))
    keep = np.zeros((H, W)); 
    for x0, y0, x1, y1 in KEEP: keep[y0:y1, x0:x1] = 1
    rock = g(keep, 2.5) * ss(74, 100, g(c @ L, 2.5))
    for m in SEASONS[:3]: u = woods(c, m, veg * np.where((X > 378) & (X < 1246), ss(0, 10, Y - np.where(own == 2, Y, 0).max(0)[None]), 1) * (1 - rock) * al, False); u[..., :3] *= u[..., 3:] / 255.; front[m][:] = u; back[m] = woods(c, m, (own == 1) * (1 - .75 * ss(-6, 4, g(c[..., 1] - c[..., 0], 1.6))) * al, True)
    last = -99
    for n, (x, y, h) in enumerate(T):
        i = int(rng.integers(len(VAR))); i = (i + 1) % len(VAR) if i == last else i; last = i; flip = bool(rng.random() < .5); sx = rng.uniform(.95, 1.16); cut = (1 - tall * np.clip((bottom + .95 * h - y) / 6 + .5, 0, 1)) * (1 - rock); cut = cut * np.where(own == 2, np.clip((Y - (y - h) + 3) / 3, 0, 1), 1) * (own > 0)
        far = np.clip((760 - y) / 190, 0, 1); e = dict(id=f'tree_{n + 1}', kind='korona nad lasem z mastera', planting_zone='zbocze pod tarasami' if y < 700 else 'las w dolinie', specimen=VAR[i][0], layer='trunks_front.png', trunk_foot_xy=[x, y], height_px=h, mirrored=flip)
        e['crown_center_xy'] = [round(x, 1), round(y - .62 * h, 1)] if y - .62 * h < H and 0 <= x < W else None; anchors.append(e); tone = rng.uniform(.80, 1.08) * (1 - .10 * far); hue = rng.normal(0, .045)
        for m in SEASONS[:3]:
            sp, fx, fy2 = leafy[m][i]; t = np.array([1 + hue, 1, 1 - .6 * hue], np.float32) * tone * {'spring': 1.0, 'summer': .90, 'autumn': .96}[m]; v = sp.copy(); v[..., :3] = np.minimum(v[..., :3] * t, v[..., 3:] * .94); hz = .13 * far; v[..., :3] = v[..., :3] * (1 - hz) + v[..., 3:] / 255. * HAZE.astype(np.float32) * hz
            # shade at the foot of a crown that stands between others
            v[..., :3] *= (1.16 - .62 * ss(.10, .80, np.arange(v.shape[0]) / fy2))[:, None, None].astype(np.float32); paste(front[m], (v, fx, fy2), x, y, h, flip, sx, cut)
    un = lambda v: np.dstack([v[..., :3] * 255 / np.maximum(v[..., 3:], 1), v[..., 3]])
    lu = c @ L; hat = lu - ndi.grey_opening(lu, (7, 7)); stem = ss(5, 26, hat) * near * (1 - np.maximum(ev, tall)) * (1 - rock) * (Y > 500); tr = np.dstack([c, stem * 255 * al]); tr[..., 3][tr[..., 3] < 12] = 0; save(tr, o / 'trunks_front.png'); hill = ev * (1 - tall) * ss(652, 636, Y) * (own > 1) * (1 - (X > 612) * (X < 866) * (Y > 530)) * (Y > 470) * (X > 420) * ((X < 1230) | (Y > 532)); bush = R.poly([(432, 472), (506, 472), (510, 545), (470, 575), (424, 560), (424, 510)], 1.5) * ss(-2, 14, g(c[..., 0] - c[..., 2], 2) - 12) * ss(118, 92, g(c @ L, 1.5)); hill = np.maximum(hill, bush * al)
    for m in SEASONS:
        gr = creeper(c, m, hill); sp = np.maximum(tall, ev * (own == 3) * (1 - hill) * (Y < 548)); needles = (c * .75 + (c @ L)[..., None] * .25) * {'spring': [.90, 1.14, .84], 'summer': [.92, 1.12, .76], 'autumn': [.90, 1.05, .76], 'winter': [.94, 1.02, .94]}[m]; gr = over(np.dstack([needles, sp * 255]), gr)
        if m != 'winter': f = un(front[m]); f[..., 3][f[..., 3] < 4] = 0; save(f, o / f'crowns_{m}_front.png'); save(back[m], o / f'crowns_{m}_back.png'); gr[..., 3] *= 1 - f[..., 3] / 255.
        gr[..., 3] *= 1 - tr[..., 3] / 255.; gr[..., 3][gr[..., 3] < 3] = 0; save(gr, o / f'ground_{m}.png')
    if a.anchors: a.anchors.write_text(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(dict(trees=len(anchors), stems_px=int((tr[..., 3] > 127).sum()), spruce_px=int((ev > .5).sum()), creeper_px=int((hill > .5).sum()))))
