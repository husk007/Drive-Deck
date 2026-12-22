#!/usr/bin/env python3
"""Shared leaf atlas V2: 64 single autumn leaves, 8x8 cells of 128 px, from four leaf scans by Dmitry Makeev (CC BY-SA 4.0).
The scans are cut from the paper, given autumn pigments (vein and tissue detail stays photographic), bent in 3D, turned and lit."""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_shared_weather import CELL, GRID, cell, smooth

# file part, leaf base (x, y) where the stalk starts, first row of the ruler
SCANS = {'linden-001': ((454, 921), 1165), 'linden-013': ((478, 879), 1160), 'maple-001': ((481, 658), 838), 'maple-029': ((533, 815), 985)}
STALK = {'linden': ('linden-001', (395, 925, 475, 1150)), 'maple': ('maple-001', (466, 662, 494, 832))}
# (blade, blade between veins, margin, veins)
PIGMENT = {'yellow': ((226, 178, 44), (205, 146, 32), (168, 104, 34), (238, 206, 104)), 'gold': ((214, 146, 34), (190, 112, 26), (134, 74, 26), (232, 184, 84)),
           'orange': ((206, 104, 32), (178, 76, 24), (120, 48, 22), (228, 156, 70)), 'red': ((168, 48, 30), (138, 34, 26), (88, 26, 22), (206, 112, 58)),
           'brown': ((142, 92, 50), (116, 72, 40), (78, 48, 30), (168, 122, 76)), 'green-yellow': ((158, 158, 50), (190, 160, 46), (190, 140, 40), (196, 190, 96))}


def noise(rng, shape, s):
    z = ndi.zoom(rng.normal(size=(shape[0] // s + 4, shape[1] // s + 4)), s, order=3)[:shape[0], :shape[1]]; return z / z.std()


def cut(folder, name):
    p = next(folder.glob(f'source-{name}-*.jpg')); v = np.asarray(Image.open(p).convert('RGB')).astype(float) / 255; v = v[:SCANS[name][1]]
    sat = v.max(2) - v.min(2); a = smooth(ndi.gaussian_filter(sat, .7), .13, .27)                    # paper and its grey shadow carry no chroma
    lab, _ = ndi.label(a > .4); big = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:]); fill = ndi.binary_fill_holes(ndi.binary_closing(np.pad(big, 9), iterations=7)[9:-9, 9:-9])
    return v, np.where(ndi.binary_erosion(fill, iterations=3), 1, a * ndi.binary_dilation(big, iterations=2))


def leaves(folder):
    out = {n: cut(folder, n) for n in SCANS}; res = {}
    for n, (v, a) in out.items():
        sp = n.split('-')[0]; src, (x0, y0, x1, y1) = STALK[sp]; (bx, by), _ = SCANS[n]; pad = 260; v = np.pad(v, ((0, pad), (0, 0), (0, 0)), 'edge'); a = np.pad(a, ((0, pad), (0, 0))); st = np.zeros_like(a)
        sv, sa = out[src][0][y0:y1, x0:x1], out[src][1][y0:y1, x0:x1]; (ox, oy), _ = SCANS[src]; yy, xx = by + y0 - oy, bx + x0 - ox; h, w = sa.shape
        if src != n: a[yy:yy + h, xx:xx + w] = np.maximum(a[yy:yy + h, xx:xx + w], sa); st[yy:yy + h, xx:xx + w] = sa * (out[n][1][yy:min(yy + h, out[n][1].shape[0]), xx:xx + w].max() >= 0); v[yy:yy + h, xx:xx + w] = np.where(sa[..., None] > .4, sv, v[yy:yy + h, xx:xx + w])
        else: st[y0:y1, x0:x1] = sa
        res[n] = (v, a, st, (bx, by))
    return res


def paint(leaf, pig, rng):
    v, a, st, _ = leaf; L = v @ [.299, .587, .114]; m = a > .5; wide = ndi.gaussian_filter(L * a, 26) / np.maximum(ndi.gaussian_filter(a, 26), .05); d = np.clip((L - wide) / .11, -1, 1)       # veins and relief of the scan
    edge = np.exp(-ndi.distance_transform_edt(m) / rng.uniform(14, 40)); n1, n2 = noise(rng, a.shape, 110), noise(rng, a.shape, 24); c = [np.array(x, float) for x in PIGMENT[pig]]
    t = lambda x: np.clip(x, 0, 1)[..., None]
    col = c[0] * (1 - t(.5 + .38 * n1)) + c[1] * t(.5 + .38 * n1); col = col * (1 - t(d * .9)) + c[3] * t(d * .9)
    b = t(edge * (.55 + .4 * n1 + .22 * n2)); col = col * (1 - b) + c[2] * b; spots = t((n2 + .5 * n1 - 2.0) * 1.6) * rng.uniform(.3, .9); col = col * (1 - spots) + np.array([74, 46, 28]) * spots
    col *= np.clip(1 + .55 * np.minimum(d, 0) + (L - wide)[..., None][..., 0] * .5, .45, 1.25)[..., None]; s = t(st * 1.2); return col * (1 - s) + (np.array([150, 96, 52]) * (.55 + .9 * L[..., None])) * s


def render(leaf, col, rng, flat):
    """Bent leaf surface under an orthographic camera: z-buffered splat, premultiplied area average."""
    _, a, _, (bx, by) = leaf; ys, xs = np.where(a > .02); R = max(np.ptp(ys), np.ptp(xs)) / 2; cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2; gy, gx = np.mgrid[:a.shape[0], :a.shape[1]]
    u, w = (gx - bx) / R, (gy - cy) / R; roll, bow, tw = rng.uniform(-.9, .9), rng.uniform(-.7, .7), rng.uniform(-.5, .5); wave = noise(rng, a.shape, 190) * .035
    th = roll * u; X = np.where(abs(roll) > .05, np.sin(th) / (roll if abs(roll) > .05 else 1), u); Z = (1 - np.cos(th)) / (roll if abs(roll) > .05 else 1) + bow * w ** 2 * .5 + tw * u * w + wave + .10 * abs(u) * np.sign(roll); P = np.stack([X, w, Z])
    for _ in range(99):
        q, _ = np.linalg.qr(rng.normal(size=(3, 3))); q *= np.sign(np.linalg.det(q))
        if abs(q[2, 2]) > flat: break
    P = np.tensordot(q, P, 1); du, dw = np.gradient(P, axis=2), np.gradient(P, axis=1); N = np.cross(du, dw, axis=0); N /= np.linalg.norm(N, axis=0) + 1e-9; back = N[2] < 0; N = N * np.where(back, -1, 1)
    Lg = np.array([-.40, -.70, .59]); lam = np.tensordot(Lg, N, 1); sh = .50 + .55 * np.clip(lam, 0, 1) + .16 * np.clip(-lam, 0, 1)                      # light from upper left, a little shines through
    c = np.where(back[..., None], col * .62 + np.array([196, 172, 128]) * .30, col) * sh[..., None]; S = 4; n = CELL * S; k = (CELL * .40 * S); m = a > .5                              # hard cut at scan size, soft edge from 4x4 averaging
    px = (P[0] - (P[0][m].min() + P[0][m].max()) / 2) ; py = (P[1] - (P[1][m].min() + P[1][m].max()) / 2); ext = max(np.hypot(px[m], py[m]).max(), .5); k = k * 1.12 / ext
    ix, iy = np.round(px[m] * k + n / 2).astype(int), np.round(py[m] * k + n / 2).astype(int); o = np.argsort(P[2][m]); buf = np.zeros((n, n, 4)); buf[iy[o], ix[o]] = np.dstack([c, np.ones_like(a)])[m][o]
    return buf.reshape(CELL, S, CELL, S, 4).mean((1, 3))


def atlas(folder, seed=22):
    rng = np.random.default_rng(seed); src = leaves(folder); A = np.zeros((CELL * GRID,) * 2); C = np.zeros(A.shape + (3,)) + [150, 100, 50]; cells = []
    lin, map_ = ['yellow', 'gold', 'yellow', 'brown', 'green-yellow', 'gold', 'yellow', 'brown'], ['orange', 'yellow', 'red', 'gold', 'orange', 'yellow', 'brown', 'red']
    for i in range(GRID * GRID):
        r, c = divmod(i, GRID); sp = 'linden' if r in (0, 1, 2, 6) else 'maple'; blur = r >= 6; name = f"{sp}-{('001', '013' if sp == 'linden' else '029')[(i + r) % 2]}"; pig = (lin if sp == 'linden' else map_)[(c + r) % 8]
        pre = render(src[name], paint(src[name], pig, rng), rng, .34 if r % 3 else .62)
        if blur:                                                                        # falling: shutter blur along a slanted path
            d = rng.uniform(-.5, .5); ts = np.linspace(-9, 9, 19); w = 1 + np.cos(np.pi * ts / 9.5); pre = np.tensordot(w / w.sum(), [ndi.shift(pre, (t, t * d, 0), order=1) for t in ts], 1)
        lab, n = ndi.label(pre[..., 3] > .03, np.ones((3, 3)))
        if n > 1: pre = pre * (lab == 1 + np.argmax(np.bincount(lab.ravel())[1:]))[..., None]
        pre[[0, -1]] = 0; pre[:, [0, -1]] = 0; a = pre[..., 3]; sl = np.s_[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL]; A[sl] = a; C[sl] = np.where(a[..., None] > .004, pre[..., :3] / np.maximum(a, .004)[..., None], C[sl]); q = cell(i, a, 'falling' if blur else 'leaf'); q.update(species=sp, pigment=pig, source=name); cells.append(q)
    return C, A, cells


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scans', type=Path, required=True); ap.add_argument('--out', type=Path, required=True); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    C, A, cells = atlas(a.scans); Image.fromarray(np.dstack([C, A * 255]).round().clip(0, 255).astype(np.uint8)).save(a.out / 'leaf_particles.png', optimize=True); (a.out / 'leaf_cells.json').write_text(json.dumps(cells))
