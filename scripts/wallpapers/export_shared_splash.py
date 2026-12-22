#!/usr/bin/env python3
"""Splash atlas V2: 64 raindrop impacts, 8x8 cells of 128 px. Four phases: impact, crown, breaking crown with a jet, fading ripples.
Droplets follow ballistic paths and are drawn with their shutter blur; ripples are soft, uneven ellipses. V1 had broken one-pixel dotted rings."""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_shared_weather import CELL, GRID, cell

S, PX, PY = 4, 64, 98            # supersampling, impact point in the cell
PHASES = ('impact', 'crown', 'breaking', 'ripples')


def splash(kind, rng):
    n = CELL * S; yy, xx = np.mgrid[:n, :n] / S; A = np.zeros((n, n)); L = np.zeros((n, n)); asp = rng.uniform(.24, .32); x, y = xx - PX, (yy - PY) / asp; r, th = np.hypot(x, y), np.arctan2(y, x)
    wob = lambda k0, k1: sum(rng.normal() / k ** .8 * np.cos(k * th + rng.uniform(0, 6.3)) for k in range(k0, k1))
    def add(a, lum):
        nonlocal A, L; a = np.clip(a, 0, 1); L = L * (1 - a) + lum * a; A = 1 - (1 - A) * (1 - a)
    def dab(px, py, rad, a, lum, vx=0., vy=0.):          # droplet with shutter blur along its velocity
        m = max(1, int(np.hypot(vx, vy) * 3)); v = np.zeros((n, n)); b = np.s_[max(0, int((py - 9) * S)):int((py + 9) * S), max(0, int((px - 9) * S)):int((px + 9) * S)]
        for t in np.linspace(-.5, .5, m): v[b] += np.clip(1 + (rad - np.hypot(xx[b] - px - vx * t, yy[b] - py - vy * t)) / .5, 0, 1) / m
        hl = np.exp(-(((xx - px + rad * .35) ** 2 + (yy - py + rad * .4) ** 2) / (rad * .55 + .1) ** 2)); add(v * a, lum + (1 - lum) * hl)
    R = {'impact': rng.uniform(7, 11), 'crown': rng.uniform(13, 19), 'breaking': rng.uniform(20, 28), 'ripples': rng.uniform(26, 44)}[kind]; rings = {'impact': [(1, .55)], 'crown': [(1.12, .42), (.55, .2)], 'breaking': [(1.1, .36), (.68, .26), (.3, .18)], 'ripples': [(1, .30), (.74, .24), (.48, .18), (.22, .12)]}[kind]
    for f, g in rings:                                   # crest catches the sky, trough behind it stays clear
        rr = R * f * (1 + .035 * wob(2, 6)); w = 1.1 + .035 * R * f; e = np.exp(-((r - rr) / w) ** 2); add(e * g * np.clip(.72 + .34 * wob(1, 5) - .22 * np.sin(th), .15, 1.2), .86 + .10 * np.sin(-th))
    if kind != 'ripples':
        H = {'impact': rng.uniform(5, 9), 'crown': rng.uniform(13, 22), 'breaking': rng.uniform(16, 28)}[kind]; k = int(rng.integers(9, 15)); base = R * (.8 if kind != 'breaking' else .7); ph = rng.uniform(0, 6.3)
        if kind != 'breaking':                           # thin water wall between the jets
            for t in np.linspace(0, 1, 26): q = base * (1 + .38 * t); d = np.hypot(x, (yy - PY + H * .62 * t) / asp); h = np.clip(.62 + .5 * np.cos(k * np.arctan2((yy - PY + H * .62 * t) / asp, x) + ph) - t * .75, 0, 1); add(np.exp(-((d - q) / 1.3) ** 2) * .12 * h, .84)
        for j in range(k):
            a = ph + 6.283 * (j + rng.uniform(-.25, .25)) / k; h = H * rng.uniform(.6, 1.15); ox, oy = np.cos(a), np.sin(a) * asp; top = None
            for t in np.linspace(0, 1, 30): top = (PX + ox * base * (1 + .45 * t), PY + oy * base * (1 + .45 * t) - h * (1.5 * t - .5 * t * t)); (dab(*top, 1.15 - .65 * t, .16, .86) if kind != 'breaking' or t > .93 else None)
            dab(*top, rng.uniform(.9, 1.5), .75, .82)
            for _ in range(rng.integers(0, 3 if kind == 'crown' else 4)): sp = rng.uniform(1.15, 2.1); dab(PX + ox * base * 1.45 * sp + rng.normal() * 1.2, PY + oy * base * 1.45 * sp - h * rng.uniform(.5, 1.6), rng.uniform(.4, 1.0), .7, .84, ox * rng.uniform(1, 3), rng.uniform(-3, 3))
        if kind == 'breaking' and rng.random() < .65:    # Worthington jet
            h = rng.uniform(12, 24)
            for t in np.linspace(0, 1, 30): dab(PX, PY - h * t, 2.0 - 1.3 * t, .40, .84)
            dab(PX + rng.normal() * .4, PY - h - 2, rng.uniform(1.5, 2.2), .8, .82); dab(PX + rng.normal(), PY - h - rng.uniform(7, 11), rng.uniform(.9, 1.4), .75, .82, 0, 2)
    box = lambda v: v.reshape(CELL, S, CELL, S).mean((1, 3)); al = box(A); l = np.where(al > .003, box(L) / np.maximum(al, .003), .86)
    al *= np.clip((63 - np.abs(np.mgrid[:CELL, :CELL] - 63.5).max(0)) / 5, 0, 1); return al * .92, np.clip(l, .6, 1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(41); N = CELL * GRID; O = np.zeros((N, N, 4)); cells = []
    for i in range(64):
        kind = PHASES[i // 16]; al, l = splash(kind, rng); r, c = divmod(i, GRID); t = np.dstack([l * 236, l * 244, l * 252, al * 255]); t[..., 3][al < .004] = 0; O[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = t; q = cell(i, t[..., 3] / 255, kind); q['pivot'] = [PX, PY]; q['phase'] = i // 16; cells.append(q)
    Image.fromarray(O.round().clip(0, 255).astype(np.uint8)).save(a.out / 'splash_particles.png', optimize=True); (a.out / 'splash_cells.json').write_text(json.dumps(cells))
