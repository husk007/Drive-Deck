#!/usr/bin/env python3
"""Olsztyn castle from the Lyna, BASE V2: local repair of our own master (magenta original of 2026-11-30). No generation, no photo pixels.

1. Plain slopes of the west gable, as on the photo of the same view: invented pinnacles cut off, roof tiles and verge flashing closed behind them.
   The highest point drops from row 13 to row 35.
2. Second white band of the round tower (own band, repeated lower), solid spire rod.
3. Blue railing of the bridge turned graphite; staked saplings with their mulch beds removed from both banks (trees come back in TRUNKS and seasons).
4. Neutral Lyna: ripples kept, brick-red and white reflections flattened. True alpha from the chroma key, spill removed.
5. Hard ownership: land beyond the wall / castle with its wall / banks, stairs, bridge, weir and river.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/olsztyn-zamek-local-intake-d5f364ad2c8ae066/master.png'
MASKS = REPO / 'assets/wallpapers/fixtures/olsztyn-zamek-20261130-water-pilot'
VERGE = [(319, 262), (380, 177.5), (419, 120), (455, 61), (478.5, 35)]
RIGHT = [(478.5, 35), (500.5, 70), (537.5, 132.5), (575, 197.5), (636.5, 304)]
# foot of the castle and of the river wall
FOOT = [(60, 612), (70, 615), (127, 627), (143, 636), (161, 649), (193, 653), (261, 667), (286, 678), (321, 687), (375, 694), (464, 700.5), (536, 703.5), (680, 706), (1000, 708), (1300, 708.5), (1496, 707.5), (1601, 706)]


def shift(c, m, dx, dy, soft=2., tone=.9):
    """Own texture from (x+dx, y+dy) under mask m, tone matched on the rim of the mask."""
    s = ndi.shift(c, (-dy, -dx, 0), order=0, mode='nearest'); ring = ndi.binary_dilation(m > .3, iterations=7) & ~ndi.binary_dilation(m > .05, iterations=1); w = ring.astype(np.float32); g = lambda v: cv2.GaussianBlur(v, (0, 0), 13)
    k = g(w) + 1e-4; d = np.dstack([g((c[..., i] - s[..., i]) * w) / k for i in range(3)]); conf = np.clip(g(w) / .02, 0, 1)[..., None]
    return mix(c, np.clip(s + d * conf * tone, 0, 255), cv2.GaussianBlur(m, (0, 0), soft))


def gable(c, al):
    vx = np.interp(Y, [p[1] for p in VERGE][::-1], [p[0] for p in VERGE][::-1])
    for x0, y0, x1, y1, n in ((413, 74, 434, 112, 34), (372, 137, 394, 170, 34), (298, 243, 323, 263, 34)):
        m = ((X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (X < vx + .4)).astype(np.float32); s = ndi.shift(c, (-n * .747, n, 0), order=1, mode='nearest'); c = mix(c, s, cv2.GaussianBlur(m, (0, 0), .6))
    line = np.zeros((H * 4, W * 4), np.uint8); cv2.polylines(line, [np.int32(np.array(VERGE[:4]) * 4 + 2)], False, 255, 9, cv2.LINE_AA); line = cv2.resize(line, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    c = mix(c, np.array([112, 106, 104.]) * (1 + .10 * noise(1.2, 5))[..., None], line * .85)
    # skyline: roof ridge on the left, straight slope on the right
    ridge = np.interp(X, [290, 372.5, 455, 478.5, 500.5, 537.5, 575, 636.5, 643.5, 644], [181, 119.6, 59, 35, 70, 132.5, 197.5, 304, 304, 304]); z = (X > 372) & (X < 645) & (Y < 306); keep = np.clip(Y - ridge + .5, 0, 1); steep = np.clip((RIGHT_X(Y) - X) + .5, 0, 1); lim = np.where(X < 478.5, keep, np.where(Y < 304, steep, 1))
    # brick below the cut needs a clean coping line instead of half pinnacles
    a = np.where(z, np.minimum(al, lim), al); inside = (a > .5) & z; d = ndi.distance_transform_edt(np.where(z | (al > .5), a > .5, True)); cop = np.exp(-((d - 1.2) / 1.1) ** 2) * inside * (X > 440)
    solid = (al >= 1); i = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); c = np.where((z & (al < 1))[..., None], c[i[0], i[1]], c); c = mix(c, np.array([124, 84, 62.]) * (1 + .10 * noise(1.0, 6))[..., None], np.clip(cop, 0, 1) * .8)
    a = np.where(z & (lim >= 1), 1, a); return c, a


RIGHT_X = lambda y: np.interp(y, [p[1] for p in RIGHT], [p[0] for p in RIGHT])


def tower(c, al):
    dy = 51; top = np.interp(X, [1121, 1130, 1150, 1180, 1214, 1245, 1270, 1291], [380, 374.5, 368, 362.5, 360.5, 362, 367, 374]); m = np.clip(Y - (top + dy) + 1.2, 0, 1) * np.clip(top + dy + 9.5 - Y, 0, 1) * (X > 1123.5) * (X < 1291.5); s = ndi.shift(c, (dy, 0, 0), order=1, mode='nearest')
    q = lum(s)[..., 0]; w = m * np.clip((q - 118) / 40, 0, 1); shadow = np.roll(w, 3, 0) * (1 - w) * .3; c = c * (1 - shadow)[..., None]; c = mix(c, s, w)
    rod = np.clip(.95 - abs(X - 1201.8), 0, 1) * (Y > 146) * (Y < 168); vane = np.clip(1 - np.hypot((X - 1201.8) / 1.6, (Y - 145.5) / 1.8), 0, 1) ** .5; r = np.clip(np.maximum(rod, vane), 0, 1); z = (abs(X - 1202) < 8) & (Y < 166); al = np.where(z, r, al); return np.where((z & (Y < 166))[..., None], np.array([70, 74, 74.]), c), al


def turf(c, m, dx, dy, soft=3.):
    """Grass: fine texture from (x+dx, y+dy), broad tone only from the grass around the mask."""
    s = ndi.shift(c, (-dy, -dx, 0), order=0, mode='nearest'); g = lambda v: cv2.GaussianBlur(v, (0, 0), 15); gb = cv2.GaussianBlur(c, (0, 0), 1.2); green = ((gb[..., 1] - gb[..., 2] > 26) & (gb[..., 1] > gb[..., 0] - 14) & (Y > 640)); w = (green & ~ndi.binary_dilation(m > .05, iterations=3)).astype(np.float32); n = g(w)[..., None]
    lo = g(c * w[..., None]) / np.maximum(n, 1e-3); t = s - g(s) + lo; rag = np.clip(cv2.GaussianBlur(m, (0, 0), soft) * 2.4 - .7 + .16 * noise(2.2, 77), 0, 1) * (ndi.binary_dilation(m > .3, iterations=5)); return mix(c, np.clip(t, 0, 235), rag)


def banks(c):
    P = lambda *p: poly(p, 0); box = lambda x0, x1, y0, y1: P((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    # left bank: stem and twigs in front of the wall, stakes, tie bar, mulch
    c = shift(c, P((87.4, 534), (92.6, 534), (90.4, 640), (88.6, 674), (83.4, 674), (85.4, 640)), 6, 0, .7); c = shift(c, P((78, 602), (104, 604), (104, 650), (78, 640)), 27, 6, 1.4)
    for x0, x1, dx in ((56, 66.5, 11), (102.5, 112, 10), (78.5, 92, 14)): c = shift(c, box(x0, x1, 670, 756), dx, 0, 1.1, .15)
    c = shift(c, box(54, 113, 672, 689), 3, 18, 1.4, .3); c = turf(c, P((-4, 756), (30, 747), (60, 741), (118, 741), (142, 747), (166, 761), (140, 767), (112, 770), (60, 773), (20, 770), (-4, 764)), 6, -33)
    # right bank: plinth of the wall, land beyond it, grass with the path, mulch
    c = shift(c, box(1575, 1598.7, 672, 706), -40, 0, .8); c = shift(c, P((1599.5, 640), (1633, 640), (1633, 706), (1600.5, 706)), 36, 0, .8)
    for x0, x1, dx in ((1577, 1587.5, 11), (1618.5, 1630, 12), (1596.5, 1615, -19)): c = shift(c, box(x0, x1, 703, 752), dx, 0, 1.1, .15)
    return turf(c, P((1524, 762), (1545, 748), (1570, 740), (1640, 738), (1676, 740), (1676, 776), (1560, 777), (1530, 772)), -6, 34)


def railing(c):
    z = poly([(533, 676), (1050, 672), (1500, 675), (1500, 723), (533, 726)], .5); b = np.clip((c[..., 2] - c[..., 0] + 4) / 26, 0, 1) * z; l = lum(c); return mix(c, (l * .72 + 12) * np.array([.98, 1.0, 1.02], np.float32), b), b


def river(c):
    rd = lambda n: np.asarray(Image.open(MASKS / f'{n}_mask.png').convert('L')) > 127
    fg, up, weir = rd('river_foreground'), rd('river_upstream'), rd('weir_cascade'); up |= (poly([(1000, 761), (1150, 757), (1303, 752.5), (1303, 764), (1284, 765), (1284, 777), (1000, 777)], 0) > .5) & ~weir; weir |= poly([(1288, 779), (1298, 779), (1302, 808), (1288, 811)], 0) > .5; seam = ndi.binary_closing(fg | up | weir, np.ones((9, 1))) & (X > 742) & (X < 1301) & (Y > 770) & (Y < 818); weir |= seam & ~fg & ~up; w = fg | up; l = lum(c)[..., 0]; W1 = w.astype(np.float32); g = lambda v, s: cv2.GaussianBlur(v, (0, 0), sigmaX=s, sigmaY=s * .45); lo = g(l * W1, 26) / np.maximum(g(W1, 26), .02)
    hi = l - lo; row = np.interp(Y, [745, 780, 812, 850, 941], [96, 92, 74, 80, 92]); t = row * .72 + lo * .28 + np.clip(hi, -34, 40) * .85; col = np.clip(t, 14, 190)[..., None] * np.array([.95, 1.0, .91], np.float32); soft = cv2.GaussianBlur(ndi.binary_erosion(w, iterations=1, border_value=1).astype(np.float32), (0, 0), 1.); out = mix(c, col * .86 + c * .14, soft)
    f = weir; g_ = lum(out); out = mix(out, g_ * np.array([.97, 1.0, 1.02], np.float32), f * .8); return out, fg, up, weir


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al = matte(c); f, al = gable(f, al); f, al = tower(f, al); land = f.copy()
    # the sapling at the end of the wall stands against the sky: close the alpha first
    z = (X > 1599) & (X < 1640) & (Y > 595) & (Y < 652.5); al = np.where(z, 0, al); al = np.where((X > 1601) & (X < 1636) & (Y >= 653.5), 1, al); al = np.where((X > 1600.5) & (X < 1636) & (Y >= 652.5) & (Y < 653.5), .6, al)
    e = (ndi.distance_transform_edt(al > .02) < 4) & (Y < 672) & (al > 0) & ~((abs(X - 1202) < 9) & (Y < 200)); f[..., 2] = np.where(e, np.minimum(f[..., 2], .86 * f[..., 1] + 3), f[..., 2]); f[..., 0] = np.where(e, np.minimum(f[..., 0], 1.75 * f[..., 1] + 14), f[..., 0]); tip = (abs(X - 1202) < 14) & (Y > 165) & (Y < 200) & (f[..., 0] < f[..., 1] * 1.25); f[..., 2] = np.where(tip, np.minimum(f[..., 2], f[..., 1] * 1.02), f[..., 2]); f[..., 0] = np.where(tip, np.minimum(f[..., 0], f[..., 1] * 1.0), f[..., 0]); land = f
    f = banks(land); f, bars = railing(f); f, fg, up, weir = river(f); al = np.where(Y > 730, 1, al); al = np.where(al < .06, 0, np.where(al > .97, 1, al))
    lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0)
    foot = np.interp(X, [p[0] for p in FOOT], [p[1] for p in FOOT]); own = np.where(Y < foot, 2, 3); own[(X < 69.5) & (Y < 613) & (Y > 560)] = 1; own[(X > 1599.5) & (Y < 706)] = 1; own[(X < 69.5) & (Y >= np.interp(X, [0, 40, 69], [605, 610, 613]))] = 3
    own[(bars > .5) & (Y > 672)] = 3; own[Y > 716] = 3; own = np.where(al > 0, own, 0); m = np.dstack([f, al * 255]); m[al == 0] = 0
    return m.round().clip(0, 255).astype(np.uint8), own.astype(np.uint8), dict(river=fg, upstream=up, weir=weir, bars=bars)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, _ = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
