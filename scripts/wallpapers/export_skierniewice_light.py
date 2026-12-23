#!/usr/bin/env python3
"""Skierniewice LIGHT: glazing mask, lantern panes, lantern light on surfaces and soft glow, registered to BASE V5.

Only sources present in the master are used: window panes, the glazed balcony door and two wall lanterns.
No facade floodlights are added. light_on_surfaces stores the warm lit surface colour with its strength
in alpha, so ordinary source-over works on any darkened base.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_grodzisk_base_v5 import poly

L = np.array([.299, .587, .114])
# sash bounds in native pixels: id -> (x0, y0, x1, y1)
WIN = {
    'main_up_1': (144, 465, 176, 536), 'main_up_2': (238, 462, 272, 535), 'main_up_3': (336, 459, 370, 533),
    'bay_up_left': (433, 457, 456, 520), 'bay_up_right': (570, 456, 594, 520), 'bay_arch': (482, 431, 547, 520),
    'main_up_4': (664, 453, 699, 528), 'main_up_5': (773, 451, 809, 527), 'main_up_6': (878, 447, 917, 525),
    'main_low_1': (144, 604, 176, 669), 'main_low_2': (238, 603, 272, 669), 'main_low_3': (336, 602, 370, 669),
    'main_low_4': (664, 601, 699, 671), 'main_low_5': (773, 599, 809, 672), 'main_low_6': (878, 599, 917, 672),
    'wing_up_1': (1049, 475, 1078, 536), 'wing_up_2': (1177, 471, 1210, 533), 'wing_up_3': (1243, 474, 1276, 533),
    'wing_low_1': (1049, 606, 1078, 674), 'wing_low_2': (1177, 604, 1210, 676), 'wing_low_3': (1243, 604, 1276, 676),
    'tower_up': (1401, 429, 1445, 527), 'tower_low': (1402, 604, 1445, 676),
    'tower_side_up': (1568, 435, 1576, 529), 'tower_side_low': (1568, 604, 1576, 677)}
# the oblique tower side shows glass only four pixels wide: measured panes instead of thresholds
SIDE = {'tower_side_up': ((438, 458), (469, 498), (500, 526)), 'tower_side_low': ((607, 626), (634, 652), (655, 674))}
STEPS = [(460, 709), (554, 709), (556, 712.5), (577, 716), (577, 721), (437, 721), (437, 716), (458, 712.5)]
LAMPS = {'lantern_left': (435.4, 621.5), 'lantern_right': (575.9, 621.5)}
WALL = (386, 638)  # projecting bay that carries both lanterns
SLAB = 566         # underside of the balcony: light from the lanterns ends here
GROUND = 716.; EYE = 681.; DIST = 25.; PXM = 22.  # approximate ground model: horizon row, metres to wall, px per metre


def windows(rgb):
    """Glass is cool and darker than the sash. Rectangular panes are squared by their median edges, so the
    shaded sash rebate does not leak light; the fanlight keeps its real bars inside the semicircle."""
    c = rgb.astype(float); lu = c @ L; H, W = lu.shape; m = np.zeros((H, W)); panes = {}
    s = np.clip((176 - lu) / 40, 0, 1) * np.clip((c[..., 2] - c[..., 0] + 14) / 14, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W]
    for k, (x0, y0, x1, y1) in WIN.items():
        q = np.zeros((H, W)); q[y0:y1, x0:x1] = s[y0:y1, x0:x1]
        if k == 'bay_arch':
            fan = (yy < 463) & (np.hypot(xx + .5 - 514.4, yy + .5 - 463) < 32.2); m = np.maximum(m, np.where(fan, q, 0)); q[:464] = 0
        if k in SIDE:
            for t, d in SIDE[k]: m[t:d, 1570:1574] = 1
            panes[k] = len(SIDE[k]); continue
        lab, n = ndi.label(q > .5); cnt = 0
        for i, z in enumerate(ndi.find_objects(lab), 1):
            r = lab[z] == i; h, w = r.shape
            if h < 4 or w < 3 or r.sum() < 14: continue
            if w > 24:  # bottom strip above the railing: keep the measured glass between the bars
                m[z] = np.maximum(m[z], np.where((s[z] > .5) & (s[z[0], z[1]].mean(0) > .82), 1, 0)); cnt += 1; continue
            rows = np.nonzero(r.sum(1) >= .5 * np.median(r.sum(1)))[0]; cols = np.nonzero(r.any(0))[0]
            l = np.median([np.nonzero(r[j])[0][0] for j in rows]); e = np.median([np.nonzero(r[j])[0][-1] for j in rows])
            t = np.median([np.nonzero(r[:, j])[0][0] for j in cols]); d = np.median([np.nonzero(r[:, j])[0][-1] for j in cols])
            X0, X1, Y0, Y1 = (int(round(v)) for v in (z[1].start + l, z[1].start + e, z[0].start + t, z[0].start + d))
            ring = q[Y0 - 1:Y1 + 2, X0 - 1:X1 + 2].clip(0, .45); ring[1:-1, 1:-1] = 1
            m[Y0 - 1:Y1 + 2, X0 - 1:X1 + 2] = np.maximum(m[Y0 - 1:Y1 + 2, X0 - 1:X1 + 2], ring); cnt += 1
        panes[k] = cnt
    windows.panes = panes
    return m


def lamps(rgb):
    lu = rgb.astype(float) @ L; H, W = lu.shape; yy, xx = np.mgrid[0:H, 0:W]; m = np.zeros((H, W))
    for cx, _ in LAMPS.values():
        half = np.interp(yy, [616, 627], [6.2, 4.0])
        m = np.maximum(m, np.where((yy >= 616) & (yy <= 627) & (np.abs(xx - cx + .4) <= half), np.clip((lu - 66) / 44, 0, 1), 0))
    return m


def surfaces(base, lamp, front):
    rgb = base[..., :3].astype(float); H, W = rgb.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(float); lu = rgb @ L
    wall = np.zeros((H, W)); floor = np.zeros((H, W))
    z = DIST * (GROUND - EYE) / np.maximum(yy - EYE, 1); d = np.maximum(DIST - z, 0)  # metres in front of the wall
    for cx, cy in LAMPS.values():
        r2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / 44 ** 2; wall += .82 * (1 + r2) ** -1.7
        px = (xx - W / 2) * z / DIST; lx = cx - W / 2                       # perspective spread of the pool
        h = 4.2; q2 = ((px - lx) / PXM) ** 2 + (d - .5) ** 2; floor += .40 * (1 + q2 / h ** 2) ** -1.9
    wall *= np.clip((yy - SLAB) / 10, 0, 1)
    # recessed walls beside the bay only get a weak grazing share, the deep doorway loses part of it
    side = np.clip(np.minimum(xx - WALL[0] + 1, WALL[1] + 1 - xx) / 3, 0, 1); wall *= .3 + .7 * side
    door = (np.abs(xx + .5 - 513.2) < 28.6) & (yy < 709) & ((yy >= 624) | (np.hypot(xx + .5 - 513.2, yy + .5 - 624) < 28.6)); wall *= np.where(door, .6, 1)
    st = np.where(front > 0, 1, poly((H, W), STEPS)); e = floor * st + wall * (1 - st)
    # lantern ironwork is seen from outside against its own light: keep it dark
    for cx, _ in LAMPS.values():
        box = (np.abs(xx - cx - 1) < 11) & (yy > 600) & (yy < 648); e *= 1 - ndi.gaussian_filter((box & (lu < 92)).astype(float), .5).clip(0, 1)
    e = np.where(lamp > 0, 0, e) * (base[..., 3] / 255.); e = np.where(e < .012, 0, e).clip(0, .86)
    warm = (rgb * [1.10, .90, .64] + [10, 5, 0]).clip(0, 255)
    return np.dstack([np.where(e[..., None] > 0, warm, 0), e * 255])


def glow(win, lamp):
    g = ndi.gaussian_filter; H, W = win.shape
    lp = 1.5 * g(lamp, 3.2) + 3.6 * g(lamp, 9) + 7 * g(lamp, 24)
    wn = .16 * g(win, 3) + .13 * g(win, 10)
    a = 1 - (1 - lp.clip(0, .72)) * (1 - wn); a = np.where(a < .006, 0, a)
    k = (lp / np.maximum(lp + wn, 1e-6))[..., None]; col = k * [255, 196, 112] + (1 - k) * [255, 208, 142]
    return np.dstack([np.where(a[..., None] > 0, col, 0), a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path)
    a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    base = np.array(Image.open(a.scene / 'base_reference.png')); w = windows(base[..., :3]); l = lamps(base[..., :3])
    white = lambda m: np.dstack([np.where(m[..., None] * 255 >= .5, 255., 0).repeat(3, -1), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=surfaces(base, l, np.array(Image.open(a.scene / 'occlusion_front.png'))[..., 3]), light_glow=glow(w, l)).items():
        v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'window_px': int((w > .5).sum()), 'per_window': {k: int((w[y0:y1, x0:x1] > .5).sum()) for k, (x0, y0, x1, y1) in WIN.items()}, 'panes': windows.panes, 'lamp_px': int((l > .5).sum())}))
