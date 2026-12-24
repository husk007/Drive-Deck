#!/usr/bin/env python3
"""Opole town hall BASE V2: local repair of our own master (magenta original of 2026-11-30). No generation, no photo pixels.

1. Wings as on the city photos: battlements and arcaded frieze taken off, plain projecting eaves; own window row repeated up the walls along the
   measured perspective, one storey on the low wing (three rows over the arcade), two on the tall block beside the tower (four rows).
2. Tower: clocks on the octagonal stage in place of twin windows, slate-grey spire with a thin rod instead of the green one with a cross.
3. Planters emptied to bare soil (the planting comes back per season). True alpha from the chroma key, spill removed.
4. Hard ownership: tenements of the square / town hall / paving, monument, planters, benches and bins.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_bialystok_base_v2 import H, W, X, Y, lum, matte, mix, noise, poly

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / 'assets/wallpapers/candidates/opole-ratusz-local-intake-3e193d704a07a889/master.png'
# levels of the facades, straight lines by column: B under the old frieze cornice, A between the two window rows; storeys added
LOW = dict(x=(262, 433), B=(638.5, 611.5), A=(697, 678), n=1)
TALL = dict(x=(533.5, 1362, 1565), B=(598, 478, 598), A=(660, 577.5, 664), n=2)
FOOT = ([0, 242, 242.01, 417, 533, 640, 740, 846, 1044, 1080, 1180, 1240, 1330, 1373, 1373.01, 1412, 1440, 1490, 1571, 1571.01, 1671], [853, 852, 859, 862, 864.5, 866, 867, 867, 868, 869, 872, 874, 873.5, 873, 881, 878, 876.5, 873, 864, 849, 847])
PLINTH = [(875, 757.5), (933, 754.5), (1021, 762), (1021.5, 768), (1037.5, 774.5), (1036, 778.5), (1033.5, 779), (1037, 853), (1045, 854), (1045, 880), (846, 882), (846, 855), (855, 854), (860, 779), (856, 777), (856, 772), (870, 766), (874.5, 765.5)]
FURN = [[(594, 854.5), (694, 854.5), (695, 880), (578, 880), (578, 867), (596, 870)], [(1259, 856), (1313, 852.5), (1320, 863), (1339, 865), (1339, 878), (1262, 880)], [(722.5, 858), (749.5, 858), (749, 880), (723, 880)], [(1209, 862.5), (1240, 862.5), (1240, 880), (1209, 880)]]
RIDER = [(874, 626), (888, 625), (905, 627), (918, 640), (925, 626), (934, 612), (932, 590), (953, 588), (953, 610), (964, 622), (972, 645), (990, 662), (1024, 686), (1021, 700), (1010, 706), (1006, 735), (1008, 762), (990, 762), (950, 760), (930, 757), (918, 756), (896, 746), (878, 735), (877, 700), (885, 690), (890, 676), (874, 662)]
CLOSED = [[(486.5, 245), (514, 245), (514, 277.5), (507.5, 279.5), (506.8, 285), (505, 284), (501, 282), (491, 285.5), (490.8, 289.5), (487.5, 289.5)], [(561, 247), (591, 247), (591.5, 291), (589, 289.5), (585.5, 291), (583.5, 288), (578.5, 285.5), (571, 283), (568.5, 286), (567.5, 282), (561, 279)]]      # twin windows of the clock stage, down to the skyline of the merlons
BEDS = [[(640, 880), (680, 875), (712, 866), (790, 861), (846, 868), (846, 873.5), (780, 876.5), (712, 879.5)], [(958, 888), (968, 878), (1040, 870), (1090, 867), (1130, 868.5), (1262, 876), (1262, 880.5), (1212, 885), (1128, 893.5)]]


def line(w, k, x): return np.interp(x, w['x'], w[k])


def storeys(c, al, w):
    """Repeat the strip between A and B upwards: every column keeps its own floor height, so the vanishing lines hold."""
    b, a = line(w, 'B', X), line(w, 'A', X); d = a - b; m = (X >= w['x'][0] - 1.5) & (X <= w['x'][-1] - 1.5) & (Y < b); k = np.clip(np.ceil((b - Y) / d), 1, w['n']); top = b - w['n'] * d; m &= Y >= top - 40
    if w is TALL: m &= X >= 533.5
    else: m &= X < 433.5
    q = np.clip(1.5 - (b - (k - 1) * d - Y), 0, 1) * .5 * (k > 1); at = lambda v, k: ndi.map_coordinates(v, [np.where(m, Y + k * d, Y), X], order=1, mode='nearest'); s = lambda v: at(v, k) * (1 - q) + at(v, k - 1) * q; m &= Y >= top - 1; a2 = np.where(m & (Y >= top), s(al), al)
    return np.where(m[..., None], np.dstack([s(c[..., i]) for i in range(3)]), c), a2, top


def eaves(c, al, w, x0, x1, seed):
    b, a = line(w, 'B', X), line(w, 'A', X); d = a - b; t = b - w['n'] * d; h = d * .122; u = (Y - t) / h; z = np.clip(X - x0 + .5, 0, 1) * np.clip(x1 - X + .5, 0, 1); z = z * np.clip((X - x0) - (u + 1.15) * 3.2 + 1, 0, 1) * np.clip((x1 - X) - (u + 1.15) * 3.2 + 1, 0, 1) if seed else z
    px = 1 / h; band = lambda p, q: np.clip((u - p) / px + .5, 0, 1) * np.clip((q - u) / px + .5, 0, 1); n = 1 + .035 * noise(1.0, 40 + seed) + .03 * noise(9, 41 + seed); side = np.where(X > 1362, .84, 1.) if w is TALL else 1.
    inner = (X > w['x'][0]) & (X < w['x'][-1]); sh = .42 * np.exp(-np.clip(u, 0, None) / .55) * (u > -.1) * (u < 4) * inner; c = c * (1 - sh)[..., None]
    for p, q, col in ((-1.34, -1.12, (74, 72, 70)), (-1.12, -.86, (206, 178, 138)), (-.86, -.36, (226, 199, 157)), (-.36, -.22, (150, 122, 88)), (-.22, .10, (186, 156, 114))): c = mix(c, np.array(col, np.float32) * (n * side)[..., None], band(p, q) * z)
    cov = band(-1.34, .10) * z; out = (u < -1.34 + px) & (abs(X - (x0 + x1) / 2) < (x1 - x0) / 2 + 9) & (u > -60 * px); return c, al, cov, out


def tower(c, al):
    # green edge lines of the merlons and the green spire become dark sheet metal
    g = np.clip((c[..., 1] - np.maximum(c[..., 0], c[..., 2]) + 6) / 14, 0, 1) * (Y < 418) * (X > 420) * (X < 660); l = lum(c); c = mix(c, l * np.array([.98, .97, .94]), g)
    s = np.clip((121 - Y) / 4, 0, 1) * (abs(X - 543) < 60); s = s * np.clip((np.interp(X, [505, 515, 543, 571, 583], [130, 118, 113, 118, 130]) - Y) / 2 + .5, 0, 1); c = mix(c, (l * .60 + 6) * np.array([.96, 1.0, 1.04]), s)
    rod = np.clip(1.05 - abs(X + .5 - 543.6), 0, 1) * np.clip(Y - 21, 0, 1) * (Y < 40); knob = np.clip((1 - np.hypot(X + .5 - 543.6, Y + .5 - 30) / 2.3) * 2.3 + .5, 0, 1); z = (Y < 37.5) & (abs(X - 543) < 22); al = np.where(z, np.clip(np.maximum(rod, knob), 0, 1), al); c = np.where(z[..., None], np.array([58, 60, 62.]), c)
    k = np.clip((c[..., 2] - c[..., 0] + 12) / 8, 0, 1) * (lum(c)[..., 0] > 80) * (abs(X - 543) < 31) * (Y > 111) * (Y < 123); e = np.clip((c[..., 2] - c[..., 0]) / 6, 0, 1) * (lum(c)[..., 0] <= 80) * (abs(X - 543) < 34) * (Y > 108) * (Y < 125); c = mix(c, lum(c) * np.array([.97, .98, .96]), e); red = (Y > 122) & (Y < 418) & (X > 420) & (X < 660); c[..., 0] = np.where(red, np.minimum(c[..., 0], c[..., 1] * 1.30 + 4), c[..., 0]); c = mix(c, lum(c) * np.array([.86, .78, .64]), k)
    k = ((Y < 418) & (X > 420) & (X < 660)) * np.clip((ndi.uniform_filter(c[..., 2] - c[..., 1] * .84, 3) - 2) / 8, 0, 1) * (Y > 122); l = lum(c); c = mix(c, l * np.array([1.10, .985, .80]), k)
    # clocks: twin windows closed with the plaster of the same face, dark skeleton dial fixed to the wall
    for i, (hole, cx, cy, rx, ry, tilt) in enumerate(((CLOSED[0], 499.6, 261.5, 10.6, 13.4, -.28), (CLOSED[1], 576.6, 262.6, 13.2, 13.6, .26))):
        soft = poly(hole, .35); m = soft > .02; q = cv2.inpaint(c.clip(0, 255).astype(np.uint8), (m * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
        tone = np.median(c[int(cy) - 24:int(cy) - 14, int(cx) - 8:int(cx) + 9].reshape(-1, 3), 0); f = (tone * .9 + cv2.GaussianBlur(q, (0, 0), 6) * .1) * (1 + .022 * noise(.9, 60 + i) + .02 * noise(4, 62 + i))[..., None]; c = mix(c, f, soft)
        K = 12; n = 48 * K; yy, xx = (np.mgrid[0:n, 0:n] + .5) / K - 24; u = xx / rx; v = (yy - tilt * xx) / ry; r = np.hypot(u, v); t = np.degrees(np.arctan2(u, -v)) % 360; hr = abs((t + 15) % 30 - 15) * np.pi / 180 * r
        ink = ((abs(r - 1) < .045) | (abs(r - .62) < .035) | ((r > .66) & (r < .96) & (hr < .062))); hand = lambda deg, L, wd: (abs(u * np.cos(np.radians(deg)) + v * np.sin(np.radians(deg))) < wd) & (u * np.sin(np.radians(deg)) - v * np.cos(np.radians(deg)) > -.14) & (u * np.sin(np.radians(deg)) - v * np.cos(np.radians(deg)) < L)
        ink = ink | hand(305, .50, .06) | hand(60, .84, .045) | (r < .09); e = np.zeros((H, W), np.float32); y, x = int(cy) - 24, int(cx) - 24; e[y:y + 48, x:x + 48] = ink.reshape(48, K, 48, K).mean((1, 3)); dial = np.zeros((H, W), np.float32); dial[y:y + 48, x:x + 48] = (r < 1).reshape(48, K, 48, K).mean((1, 3))
        front = np.where(Y > cy + 8, soft, 1); c = c * (1 - .16 * np.roll(np.roll(e, 1, 0), 1, 1) * front)[..., None]; c = mix(c, c * .93 + np.array([246, 232, 204.]) * .07, dial * front); c = mix(c, np.array([46, 42, 38.]), e * .92 * front)
    return c, al


def statue(c):
    """Bronze by colour inside a loose outline; the gaps between the legs stay open."""
    g = cv2.GaussianBlur(c, (0, 0), .6); warm = g[..., 0] - g[..., 2]; m = (poly(RIDER, 0) > .5) & (warm < 25) & (lum(g)[..., 0] < 150) & (g[..., 1] > g[..., 2] - 3); core = ndi.binary_opening(m, np.ones((2, 2))) | (m & (lum(g)[..., 0] < 105)); lab, _ = ndi.label(core); sz = np.bincount(lab.ravel()); sz[0] = 0; core = lab == sz.argmax()
    pane = (X > 897) & (X < 919) & (Y > 706) & (Y < 722); core &= ~pane; rim = ndi.binary_dilation(core, np.ones((3, 3))) & (lum(c)[..., 0] < 128) & (warm < 48) & (Y < 757) & ~pane; core |= rim
    hole = ndi.binary_fill_holes(core) & ~core; lab, _ = ndi.label(hole); sz = np.bincount(lab.ravel()); sz[0] = 0; return core | np.isin(lab, np.flatnonzero((sz > 0) & (sz < 45))) | (hole & (Y < 700))


def soil(c):
    m = np.zeros((H, W), np.float32)
    for p in BEDS: m = np.maximum(m, poly(p, .5))
    g = cv2.GaussianBlur(c, (0, 0), 1.); veg = np.clip((g[..., 1] - g[..., 2] - 14) / 10, 0, 1) * (lum(g)[..., 0] < 150); grow = np.zeros((H, W), bool); grow[858:897, 636:1264] = 1; w = cv2.GaussianBlur((np.maximum(m, veg * ndi.binary_dilation(m > .1, iterations=9)) * grow).astype(np.float32), (0, 0), .5); w *= (X < 846.5) | (X > 948); w *= 1 - ndi.binary_dilation(np.maximum.reduce([poly(p, 0) for p in FURN]) > .3, iterations=0) * (((X < 694) & ((Y < 870.5) | (Y > 875.5))) | (X > 1259) | ((X > 720) & (X < 751)) | ((X > 1207) & (X < 1242)))
    l = lum(c); n = (noise(.9, 70) * .10 + cv2.GaussianBlur(np.random.default_rng(71).normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=3.2, sigmaY=.9) * .28)[..., None]; return mix(c, np.clip((62 + .16 * l) * (1 + n), 20, 130) * np.array([1.16, .98, .80]), w), w


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); f, al = matte(c); keep = f.copy(); st = statue(f)
    f, al = tower(f, al); src = f.copy(); s = ndi.shift(f, (45, 0, 0), order=1, mode='nearest'); m = np.zeros((H, W), np.float32); m[584:632, 929:961] = 1; src = mix(src, s, cv2.GaussianBlur(m, (0, 0), .4))      # plaster over the crown before the strip is copied
    a1, sal = al, al.copy(); lo, la, _ = storeys(src, sal, LOW); hi, ha, _ = storeys(lo, la, TALL); top = np.where(X < 433.5, line(LOW, 'B', X) - (line(LOW, 'A', X) - line(LOW, 'B', X)), line(TALL, 'B', X) - 2 * (line(TALL, 'A', X) - line(TALL, 'B', X)))
    below = np.where(X < 433.5, line(LOW, 'B', X), line(TALL, 'B', X)); f = np.where((Y >= below)[..., None], f, hi); al = ha
    zone = ((X > 246) & (X < 433.5) & (Y < 640) & (Y > 419)) | ((X >= 640.8) & ((Y > 416) | (X > 656)) & (X < 1580) & (Y < 600)) | ((X > 1563.5) & (X < 1590) & (Y < 597)); al = np.where(zone & ((Y < top - .5) | (X < 260) & (Y < 634) & (X > 246) | (X > 1563.5)), 0, al)
    # right of the tower the block hides the lower tower; left of it the sky shows over the low wing
    for i, (w, x0, x1) in enumerate(((LOW, 255.5, 433.2), (TALL, 529.5, 1570.5))): f, al, cov, _ = eaves(f, al, w, x0, x1, i); al = np.maximum(al, cov)
    f, bed = soil(f); al = np.where(Y > 700, 1, al); al = np.where(al < .06, 0, np.where(al > .97, 1, al)); lab, _ = ndi.label(al > 0, np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0; al = np.where(lab == sz.argmax(), al, 0)
    foot = np.interp(X, *FOOT); left = np.interp(Y, [560, 640, 760, 845, 859], [254, 258, 252, 244, 241]); right = np.interp(Y, [330, 590, 760, 864], [1574, 1567.5, 1568.5, 1572]); own = np.where((X < left) | (X > right), 1, 2)
    near = (Y >= foot) | (np.maximum.reduce([poly(p, 0) for p in [PLINTH] + FURN]) > .5) | st | ((bed > .5)); own = np.where(near, 3, own); own = np.where(al > 0, own, 0); m = np.dstack([f, al * 255]); m[al == 0] = 0
    return m.round().clip(0, 255).astype(np.uint8), own.astype(np.uint8), dict(statue=st, bed=bed)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, _ = build(); a = m[..., 3]; Image.fromarray(m).save(q.out / 'master.png', optimize=True)
    Image.fromarray(np.array([[0, 0, 0], [80, 160, 255], [230, 120, 60], [90, 200, 90]], np.uint8)[own]).save(q.out / 'own.png'); print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum())}))
