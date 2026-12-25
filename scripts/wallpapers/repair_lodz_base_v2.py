#!/usr/bin/env python3
"""Lodz Manufaktura BASE V2: bounded repair of the field-batch-v1 master. Own project pixels only: no generation, no photo pixels.

1. Roof line: green/magenta chroma-key residue and saw-tooth alpha removed, zinc edges.
2. Bare shrubs leave the planters (vegetation belongs to TRUNKS/seasons); facade behind them is cloned from the same master.
3. The market's water channel: three shallow basins with brick kerbs beside the finishing building, in the perspective of the
   master's paving. Kerb brick tones are sampled from the master facade, ripples from the project's own Gdansk water layer,
   the static facade reflection from the master itself. No sky, sun or weather is baked into the water.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

H, W = 941, 1672
LUM = np.array([.299, .587, .114])
YY, XX = np.mgrid[0:H, 0:W].astype(float)
box = lambda x0, y0, x1, y1, f=1.: np.clip(np.minimum.reduce([XX - x0 + f, x1 - XX + f, YY - y0 + f, y1 - YY + f]) / f, 0, 1)


def skyline(a):
    al = a[..., 3]; al[al < 20] = 0
    lab, n = ndi.label(al > 0); al[(ndi.sum(al > 0, lab, range(n + 1)) < 400)[lab]] = 0
    spire = box(1073, 270, 1085, 322) > 0
    s = np.clip((ndi.gaussian_filter(al / 255, 1.25) - .5) * 2.6 + .42, 0, 1) * 255
    zone = (YY < 660) & ~spire & (ndi.maximum_filter(al, 5) > 0) & (ndi.minimum_filter(al, 7) < 255) & (XX > 3) & (XX < W - 4) & (YY > 3)
    c = a[..., :3]; inside = ndi.distance_transform_edt(al >= 250); keep = inside >= 1.6
    idx = ndi.distance_transform_edt(~keep, return_distances=False, return_indices=True)
    edge = (YY < 660) & ~keep & ~spire & (ndi.maximum_filter(al, 5) > 0); c[edge] = c[idx[0], idx[1]][edge]
    al[zone] = s[zone]
    near = (YY < 660) & (al > 0) & (ndi.distance_transform_edt(ndi.binary_dilation(al > 0, iterations=1)) < 13)
    g = c[..., 1] - (c[..., 0] + c[..., 2]) / 2; L = c @ LUM
    brick = c[..., 0] > c[..., 2] * 1.3
    w = near & ~brick & ((g > 1.5) | (g < -5)); w = ndi.gaussian_filter(w.astype(float), .7) * (near & ~brick)
    a[..., :3] = c * (1 - w[..., None]) + np.minimum(L, 150)[..., None] * np.array([.93, 1., 1.09]) * w[..., None]
    c = a[..., :3]; olive = near & brick & (c[..., 1] > c[..., 0] * .72); L = c @ LUM
    c[olive] = L[olive][:, None] * np.array([1.45, .88, .70])
    side = (XX > 1132) & (XX < 1232) & near & (c[..., 0] > c[..., 2] * 1.3) & (c[..., 1] > c[..., 0] * .6)      # yellowed right-hand brick arrises
    c[..., 1] = np.where(side, c[..., 0] * .58, c[..., 1]); c[..., 2] = np.where(side, np.maximum(c[..., 2], c[..., 0] * .30), c[..., 2])
    c[spire & (al > 0)] = (c @ LUM)[spire & (al > 0)][:, None] * np.array([.95, 1., 1.07])


def shrubs(a):
    m = a[..., :3].copy()
    def put(mask, sx, sy):
        s = np.dstack([ndi.map_coordinates(m[..., i], [sy, sx], order=3, mode='nearest') for i in range(3)])
        a[..., :3] = a[..., :3] * (1 - mask[..., None]) + s * mask[..., None]
    # piers and windows are vertical: whole courses/panes from the clean wall above
    for (b, dy) in (((681, 716, 740, 741), 28), ((842, 717, 884, 738), 28), ((1045, 718, 1075, 735), 29)): put(box(*b), XX, YY - dy)
    # sill and plinth: exact translation of the facade plane to a neighbouring bay
    for d, dx, yv, b in ((.00025, 6, 728, (681, 740, 740, 761.8)), (.00013, -5.5, 722, (842, 737, 884, 756.8)), (-.000248, 0, 728, (1045, 733, 1075, 748))):
        t = 1 / np.maximum(1405 - XX, 1); t2 = np.maximum(t + d, 1e-5); put(box(*b), 1405 - 1 / t2 + dx, yv + (YY - yv) * t / t2)
    # first shrub: window foot, brick pier, downpipe, stone plinth
    put(box(206, 703, 230, 751), XX, YY - 61)
    put(box(206, 751, 230, 760), XX - 32, YY + 1.2)
    put(box(206, 760, 232, 783), XX - 45, YY + 2.6)
    put(box(230.5, 703, 279, 761), XX, YY - 52); put(box(279, 703, 292, 751.5), XX, YY - 52); put(box(291, 716, 303, 738), XX, YY - 27)
    put(box(232, 761, 281, 783), XX - 184, YY - 7.8)
    put(box(281, 750, 285, 782), XX - 4, YY - 74)


# paving camera: ground coordinates in metres (u to the left, v away from the viewer, h up); origin = near right corner of the channel
VP, VX = np.array([1405, 713, 1.]), np.array([-5500, 713, 1.])
S0 = 146.
M = np.column_stack([VX * S0 / 6360, VP / 13., np.array([0, -S0, 0]), np.array([862, 903, 1.])])
POOLS = [(0, 8.6), (11.0, 23.5), (26.0, 35.0)]
UW, RIM, HR, HW, SS = 3.3, .38, .27, .09, 3


def face(p0, e1, l1, e2, l2):
    """Coverage and plane coordinates of the parallelogram p0 + s*e1 + t*e2 (metres)."""
    P = M @ np.column_stack([list(e1) + [0], list(e2) + [0], list(p0) + [1]]); inv = np.linalg.inv(P)
    c = [(P @ np.array([s, t, 1])) for s in (0, l1) for t in (0, l2)]; xs = [q[0] / q[2] for q in c]; ys = [q[1] / q[2] for q in c]
    x0, x1, y0, y1 = int(max(min(xs) - 2, 0)), int(min(max(xs) + 3, W)), int(max(min(ys) - 2, 0)), int(min(max(ys) + 3, H))
    y, x = np.mgrid[y0 * SS:y1 * SS, x0 * SS:x1 * SS]; q = np.stack([(x + .5) / SS - .5, (y + .5) / SS - .5, np.ones(x.shape)], 0)
    r = np.tensordot(inv, q, 1); s, t = r[0] / r[2], r[1] / r[2]
    return (slice(y0 * SS, y1 * SS), slice(x0 * SS, x1 * SS)), (s >= 0) & (s <= l1) & (t >= 0) & (t <= l2), s, t


def bricks(s, t, bl, bt, tone, rng, mort=.009, bond=.5):
    row = np.floor(t / bt).astype(int); ss = s + (row % 2) * bl * bond; col = np.floor(ss / bl).astype(int)
    k = rng.integers(0, len(tone), (97, 1009)); base = tone[k[row % 97, col % 1009]]
    fu, fv = (ss % bl), (t % bt); d = np.minimum(np.minimum(fu, bl - fu), np.minimum(fv, bt - fv))
    m = np.clip((d - mort / 2) / .004, 0, 1)[..., None]
    return base * m + np.array([124, 104, 92.]) * (1 - m)


def channel(a, ripple):
    rng = np.random.default_rng(11)
    src = a[120:430, 60:140, :3].reshape(-1, 3); l = src @ LUM; src = src[(src[:, 0] > src[:, 2] * 1.9) & (l > 72) & (l < 128)]
    tone = src[rng.integers(0, len(src), 600)]; tone = tone * .75 + tone.mean(0) * .25; tone = tone * .84 + (tone @ LUM)[:, None] * .16; tone *= rng.uniform(.8, 1.1, (600, 1))
    grain = ndi.gaussian_filter(rng.normal(size=(H * SS, W * SS)), 1.1); grain *= 5 / grain.std(); stain = ndi.gaussian_filter(rng.normal(size=(H * SS // 4 + 1, W * SS // 4 + 1)), (3, 9)); stain = np.kron(stain / stain.std() * 7, np.ones((4, 4)))[:H * SS, :W * SS]
    big = np.repeat(np.repeat(a[..., :3], SS, 0), SS, 1); water = np.zeros((H * SS, W * SS), bool); foot = water.copy()
    # contact shade on the paving
    inv = np.linalg.inv(M[:, [0, 1, 3]]); q = np.tensordot(inv, np.stack([XX, YY, np.ones_like(XX)], 0), 1); u, v = q[0] / q[2], q[1] / q[2]; vis = (q[2] > 0) & (YY > 745)
    for v0, v1 in POOLS:
        dd = np.hypot(np.maximum(np.maximum(-u, u - UW), 0), np.maximum(np.maximum(v0 - v, v - v1), 0)); k = np.where(vis, .42 * np.exp(-dd / .11) + .16 * np.exp(-dd / .5), 0)
        big *= 1 - np.repeat(np.repeat(k, SS, 0), SS, 1)[..., None]
    # static reflection: facade mirrored at its foot, broken vertically by the ripples
    fy = 812 - .0576 * XX; my = np.clip(2 * fy - YY + 6, 0, H - 1)
    refl = np.dstack([ndi.gaussian_filter(ndi.map_coordinates(ndi.gaussian_filter(a[..., i], (3, 1.2)), [my, XX], order=1), (3.5, .8)) for i in range(3)])
    rip = np.repeat(np.repeat(ripple, SS, 0), SS, 1)
    def paint(f, fn, isw=False):
        sl, k, s, t = f; big[sl][k] = fn(s, t, sl)[k]; water[sl] = np.where(k, isw, water[sl]); foot[sl] |= k
    tile = lambda s, t, sl, c, sh: np.array(c, float) * (sh + (grain[sl] + stain[sl])[..., None] / 260)
    for v0, v1 in POOLS[::-1]:
        L, r = v1 - v0, RIM
        def wat(s, t, sl):
            yy = np.mgrid[sl][0] / SS; fr = np.clip((yy - 745) / 160, 0, 1)[..., None]
            deep = np.array([106, 142, 158.]) * (1 - fr) + np.array([92, 137, 155.]) * fr
            R = np.repeat(np.repeat(refl[sl[0].start // SS:sl[0].stop // SS, sl[1].start // SS:sl[1].stop // SS], SS, 0), SS, 1)
            c = deep * (.62 + .1 * fr) + R * (.30 - .1 * fr); shade = 1 - .28 * np.exp(-(UW - 2 * r - s) / .22) - .22 * np.exp(-(L - 2 * r - t) / .3)
            return (c + rip[sl][..., None] * np.array([.95, 1.03, 1.06])) * shade[..., None]
        paint(face((r, v0 + r, HW), (1, 0, 0), UW - 2 * r, (0, 1, 0), L - 2 * r), wat, True)
        wall = lambda s, t, sl: tile(s, t, sl, (108, 152, 172), .92) * (.74 + .3 * np.clip((t + .02) / (HR - HW), 0, 1))[..., None]
        paint(face((UW - r, v0 + r, HW), (0, 1, 0), L - 2 * r, (0, 0, 1), HR - HW), wall)
        paint(face((r, v1 - r, HW), (1, 0, 0), UW - 2 * r, (0, 0, 1), HR - HW), wall)
        # kerb: brick on edge on top, stretcher courses on the outer faces
        top = lambda s, t, sl: (bricks(t, s, .19, .083, tone, np.random.default_rng(5), bond=0) * 1.12 + (grain[sl] + stain[sl])[..., None])
        out = lambda sh: lambda s, t, sl: (bricks(s, HR - t, .26, .09, tone, np.random.default_rng(9)) + (grain[sl] + stain[sl])[..., None]) * (sh * (.72 + .28 * np.clip(t / .12, 0, 1)))[..., None] if np.ndim(sh) else (bricks(s, HR - t, .26, .09, tone, np.random.default_rng(9)) + (grain[sl] + stain[sl])[..., None]) * sh * (.72 + .28 * np.clip(t / .12, 0, 1))[..., None]
        paint(face((0, v1 - r, HR), (1, 0, 0), UW, (0, 1, 0), r), top)
        for u0 in (UW - r, 0): paint(face((u0, v0, HR), (0, 1, 0), L, (1, 0, 0), r), lambda s, t, sl: top(s, t, sl))
        paint(face((0, v0, HR), (1, 0, 0), UW, (0, 1, 0), r), top)
        paint(face((0, v0, 0), (0, 1, 0), L, (0, 0, 1), HR), out(.86)); paint(face((0, v0, 0), (1, 0, 0), UW, (0, 0, 1), HR), out(.74))
    shr = lambda z: z.reshape(H, SS, W, SS, -1).mean((1, 3))
    a[..., :3] = np.where((shr(foot.astype(float)) > 0) | (YY[..., None] > 745), shr(np.clip(big, 0, 255)), a[..., :3])
    return shr(water.astype(float))[..., 0], shr(foot.astype(float))[..., 0]


def build(m, ripple):
    a = m.astype(float); skyline(a); shrubs(a); w, f = channel(a, ripple)
    a[a[..., 3] < 6] = 0; a[..., 3][a[..., 3] > 250] = 255
    return a.round().clip(0, 255).astype(np.uint8), w, f


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('far', 'architecture', 'near', 'water-texture', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); im = Image.new('RGBA', (W, H))
    for p in (q.far, q.architecture, q.near): im.alpha_composite(Image.open(p).convert('RGBA'))
    t = np.array(Image.open(q.water_texture).convert('RGB')).astype(float)[785:941] @ LUM; t = t - ndi.gaussian_filter(t, (14, 30))
    R = np.zeros((H, W)); R[745:901] = t * .75; R[901:] = t[-40:] * .75
    o, w, f = build(np.array(im), R); Image.fromarray(o).save(q.out / 'master.png', optimize=True)
    for n, v in (('water', w), ('channel', f)): Image.fromarray((v * 255).round().astype(np.uint8)).save(q.out / f'{n}.png', optimize=True)
    al = o[..., 3]; print(json.dumps({'first_visible_row': int(np.where(al.max(1) > 0)[0][0]), 'transparent': int((al == 0).sum()), 'partial': int(((al > 0) & (al < 255)).sum()), 'water_pixels': int((w > .5).sum())}))
