#!/usr/bin/env python3
"""Shared weather V3: fog_far, fog_near, rain_fine, rain_heavy, snow_particles, hail_particles.

Fog and rain use the pixels of the recovered project masters (recovered-qa-2026-11-27). Snow uses photographed crystals
by Wilson A. Bentley (public domain): tilted in 3D, clumped into aggregates and defocused. Hail is a shaded relief render.
Fog wraps horizontally, rain wraps on both axes; snow and hail are 8x8 atlases of 128 px cells. No sky, scene or ground.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

CELL, GRID = 128, 8


def save(out, name, rgb, a):
    a = np.clip(a * 255, 0, 255).round()
    rgb = np.broadcast_to(np.asarray(rgb, float), a.shape + (3,))
    Image.fromarray(np.dstack([rgb, a]).round().clip(0, 255).astype(np.uint8)).save(out / f'{name}.png', optimize=True)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def fog(master):
    m = np.asarray(master.convert('L')).astype(float) / 255; m = np.clip(m - .012, 0, 1); m /= np.percentile(m, 99.7); H, W = m.shape
    x = np.arange(W); w = smooth(np.minimum(x, W - 1 - x), W * .10, W * .34)[None]           # 0 at the sides, where the half-rolled copy is continuous
    wrap = lambda v, o: v * w + np.roll(o, W // 2, 1) * (1 - w)
    blur = lambda v, sy, sx: ndi.gaussian_filter(v, (sy, sx), mode=('constant', 'wrap'))
    wide = ndi.zoom(m, (1, 1.45), order=1); part = lambda x0: wide[:, x0:x0 + W]                 # two different, stretched parts: the tile shows no half-width echo
    f = m[:, ::-1]; near = wrap(m, ndi.shift(part(0)[:, ::-1], (12, 0), order=1)); far = wrap(part(wide.shape[1] - W), ndi.shift(f, (-14, 0), order=1))
    near = .62 * near + .38 * blur(near, 14, 60)
    far = .40 * blur(far, 3, 5) + .60 * blur(far, 30, 110)
    y = np.arange(H)[:, None]; env = smooth(y, 4, 90) * (1 - smooth(y, H - 90, H - 6))
    return np.clip(far * env / far.max(), 0, 1) * .74, np.clip(near * env / np.percentile(near, 99.9), 0, 1) * .80


def rain(master):
    m = np.asarray(master.convert('L')).astype(float) / 255; m = np.clip(m - .02, 0, 1)
    lab, n = ndi.label(ndi.binary_dilation(m > .02, iterations=2)); st = []
    for i, b in enumerate(ndi.find_objects(lab)):
        if b[0].start < 2 or b[1].start < 2 or b[0].stop > m.shape[0] - 2 or b[1].stop > m.shape[1] - 2: continue
        s = m[b] * (lab[b] == i + 1)
        if s.shape[0] > 34 and s.max() > .12: st.append(np.pad(s / s.max(), 3))
    def tile(seed, count, length, peak, N=1024):
        r = np.random.default_rng(seed); t = np.zeros((N, N)); g = int(np.ceil(count ** .5))
        for j in range(count):                                                # jittered grid: even cover without visible rows
            s = st[r.integers(len(st))]; L = length[0] + (length[1] - length[0]) * r.random() ** 1.8; k = L / s.shape[0]
            big = Image.fromarray((s * 255).astype(np.uint8)).resize((max(4, round(s.shape[1] * k)), max(6, round(L))), Image.LANCZOS)
            v = np.asarray(big).astype(float) / 255; v = v / v.max() * peak * (.35 + .65 * (L - length[0]) / (length[1] - length[0])) * r.uniform(.75, 1)
            py = int(((j // g) + r.uniform(-.6, 1.6)) * N / g); px = int(((j % g) + r.uniform(-.6, 1.6)) * N / g)
            iy = (py + np.arange(v.shape[0])) % N; ix = (px + np.arange(v.shape[1])) % N; t[np.ix_(iy, ix)] = 1 - (1 - t[np.ix_(iy, ix)]) * (1 - v)
        return t
    return tile(11, 620, (16, 46), .50), tile(12, 520, (34, 120), .78), len(st)


def crystals(photo):
    g = np.asarray(photo.convert('L')).astype(float) / 255; out = []
    # centres and half sizes measured on the 1124x1437 plate; the frame numbers lie outside the circles
    for cx, cy, r in ((139, 137, 128), (556, 141, 122), (964, 139, 131), (139, 521, 138), (557, 522, 135), (967, 523, 152), (150, 903, 153), (560, 898, 168), (969, 896, 129), (145, 1285, 115), (560, 1272, 162), (970, 1273, 114)):
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; ang = np.arctan2(yy, xx); rad = np.hypot(yy, xx)
        v = ndi.map_coordinates(g, [cy + yy, cx + xx], order=1, cval=0); v[rad > r] = 0
        num = (yy > r * .80) & (abs(xx) < 44)                                  # printed number, if it reaches into the circle
        v[num] = 0; solid = ndi.gaussian_filter((v > .16).astype(float), .8)
        out.append((np.clip(.35 * solid + .85 * v, 0, 1), r))
    return out


def tilted(c, r, size, rng):
    """Crystal of `size` px seen under a random 3D orientation, area averaged."""
    q = rng.normal(size=(3, 3)); q, _ = np.linalg.qr(q); p = q[:2, :2]; det = np.linalg.det(p)
    if abs(det) < .22: return tilted(c, r, size, rng)
    S = 3; n = int(size * S * 1.1) | 1; yy, xx = (np.mgrid[:n, :n] - n // 2) * 2 * r / (size * S); inv = np.linalg.inv(p)
    lod = max(.01, r * 2 / (size * S) * .45); src = ndi.gaussian_filter(c, lod)
    v = ndi.map_coordinates(src, [inv[0, 0] * yy + inv[0, 1] * xx + r, inv[1, 0] * yy + inv[1, 1] * xx + r], order=1, cval=0)
    n3 = n // S * S; return v[:n3, :n3].reshape(n // S, S, n // S, S).mean((1, 3)) * (.7 + .3 / max(abs(det), .4) * .6)


def snow(photo, seed=5):
    rng = np.random.default_rng(seed); cs = crystals(photo); A = np.zeros((CELL * GRID,) * 2); cells = []
    for i in range(GRID * GRID):
        kind = 'crystal' if i < 16 else 'aggregate' if i < 48 else 'defocused'; t = np.zeros((CELL, CELL)); shade = 0
        parts = 1 if kind == 'crystal' else rng.integers(5, 15); spread = 0 if parts == 1 else rng.uniform(13, 22); ax = rng.uniform(.6, 1); th = rng.uniform(0, np.pi)
        for _ in range(parts):
            size = rng.uniform(62, 92) if parts == 1 else rng.uniform(22, 46); v = tilted(*cs[rng.integers(12)], size, rng); u = rng.normal(size=2) * spread * np.array([ax, 1]) * .8
            u = np.clip(np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]) @ u, -27, 27); n = v.shape[0]; y, x = (CELL // 2 + u - n / 2).round().astype(int); t[y:y + n, x:x + n] = 1 - (1 - t[y:y + n, x:x + n]) * (1 - np.clip(v, 0, 1) * .85)
        t = ndi.gaussian_filter(t, .7 if kind != 'defocused' else rng.uniform(3.5, 7)); yy, xx = np.mgrid[:CELL, :CELL] - 63.5; t *= 1 - smooth(np.hypot(yy, xx), 52, 60)
        lab, _ = ndi.label(t > .04); big = 1 + np.argmax(ndi.sum(t, lab, range(1, lab.max() + 1))); t *= ndi.gaussian_filter((ndi.binary_dilation(lab == big, iterations=2)).astype(float), .7)      # one connected flake per cell
        t *= .95 / t.max(); r, c = divmod(i, GRID); A[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = t; cells.append(cell(i, t, kind))
    return A, cells


def cell(i, t, kind):
    r, c = divmod(i, GRID); ys, xs = np.where(t > .05); w = t / t.sum(); yy, xx = np.mgrid[:CELL, :CELL]
    return {'index': i, 'x': c * CELL, 'y': r * CELL, 'width': CELL, 'height': CELL, 'kind': kind, 'pivot': [round(float((xx * w).sum()), 1), round(float((yy * w).sum()), 1)],
            'content_box': [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)]}


def hail(seed=9):
    rng = np.random.default_rng(seed); A = np.zeros((CELL * GRID,) * 2); C = np.zeros(A.shape + (3,)) + [214, 224, 232]; cells = []; S = 2; n = CELL * S
    L = np.array([-.42, -.72, .55]); L /= np.linalg.norm(L); hv = L + [0, 0, 1]; hv /= np.linalg.norm(hv)
    yy, xx = (np.mgrid[:n, :n] - n / 2 + .5) / S
    for i in range(GRID * GRID):
        kind = 'pellet' if i < 40 else 'lumpy' if i < 56 else 'falling'; R = rng.uniform(27, 38); e = rng.uniform(.78, .98); th = rng.uniform(0, np.pi)
        u, v = np.cos(th) * xx + np.sin(th) * yy, (-np.sin(th) * xx + np.cos(th) * yy) / e; ang = np.arctan2(v, u); rad = np.hypot(u, v); amp = .035 if kind != 'lumpy' else .085
        lim = R * (1 + sum(amp / k ** .7 * rng.normal() * np.cos(k * ang + rng.uniform(0, 6.3)) for k in range(2, 8))); q = np.clip(rad / lim, 0, 1)
        nz = lambda s: (lambda z: z / z.std())(ndi.gaussian_filter(rng.normal(size=(n, n)), s * S))
        h = np.sqrt(np.clip(1 - q ** 2, 0, 1)) * R + amp * 12 * nz(5) + .22 * nz(1.6); gy, gx = np.gradient(ndi.gaussian_filter(h, 1.2 * S), 1 / S); N = np.dstack([-gx, -gy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
        dif = np.clip(N @ L, 0, 1); spec = np.clip(N @ hv, 0, 1) ** 46; core = 1 - smooth(q, .25, .95); milk = np.clip(.5 + .16 * nz(4) + .06 * nz(1.2), 0, 1); under = np.clip(-N[..., 1] * -.5 + .2, 0, 1)
        lum = .62 + .30 * dif + .10 * core * milk + .12 * under * (1 - dif); col = np.dstack([lum * 232, lum * 242, lum * 250]) + spec[..., None] * 90
        a = (1 - smooth(rad, lim - 1.2, lim + .6)) * np.clip(.66 + .26 * core * (.6 + .8 * milk) + .3 * spec + .18 * smooth(q, .8, 1), 0, .97)
        pre = np.dstack([col * a[..., None], a]).reshape(CELL, S, CELL, S, 4).mean((1, 3))
        if kind == 'falling': pre = ndi.uniform_filter1d(pre, 17, axis=0, mode='constant')           # shutter blur along the fall
        a = pre[..., 3]; r, c = divmod(i, GRID); sl = np.s_[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL]; A[sl] = a; C[sl] = np.where(a[..., None] > .004, pre[..., :3] / np.maximum(a, .004)[..., None], C[sl]); cells.append(cell(i, a, kind))
    return C, A, cells


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--fog-master', type=Path, required=True); ap.add_argument('--rain-master', type=Path, required=True); ap.add_argument('--crystals', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    far, near = fog(Image.open(a.fog_master)); save(a.out, 'fog_far', (222, 228, 234), far); save(a.out, 'fog_near', (228, 232, 236), near)
    fine, heavy, n = rain(Image.open(a.rain_master)); save(a.out, 'rain_fine', (216, 226, 236), fine); save(a.out, 'rain_heavy', (216, 226, 236), heavy)
    s, sc = snow(Image.open(a.crystals)); save(a.out, 'snow_particles', (244, 247, 251), s); C, h, hc = hail(); save(a.out, 'hail_particles', C, h)
    (a.out / 'cells.json').write_text(json.dumps({'snow_particles': sc, 'hail_particles': hc, 'rain_source_streaks': n}))
