#!/usr/bin/env python3
"""Warsaw, Palace of Culture SPRING, SUMMER, AUTUMN, WINTER: crowns on the TRUNKS anchors, low shrub planting in the bed, seasonal lawns, fallen leaves.

Layout after two photographs by Cybularny (reference only): the square with young trees and low hedge blocks (14.06.2025), mature trees before the city blocks (4.04.2018).
Tree foliage: ImreKiss, "Tilia cordata, Lipa2009.jpg" (CC BY 3.0). Shrub rows and dry twigs: Piotr Kozurno's photograph of the Skierniewice palace (CC BY-SA 3.0).
Order: BASE back, trunks_back, crowns_<season>_back, BASE main, BASE front, trunks_front, crowns_<season>_front, ground_<season>.
The ground layer is painted last and is already cut out behind trees and lamps; front trees are cut out behind nearer lamps.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_kosciol_seasons import strip
from export_mszczonow_trunks import H, W, L, over, save, ss
from export_skierniewice_seasons import CX, CY, on, scatter
from export_town_seasons import HAZE, crown, leaf_out, noise, put, season
from export_town_trunks import SCENES, lamps_before

SEASONS = ('spring', 'summer', 'autumn', 'winter')
TURN = dict(lime_city_a=.2, ash_city_b=.5, lime_city_c=-.2, lime_city_d=.1, ash_city_e=.4, lime_city_f=-.1, lime_city_g=.3, lime_city_h=-.1,
            lime_lawn_far=.35, lime_lawn_mid=-.2, ash_lawn_mid=.5, lime_lawn_left=.05, lime_round_far=-.15, lime_round_mid=.3, ash_round_near=.35,
            lime_lawn_far_b=-.3, ash_lawn_mid_b=.6, lime_lawn_mid_c=-.35, ash_lawn_left_b=.45, ash_round_far_b=.55, lime_round_mid_b=-.4)
# crown parts of the ash: centre x, top y, width, height relative to the foot, in units of tree height
ASH = [(-.02, -.99, .36, .48, True, 30, 2.2), (.17, -.95, .30, .37, False, 30, 4.1), (-.17, -.83, .42, .46, False, 34, 5.2), (.05, -1.0, .23, .27, False, 24, .9), (-.12, -.84, .27, .35, True, 18, 2.8), (.08, -.76, .44, .42, True, 28, 1.0)]
ROWS = 9                                                                   # shrub rows of the bed, far to near


def tree(sp, tr, n, t):
    """One crown as neutral summer foliage: photographed crown parts plus leaves on the twigs that reach past them."""
    layer, tid, _, kind, fx, fy, h, flip, haze, sx, b = t
    if kind == 'lime': parts = [(fx, fy - h * 1.005, h * .80 * sx, h * .70, not flip, 34, .6 + 1.7 * n)]
    else: m = -1 if flip else 1; parts = [(fx + m * x * h * sx, fy + y * h, w * h * sx, k * h, f ^ flip, q, p) for x, y, w, k, f, q, p in ASH]
    full = np.zeros((H, W, 4))
    for p in parts: full = over(full, put(sp, *p))
    r = .62 * h; x0, x1 = max(int(fx - r), 0), min(int(fx + r), W); y0, y1 = max(int(fy - 1.05 * h), 0), int(fy - .30 * h)
    tw = np.zeros((H, W)); tw[y0:y1, x0:x1] = tr[y0:y1, x0:x1]; own = full[..., 3:] / 255.; tw *= ss(.11 * h + 3, .05 * h + 1, ndi.distance_transform_edt(own[..., 0] < .5))
    full = leaf_out(full, tw, sp, parts[0], y1, 550 + n); al = full[..., 3] / 255.; loc = ndi.gaussian_filter((full[..., :3] @ L) * al, 7) / np.maximum(ndi.gaussian_filter(al, 7), .05)
    full[..., :3] *= 1 + (np.clip((74 / np.maximum(loc, 20)) ** .85, .55, 1.6)[..., None] - 1) * (1 - own); return full


def lawns(near, s, lamp):
    """All turf of BASE front, recoloured by season."""
    c = near[..., :3].copy(); solid = near[..., 3] > 128; y = np.arange(H)[:, None]
    halo = ndi.binary_dilation(lamp > .1, np.ones((1, 17))) & solid & (y > 730) & (y < 762) & (c[..., 1] - c[..., 2] > 28) & (c[..., 0] - c[..., 1] > 3)   # orange matte rim beside the lamp posts
    c[halo] = (c[halo] @ L)[:, None] * [.99, 1.075, .56]; r, g, b = (c[..., i] for i in range(3))
    m = (g - b > 14) & (g > r - 8) & solid; m = ndi.binary_closing(np.pad(m, 9, mode='edge'), np.ones((3, 5)), 2)[9:-9, 9:-9] & (g - b > 13) & (g > r - 18) & solid
    lab, _ = ndi.label(m, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; m = np.isin(lab, np.flatnonzero(sz > 60))
    big = np.pad(lab == sz.argmax(), 12, mode='edge'); big = ndi.binary_closing(big, np.ones((3, 3)), 3); big[-9:, 12 + np.flatnonzero(big[-14]).min():] = 1; big[-120:, -9:] = 1      # bare patches inside the large lawn belong to it
    m = m | (ndi.binary_fill_holes(big)[12:-12, 12:-12] & solid & (lamp < .1) & (g - b > 13))
    m = m | (ndi.binary_fill_holes(np.pad(m, ((0, 9), (0, 9)), constant_values=1) & np.pad(np.ones_like(m), ((0, 9), (0, 9)), constant_values=1))[:-9, :-9] & solid & (y > 756) & (np.arange(W) > 860))
    a = ndi.gaussian_filter(m * 1., .6); lu = (c @ L)[..., None]; n1, n2 = noise((H * 3, W), 26, 21)[::3], noise((H * 3, W), 7, 22)[::3]
    if s == 'spring': o = c * [1.0, 1.08, .92] + [2, 5, 0]
    elif s == 'summer': o = c * [.92, 1.02, .88]
    elif s == 'autumn': t = ss(-1.2, 2.2, n1 + .5 * n2)[..., None]; o = (c * .75 + lu * .25) * [1.04, .97, .92]; o = o * (1 - .45 * t) + lu / 96 * np.array([128, 108, 62]) * .45 * t
    else: t = (.34 + .24 * ss(-1.4, 1.4, n1 + .6 * n2))[..., None]; o = (c * .62 + lu * .38) * [.94, .92, .95] * (1 - t) + lu / 96 * np.array([122, 110, 82]) * t
    return np.dstack([o.clip(0, 255), a * 255]), m


def row(c, s, xs, foot, hh, seed):
    """One shrub row in perspective: photographed foliage wrapped along the foot line, ragged top, dark gap at the foot."""
    n = 3; X = (np.arange(W * n) + .5) / n; base = np.interp(X, xs, foot); h = np.interp(X, xs, hh); u = np.cumsum(150 / h) / n; u -= u[0]
    st = strip(c, s, int(u[-1]) + 60, seed); st = np.dstack([ndi.gaussian_filter(st[..., i], .30 * 150 / hh.mean() / n) for i in range(3)])
    prof = noise((W * n,), 11, seed + 1) * .5 + noise((W * n,), 34, seed + 2) * .5; top = base - h * (1 + .09 * prof); a0, a1 = int((foot - 1.3 * hh).min() * n), min(int((foot.max() + 3) * n), H * n)
    Y = (np.arange(a0, a1)[:, None] + .5) / n; v = (Y - top) / (base - top); rgb = np.dstack([ndi.map_coordinates(st[..., i], [v * 149, np.broadcast_to(u, v.shape)], order=1, mode='nearest') for i in range(3)])
    lu = rgb @ L; rel = (lu - ndi.gaussian_filter(lu, 5)) / 18.; rag = h * (.06 * noise(v.shape, 2.4, seed + 3) + .06 * rel.clip(-1.5, 1.5)); d = np.minimum(Y - top, base - Y + .3) + rag
    rgb *= (1.14 - .62 * ss(.12, .75, v))[..., None]; al = ss(-.3, .6, d); full = np.zeros((H * n, W * n, 4), np.float32); full[a0:a1] = np.dstack([rgb * al[..., None], al * 255])
    q = full.reshape(H, n, W, n, 4).mean((1, 3)).astype(float); q[..., :3] = np.where(q[..., 3:] > .2, q[..., :3] * 255 / np.maximum(q[..., 3:], .2), 0); return q


def bed(c, near, s, lamp):
    """Low shrub block filling the empty bed; the rows behind the lamp are cut by it, the nearer ones hide its foot."""
    rgb = near[..., :3]; lu = rgb @ L; yy, xx = np.mgrid[0:H, 0:W]; soil = (lu < 92) & (rgb[..., 0] - rgb[..., 2] > 5) & (yy > 758) & (yy < 906) & (xx < 655); soil = ndi.binary_opening(ndi.binary_closing(soil, np.ones((5, 5))), np.ones((3, 5)))
    lab, _ = ndi.label(soil); soil = lab == np.bincount(lab.ravel())[1:].argmax() + 1; cols = np.arange(8, 640, 8); cols = [x for x in cols if soil[:, x].sum() > 2 and not 396 < x < 434]
    lo = np.array([np.flatnonzero(soil[:, x]).max() for x in cols], float); lo = np.minimum.accumulate(ndi.median_filter(lo, 5)); hi = np.array([np.flatnonzero(soil[:, x]).min() for x in cols], float); hi = np.full(len(cols), np.median(hi[:40]))
    xs = np.array(cols, float); xs = np.r_[0, xs]; lo, hi = np.r_[lo[0] + 2, lo], np.r_[hi[0], hi]; o = np.zeros((H, W, 4)); size = lambda y: (y - 725) * .40                                   # shrubs about 0.7 m high under eye level 1.7 m
    for i in range(ROWS):
        t = ((i + .9) / ROWS) ** 1.55; foot = hi + (lo - 2.5 - hi) * t + 3 * (1 - t); hh = size(foot).clip(5); r = row(c, s, xs, foot, hh, 700 + 13 * i)
        if s == 'winter': g = (r[..., :3] @ L)[..., None]; k = np.where(g > 82, 82 + (g - 82) * .62, g) / np.maximum(g, 1); r[..., :3] = (g + (r[..., :3] - g) * .72) * k          # no glaring cut stems
        if s == 'autumn': g = (r[..., :3] @ L)[..., None]; r[..., :3] = (g + (r[..., :3] - g) * .74) * .93
        end = xs[-1] - 14 - 5 * i; r[..., 3] *= ss(end, end - 9, xx + 5 * noise((H, W), 4, 800 + i)); r[..., 3] *= 1 - lamp * (np.interp(414, xs, foot) < 795)
        gap = np.exp(-((yy - np.interp(xx[0], xs, foot)[None]) / (.10 * np.interp(xx[0], xs, hh)[None] + .8)) ** 2) * ss(end, end - 14, xx) * (1 - lamp * (np.interp(414, xs, foot) < 795)); o = on(r, on(np.dstack([np.full((H, W, 3), (22., 18., 14.)), gap * 170]), o))
    return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--palace', type=Path, required=True); ap.add_argument('--leaves', type=Path, required=True)
    ap.add_argument('--trunks', type=Path); ap.add_argument('--out', type=Path, required=True); ap.add_argument('--ground-only', action='store_true'); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    rd = lambda p: np.asarray(Image.open(p).convert('RGBA')).astype(float); T = a.trunks or a.scene; near = rd(a.scene / 'terrain_near.png'); tr = {l: rd(T / f'trunks_{l}.png')[..., 3] / 255. for l in ('back', 'front')}; box, lay = {}, {}
    trees = SCENES['warszawa-pkin']
    if not a.ground_only:
        sp = crown(Image.open(a.photo))
        for n, t in enumerate(trees):
            layer, tid, fy, haze = t[0], t[1], t[5], t[8]; full = tree(sp, tr[layer], n, t)
            if layer == 'front': full[..., 3] *= 1 - lamps_before(a.scene, fy)
            al = full[..., 3] / 255.; lu = full[..., :3] @ L; rel = (lu - ndi.gaussian_filter(lu * al, 6) / np.maximum(ndi.gaussian_filter(al, 6), .02)) / 26.
            airy = ss(-1.75, -.75, rel + .45 * noise((H, W), 1.3, 900 + n) + .40 * noise((H, W), max(3., .05 * t[6]), 930 + n))        # sky and boughs show in the dark gaps of the young crowns
            for s in SEASONS[:3]: v = season(full, s, 510 + 7 * n, TURN[tid]); v[..., 3] *= airy if s == 'summer' else 1; v[..., :3] = v[..., :3] * (1 - haze) + HAZE * haze; lay[s, layer] = over(lay[s, layer], v) if (s, layer) in lay else v
            box[tid] = [int(z) for z in Image.fromarray((full[..., 3] > 25).astype(np.uint8)).getbbox()]
        for (s, l), v in lay.items(): save(v, a.out / f'crowns_{s}_{l}.png')
    lamp = lamps_before(a.scene, 0); c = np.asarray(Image.open(a.palace).convert('RGB').crop((CX, CY, CX + 1020, CY + 880))).astype(float)
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float))
    lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    rng = np.random.default_rng(71); spots = []; turf = lawns(near, 'autumn', lamp)[1]; gy = near[..., 3] > 250
    for _, tid, _, _, fx, fy, h, *_ in [t for t in trees if t[0] == 'front']:                 # leaves lie under and around every tree, sizes follow the ground perspective
        for _ in range(int(60 + .9 * h)):
            x, y = fx + rng.normal(0, .55 * h), fy + rng.normal(0, .10 * h + 2) + .03 * h
            if 3 < x < W - 12 and 738 < y < H - 6 and gy[int(y), int(x)]: spots.append((x, y, np.clip((y - 725) * .115, 1.6, 9) * rng.uniform(.75, 1.25)))
    while len(spots) < 1500:
        x, y = rng.uniform(0, W - 12), 748 + 186 * rng.beta(1, 1.7)
        if gy[int(y), int(x)] and (turf[int(y), int(x)] or rng.uniform() < .35): spots.append((x, y, np.clip((y - 725) * .075, 1.6, 12) * rng.uniform(.75, 1.25)))
    BENCH = [(120, 262, 730, 760), (878, 986, 726, 750), (1186, 1246, 728, 752)]; spots = [q for q in spots if not any(x0 < q[0] + 4 and q[0] < x1 and y0 < q[1] + 3 and q[1] < y1 for x0, x1, y0, y1 in BENCH)]
    tf = rd(T / 'trunks_front.png'); w = tf[..., 3:] / 255.; body = np.clip((w - .55) / .35, 0, 1)                         # contact shadows are repeated on the recoloured turf, stems stay clear
    for s in SEASONS:
        g = lawns(near, s, lamp)[0]
        if s == 'autumn': g = on(scatter(lv, sorted(spots, key=lambda z: z[1]), 72, .42, .45), g)
        g[..., :3] = g[..., :3] * (1 - w) + tf[..., :3] * w; g[..., 3:] *= 1 - body; g[..., 3] *= 1 - lamp
        save(on(bed(c, near, s, lamp), g), a.out / f'ground_{s}.png')
    print(json.dumps(dict(crowns=box, fallen_leaves=len(spots))))
