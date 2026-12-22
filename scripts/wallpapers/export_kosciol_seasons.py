#!/usr/bin/env python3
"""Zyrardow church SPRING, SUMMER, AUTUMN, WINTER: crowns on the TRUNKS anchors, planted raised beds, seasonal rear yard, fallen leaves.

Layout after the 2024 photograph of the square (Madryczlawiek, reference only): large trees beside the church, low hedges, conical evergreens, mixed shrubs.
Tree foliage: ImreKiss, "Tilia cordata, Lipa2009.jpg" (CC BY 3.0). Hedge, conifer, shrubs, dry twigs: Piotr Kozurno's photograph of the Skierniewice palace (CC BY-SA 3.0).
Order: BASE back, trunks_back, crowns_<season>_back, BASE main, BASE front, ground_<season>; the ground layer is already cut out behind lamps, bollards, fountain and fence bars.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, over, save, ss
from export_town_seasons import HAZE, crown, leaf_out, noise, put, season
from export_skierniewice_seasons import CONIFER, CX, CY, EGG_L, EGG_R, GOLD, JUNIPER, on, place, plant, scatter, shade, tint

SEASONS = ('spring', 'summer', 'autumn', 'winter')
# id: specimen, foot x, foot y, height, twig box, haze, tone, autumn turn, mirrored, bend, phase
TREES = {
    'lime_behind_left_house': ('lime', 74, 826, 268, (0, 561, 183, 740), .19, 1.0, .25, True, 34, 2.6),
    'ash_behind_right_house': ('ash', 1536, 826, 312, (1417, 513, 1664, 742), .18, .95, .35, True, 28, 1.0),
    'lime_left_by_church': ('lime', 538, 831, 262, (480, 564, 639, 742), .14, .96, -.25, False, 38, 5.0),
    'lime_right_by_church': ('lime', 1142, 831, 232, (1059, 601, 1196, 752), .14, .98, .30, True, 36, 3.4),
    'lime_left_large': ('lime', 402, 832, 338, (270, 497, 510, 718), .05, 1.0, .05, False, 28, .6),
    'lime_right_large': ('lime', 1262, 832, 356, (1160, 474, 1390, 712), .05, .98, -.15, True, 32, 4.2)}
# bushes behind the fence: foot x, crown height, mirrored, tone, autumn turn, wine-red leaves
BUSHES = {'bush_left_house': (350, 94, False, .86, .2, False), 'bush_left_mid': (466, 81, True, .92, .4, True), 'bush_left_church': (584, 90, False, .88, -.2, False),
          'bush_right_church': (1090, 85, True, .88, .1, False), 'bush_right_mid': (1198, 92, False, .92, .4, True), 'bush_right_house': (1328, 84, True, .86, -.1, False)}
ASH = [(196, 212, 190, 230, True, 30, 2.2), (300, 224, 150, 180, False, 30, 4.1), (130, 286, 230, 240, False, 34, 5.2), (236, 205, 110, 130, False, 24, .9), (148, 280, 130, 170, True, 18, 2.8), (244, 330, 230, 200, True, 28, 1.0)]   # crown parts of the same ash at Skierniewice: foot 214, 690, height 486

# hedges: base line (x, y) along the front soil edge, height at both ends
HEDGES = [([(118, 887.5), (150, 888.5), (384, 888.5), (412, 884), (438, 876.5), (451, 871.5)], 27, 23), ([(1232, 872), (1246, 878), (1268, 884.5), (1296, 888.5), (1420, 888.5), (1560, 888.5)], 23, 27),
          ([(396, 855), (430, 856), (560, 855.5), (584, 852.5)], 11.5, 11.5), ([(1090, 852.5), (1114, 855.5), (1240, 856), (1284, 855)], 11.5, 11.5)]
# shrubs: kind, foot x, foot y, height px, mirrored; painted far to near
SHRUBS = [('egg', 442, 853, 26, False), ('plum', 545, 853, 23, True), ('egg', 1236, 853, 25, True), ('plum', 1130, 853, 23, False),
          ('gold', 300, 864, 33, False), ('plum', 372, 865, 37, True), ('egg2', 436, 865, 31, False), ('gold', 1382, 864, 32, True), ('plum', 1306, 865, 38, False), ('egg', 1246, 866, 31, True),
          ('cone', 166, 880, 92, False), ('egg', 268, 878, 35, True), ('plum', 330, 880, 40, False), ('gold', 394, 878, 33, True),
          ('cone', 1512, 880, 94, True), ('egg2', 1400, 878, 35, False), ('gold', 1346, 880, 36, False), ('plum', 1290, 879, 38, True)]


def yard(far, s):
    """Rear hedge and lawn: recoloured terrain_far.png, which has no bars."""
    c = far[..., :3]; lu = (c @ L)[..., None]; y = np.mgrid[0:H, 0:W][0]; low = ss(821, 824, y)[..., None]; n = noise((H * 3, W), 9, 51)[::3]
    g = ss(.98, 1.05, c[..., 1] / np.maximum(c[..., 0], 1)) * ss(1.10, 1.22, c[..., 1] / np.maximum(c[..., 2], 1)); g = ss(.3, .6, ndi.gaussian_filter(g, 1.2)) * (far[..., 3] / 255.) * (y < 833)
    if s == 'spring': h, w = c * [1.14, 1.20, 1.0] + [6, 8, 1], c * [1.06, 1.16, .96] + [3, 6, 1]
    elif s == 'summer': h, w = c * [1.02, 1.07, .94] + [1, 2, 0], c * [1.02, 1.05, .92]
    elif s == 'autumn': h, w = (c * .85 + lu * .15) * [1.06, .98, .90], (c * .72 + lu * .28) * [1.12, 1.0, .88]
    else: t = (.42 + .2 * ss(-1.4, 1.4, n))[..., None]; h, w = (c * .70 + lu * .30) * [.95, .92, .95], (c * .6 + lu * .4) * [.95, .92, .94] * (1 - t) + lu / 92 * np.array([134, 120, 88]) * t
    return np.dstack([(h * (1 - low) + w * low).clip(0, 255), g * 255])


def strip(c, s, n, seed):
    """Long clipped hedge, 150 px high at photo scale, quilted from full-height stretches of the photographed hedge, so light from above stays right."""
    rng = np.random.default_rng(seed); out = np.zeros((150, n, 3)); best = np.full((150, n), -9.); yy, xx = np.mgrid[0:150, 0:190]
    for x in range(-60, n, 84):
        if s == 'winter':                                                   # leafless: dry twigs photographed beside the hedge, two patches high
            rows = [c[742 + a:742 + a + 75, 190 + b:380 + b][:, ::d] for a, b, d in zip(rng.integers(0, 15, 2), rng.integers(0, 12, 2), rng.choice([-1, 1], 2))]; q = np.vstack(rows) * (1.06 - .42 * (yy / 150.))[..., None] * [1.12, 1.08, 1.08] + 8
        else: a = rng.integers(470, 770); q = c[704:854, a:a + 190][:, ::rng.choice([-1, 1])]
        k = 1 - np.abs(xx - 95) / 95. + .16 * noise((150, 190), 5, int(rng.integers(1 << 30))); a, b = max(x, 0), min(x + 190, n); hit = k[:, a - x:b - x] > best[:, a:b]
        out[:, a:b][hit] = q[:, a - x:b - x][hit]; best[:, a:b][hit] = k[:, a - x:b - x][hit]
    lu = (out @ L)[..., None]; base = ndi.gaussian_filter(lu[..., 0], 26)[..., None]; out = np.maximum(base, 1) ** .8 * 2.7 * (out / np.maximum(lu, 1)) * (1 + (lu - base) / np.maximum(base, 30) * .72); lu = (out @ L)[..., None]
    if s == 'autumn': mx = ss(-1.2, 1.2, noise((150, n), 20, seed + 5))[..., None]; out = lu / 74. * (np.array([116, 88, 34]) * mx + np.array([86, 88, 36]) * (1 - mx))
    elif s != 'winter': out = (lu + (out - lu) * .70) * ([.98, 1.04, 1.] if s == 'spring' else [.88, .97, .98])
    return out.clip(0, 255)


def hedge(c, s, line, h0, h1, seed):
    """The strip bent along the bed edge: ragged clipped top, dark foot, rounded ends."""
    xs, ys = np.array(line, float).T; n = 3; x0, x1 = xs[0], xs[-1]; k = 150 / max(h0, h1); st = strip(c, s, round((x1 - x0) * k) + 40, seed); gh, gw = H * n, W * n
    st = np.dstack([ndi.gaussian_filter(st[..., i], .32 * k / n) for i in range(3)]); X = (np.arange(gw) + .5) / n; base = ndi.gaussian_filter1d(np.interp(X, xs, ys), 8); hh = np.interp(X, [x0, x1], [h0, h1])
    r = hh * .45; e = np.minimum(X - x0, x1 - X); rnd = np.sqrt(np.clip(1 - (1 - np.clip(e / r, 0, 1)) ** 2, 0, 1)); top = base - hh * (.45 + .55 * rnd) * (1 + .035 * noise((gw,), 60, seed + 1))
    a0, a1 = int((ys.min() - max(h0, h1) - 6) * n), int((ys.max() + 4) * n); Y = (np.arange(a0, a1)[:, None] + .5) / n; v = (Y - (base - hh)) / hh; u = np.broadcast_to((X - x0) * k + 20, v.shape)
    rgb = np.dstack([ndi.map_coordinates(st[..., i], [v * 149, u], order=1, mode='nearest') for i in range(3)]); rel = (rgb @ L - ndi.gaussian_filter(rgb @ L, 5)) / 18.
    rag = hh * (.045 * noise(v.shape, 2.0, seed + 2) + .05 * rel.clip(-1.5, 1.5)); d = np.minimum.reduce([Y - top, base - Y + .3, np.broadcast_to(e, v.shape)]) + rag
    rgb *= (1.06 - .46 * ss(.45, 1.0, v))[..., None]; al = ss(-.3, .5, d); full = np.zeros((gh, gw, 4), np.float32); full[a0:a1] = np.dstack([rgb * al[..., None], al * 255])
    q = full.reshape(H, n, W, n, 4).mean((1, 3)).astype(float); q[..., :3] = np.where(q[..., 3:] > .2, q[..., :3] * 255 / np.maximum(q[..., 3:], .2), 0)
    yy, xx = np.mgrid[0:H, 0:W]; b = np.interp(xx[0], xs, ys); sh = np.exp(-((yy - b[None]) / (.07 * h0 + .6)) ** 2) * ss(x0 - 3, x0 + 5, xx) * ss(x1 + 3, x1 - 5, xx); return on(q, np.dstack([np.full((H, W, 3), (24., 20., 16.)), sh * 150]))


def shrubs(c, d, s):
    ev = {'spring': ([1.02, 1.06, .95], .92, 2), 'summer': ([.94, .99, .95], .88, 0), 'autumn': ([.98, .95, .90], .86, 0), 'winter': ([.88, .88, .94], .68, 0)}[s]
    P = {'cone': (c, CONIFER, 1, 30, 4), 'gold': (c, GOLD, 3, 12, 4), 'egg': (d, EGG_L, 5, 8, 2.5), 'egg2': (d, EGG_R, 6, 8, 2.5)}; Q = {k: tint(plant(*z), *ev) for k, z in P.items()}
    q = Q['gold'].copy(); lu = (q[..., :3] @ L)[..., None]                                    # purple-leaved shrub of the square: same photographed leaves, wine-red pigment
    q[..., :3] = lu / 92. * np.array(dict(spring=[118, 62, 60], summer=[98, 56, 58], autumn=[136, 58, 46], winter=[84, 68, 62])[s]); Q['plum'] = q
    for k, m in (('gold', 1.05), ('egg', .92), ('egg2', .92), ('cone', .92)): Q[k] = tint(Q[k], m)
    if s == 'winter':                                                       # deciduous shrubs keep only a thin twiggy mass
        for k in ('plum', 'gold'):
            g = Q[k]; h, w = g.shape[:2]; m = g[..., 3] / 255.; tex = np.vstack([strip(c, s, w, 90 + i) for i in range(h // 150 + 1)])[:h] / (1.06 - .42 * (np.arange(h) % 150) / 150.)[:, None, None]; d1 = ndi.distance_transform_edt(m > .5)
            g[..., :3] = ndi.gaussian_filter(tex, (4, 1.2, 0)) * .35 + tex * .65; g[..., 3] = 255 * (d1 > 0) * ss(0, 3.5, d1 + 5 * noise((h, w), 3, 78) * ss(26, 4, d1)) * (1 - .45 * ss(22, 2, d1))
    box = {k: Image.fromarray((v[..., 3] > 60).astype(np.uint8)).getbbox() for k, v in Q.items()}; o = np.zeros((H, W, 4))
    def add(o, v):
        kind, x, y, h, flip = v; b = box[kind]; k = h / (b[3] - b[1]); mid = (b[0] + b[2]) / 2; wd = (b[2] - b[0]) * k; t = place(Q[kind], k, x + mid * k if flip else x - mid * k, y - b[3] * k, flip=flip)
        t[..., :3] *= (1.03 - .40 * ss(y - .45 * h, y, np.arange(H)))[:, None, None]; return on(t, on(shade(x, y - .5, wd * .56, h * .07 + 1.5, .62), o))
    for v in SHRUBS[:4]: o = add(o, v)
    for n, z in enumerate(HEDGES[2:]): o = on(hedge(c, s, *z, 400 + 10 * n), o)
    for v in SHRUBS[4:]: o = add(o, v)
    for n, z in enumerate(HEDGES[:2]): o = on(hedge(c, s, *z, 430 + 10 * n), o)
    return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--palace', type=Path, required=True); ap.add_argument('--leaves', type=Path, required=True)
    ap.add_argument('--trunks', type=Path); ap.add_argument('--out', type=Path, required=True); ap.add_argument('--ground-only', action='store_true'); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    rd = lambda n: np.asarray(Image.open(a.scene / n).convert('RGBA')).astype(float); lay, box = {}, {}
    if not a.ground_only:
        sp = crown(Image.open(a.photo)); tr = np.asarray(Image.open((a.trunks or a.scene) / 'trunks_back.png'))[..., 3] / 255.
        for n, (tid, (kind, fx, fy, h, (x0, y0, x1, y1), haze, tone, turn, flip, amp, ph)) in enumerate(TREES.items()):
            k = h / 486.; parts = [(fx, fy - h * 1.005, h * .80, h * .665, flip, amp, ph)] if kind == 'lime' else [(fx - (x - 214) * k, fy + (y - 690) * k, w * k, t * k, not f, q, p) for x, y, w, t, f, q, p in ASH]   # the ash is mirrored
            full = np.zeros((H, W, 4))
            for prt in parts: full = over(full, put(sp, *prt))
            tw = np.zeros((H, W)); tw[y0:y1, x0:x1] = tr[y0:y1, x0:x1]; own = full[..., 3:] / 255.; tw *= ss(30, 14, ndi.distance_transform_edt(own[..., 0] < .5))
            full = leaf_out(full, tw, sp, parts[0], y1, 250 + n); al = full[..., 3] / 255.; loc = ndi.gaussian_filter((full[..., :3] @ L) * al, 7) / np.maximum(ndi.gaussian_filter(al, 7), .05)
            full[..., :3] *= 1 + (np.clip((74 / np.maximum(loc, 20)) ** .85, .55, 1.6)[..., None] - 1) * (1 - own)
            for s in SEASONS[:3]:
                v = season(full, s, 310 + 7 * n, turn); v[..., :3] = v[..., :3] * tone * (1 - haze) + HAZE * haze; lay[s] = over(lay[s], v) if s in lay else v
            box[tid] = [int(z) for z in Image.fromarray((full[..., 3] > 25).astype(np.uint8)).getbbox()]
        low = np.clip(833 - np.arange(H)[:, None], 0, 1); under = {s: np.zeros((H, W, 4)) for s in lay}
        for n, (tid, (x, h, flip, tone, turn, red)) in enumerate(BUSHES.items()):
            full = over(put(sp, x, 834 - h, h * 1.66, h, flip, 34 + 3 * n, 1.3 * n), put(sp, x + (14 if flip else -14), 834 - h * .74, h * 1.40, h * .74, not flip, 30, 2.1 * n + 1))      # leaves down to the ground
            for s in lay:
                v = season(full, s, 400 + 7 * n, turn); v[..., :3] *= tone
                if red: v[..., :3] = (np.maximum(v[..., :3] @ L, 1) / 92.)[..., None] ** .7 * np.array(dict(spring=[104, 70, 58], summer=[84, 56, 54], autumn=[116, 60, 42])[s])
                v[..., :3] = v[..., :3] * .92 + HAZE * .08; v[..., 3] *= low[:, 0][:, None]; under[s] = over(under[s], v)
            box[tid] = [int(z) for z in Image.fromarray((full[..., 3] * low > 25).astype(np.uint8)).getbbox()]
        for s, v in lay.items(): save(over(v, under[s]), a.out / f'crowns_{s}_back.png')
    base, far, arch, near = rd('base_reference.png'), rd('terrain_far.png'), rd('architecture.png')[..., 3] / 255., rd('terrain_near.png'); front = rd('occlusion_front.png')[..., 3] / 255.; main = rd('occlusion_main.png')[..., 3] / 255.
    yy = np.mgrid[0:H, 0:W][0]; solid = arch * front * ((near[..., 3] < 128) & (yy < 926)); solid = solid * (ndi.binary_opening(solid > .5, np.ones((3, 3))) | (solid < .5)); keep = 1 - solid                     # lamps, bollards and fountain stand before the plants
    ph = Image.open(a.palace).convert('RGB'); c = np.asarray(ph.crop((CX, CY, CX + 1020, CY + 880))).astype(float); d = np.asarray(ph.crop((900, 1660, 1660, 1860))).astype(float)
    at = Image.open(a.leaves).convert('RGBA'); lab, _ = ndi.label(np.asarray(at)[..., 3] > 30); warm = lambda q: (lambda v: v[..., 1][v[..., 3] > 200].mean() / v[..., 0][v[..., 3] > 200].mean())(np.asarray(q).astype(float))
    lv = [q for q in (at.crop((b[1].start, b[0].start, b[1].stop, b[0].stop)) for b in ndi.find_objects(lab) if min(b[0].stop - b[0].start, b[1].stop - b[1].start) > 24) if warm(q) > .5]
    brick = ndi.binary_dilation((near[..., 0] - near[..., 2] > 42) & (near[..., 3] > 0), np.ones((3, 5))); pave = (near[..., 3] > 250) & ~brick & ~ndi.binary_dilation(solid > .3, np.ones((3, 9)))
    rng = np.random.default_rng(63); spots = []
    for x0, x1, y0, y1, n, k in [(340, 598, 843, 851, 210, 3.6), (1082, 1336, 843, 851, 190, 3.6), (110, 330, 853, 862, 90, 4.4), (1340, 1560, 853, 862, 90, 4.4), (100, 470, 916, 928, 120, 7.), (1210, 1575, 916, 928, 120, 7.), (460, 640, 858, 900, 45, 5.4), (1050, 1215, 858, 900, 45, 5.4), (0, 1672, 860, 936, 170, 6.6)]:
        for _ in range(n):
            x, y = rng.uniform(x0, x1), y0 + (y1 - y0) * rng.beta(1, 1.6)
            if pave[int(y), min(int(x), W - 1)] and pave[min(int(y) + 3, H - 1), min(int(x) + 5, W - 1)] and x < W - 10: spots.append((x, y, k * rng.uniform(.75, 1.25)))
    turf = [(rng.uniform(338, 1336), rng.uniform(823, 831), 3.0) for _ in range(620)]; turf = [t for t in turf if t[0] < 602 or t[0] > 1076]
    for s in SEASONS:
        y = yard(far, s)
        if s == 'autumn': f = scatter(lv, sorted(turf, key=lambda v: v[1]), 65, .5, .3); m = f[..., 3:] / 255.; y[..., :3] = y[..., :3] * (1 - m) + f[..., :3] * m
        g = np.dstack([(base[..., :3] + y[..., :3] - far[..., :3]).clip(0, 255), y[..., 3] * (1 - main) * (1 - front)])       # painted last: only what shows between the bars
        if s == 'autumn': g = on(scatter(lv, sorted(spots, key=lambda v: v[1]), 64, .42, .45), g)
        b = shrubs(c, d, s); b[..., 3] *= keep; save(on(b, g), a.out / f'ground_{s}.png')
    print(json.dumps(dict(crowns=box, fallen_leaves=len(spots))))
