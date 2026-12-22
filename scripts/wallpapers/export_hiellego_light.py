#!/usr/bin/env python3
"""Hiellego LIGHT: glazing mask, wall sconces, their light on brick and pavement and a soft glow, registered to BASE V8.

Only fittings painted in the frozen BASE are used: seven tall up/down cylinders on the right facade and four small ones on
the left. Walls are planes parallel to the street, so every sconce lights its own wall in metres of that wall.
Which windows burn is a renderer decision; `level` below is the suggested evening state used in the previews.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); H, W = 941, 1672
VX, HY = 570., 668.                                    # vanishing point of the street
DR, DL, F, EYE = 16., 10., 1100., 1.6                  # metres to the right and left wall, focal length in px, eye height; approximate
# glazed openings: id -> (level, x0, top at x0, x1, top at x1, bottom at x0, bottom at x1, max r-b, rise of the arch)
R, C = 52, 17
WIN = {
    'r_up_0': (1., 1615, 172, 1672, 128, 401, 391, R, 0), 'r_up_1': (1., 1366, 262, 1484, 226, 468, 443, R, 20), 'r_up_2': (.30, 1214, 345, 1281, 320, 496, 482, R, 12), 'r_up_3': (.95, 1113, 392, 1155, 378, 519, 511, R, 6),
    'r_up_4': (.85, 1037, 428, 1068, 419, 541, 536, R, 6), 'r_up_5': (0., 981, 455, 1002, 450, 551, 547, 40, 1), 'r_up_6': (.8, 936, 478, 952, 473, 560, 557, 40, 0),
    'r_up_7': (0., 900.6, 515, 910.6, 511, 555, 552, R, 2), 'r_up_8': (.7, 875, 523, 883.4, 519, 563, 560.5, R, 2), 'r_up_9': (.7, 851.4, 532, 859.6, 528, 568, 566, R, 2), 'r_up_10': (0., 830, 540, 837, 537, 573, 571, R, 2),
    'r_low_0': (1., 1617, 503, 1672, 497, 762, 768, R, 0), 'r_low_1': (1., 1366, 540, 1484, 525, 737, 748, R, 0), 'r_low_2': (1., 1214, 560, 1281, 552, 692.5, 694, R, 0), 'r_low_3': (1., 1113, 574, 1155, 569, 686.5, 688, R, 0),
    'r_low_4': (1., 1037, 584, 1067.5, 581, 683, 684, R, 0), 'r_low_5': (.9, 981, 592, 1002, 590, 681, 682, R, 0), 'r_low_6': (.9, 936, 599, 952, 597, 677.5, 678.5, R, 0), 'r_low_7': (.35, 901, 604, 910.6, 602, 674, 675, R, 0),
    'r_low_8': (.8, 875.6, 608, 883.6, 606, 673, 673.5, R, 0), 'r_low_9': (.8, 851.6, 611, 859.2, 610, 672, 673, R, 0), 'r_low_10': (0., 831, 615, 836.8, 614, 669.5, 670, R, 0),
    'bridge_1': (.85, 280, 398, 352.5, 399, 441, 442, 26, 0), 'bridge_2': (.85, 375, 401, 452, 402, 444, 445, 26, 0), 'bridge_3': (.85, 475, 403, 548.5, 404, 446, 447, 26, 0), 'bridge_4': (.85, 568, 406, 638, 407, 447.5, 448.5, 26, 0),
    'bridge_5': (.85, 657, 409, 724, 410, 449.5, 450.5, 26, 0), 'bridge_6': (.85, 743.5, 412, 810, 413, 451.5, 453, 26, 0),
    'l_tall_0': (1., 0, 322, 24, 336, 509, 515, 24, 0), 'l_tall_1': (1., 64, 368, 84, 379.5, 526, 530, 20, 0), 'l_tall_2': (.30, 119.5, 403, 134, 411, 542.5, 547, C, 0), 'l_tall_3': (.9, 164, 430, 171.6, 435.4, 552.5, 557, C, 0),
    'l_tall_4': (.9, 198, 451, 205, 455, 564, 566, C, 0), 'l_tall_5': (0., 227.5, 470.5, 233, 474, 572.5, 575, C, 0), 'l_tall_6': (.8, 251.5, 484.5, 255.6, 487.5, 580, 582, C, 0),
    'l_low_0': (.9, 0, 597, 14.4, 605, 695, 692, C, 0), 'l_low_1': (0., 62.5, 607, 79, 613, 690, 688.5, C, 0), 'l_low_2': (.8, 119, 614.5, 131, 619.5, 685.5, 684.5, C, 0), 'l_low_3': (0., 163, 620, 171.6, 624, 682, 681, C, 0),
    'l_low_4': (.8, 198, 625, 204.6, 627.5, 679, 678.5, C, 0), 'l_low_5': (.8, 227, 627, 231.6, 629.5, 676.5, 676, C, 0), 'l_low_6': (0., 251, 631, 255, 632.5, 674.5, 674, C, 0),
    'l_up_a1': (0., 15.5, 0, 32.5, 0, 37.5, 55.5, C, 0), 'l_up_a2': (.75, 11, 119, 30.6, 141, 226, 242, C, 0), 'l_up_b1': (.75, 75.8, 15, 90, 32, 110, 127, C, 0), 'l_up_b2': (0., 73.5, 186, 87.4, 200, 277.5, 291, C, 0),
    'l_up_c1': (0., 128, 0, 137.6, 0, 9, 24, C, 0), 'l_up_c2': (.7, 125, 82.5, 136.2, 96, 169, 179.5, C, 0), 'l_up_c3': (.7, 124, 235, 135, 246, 321, 330.5, C, 0), 'l_up_d1': (0., 173, 0, 181, 0, 67.5, 79, C, 0),
    'l_up_d2': (0., 171.6, 130, 180, 139.5, 220, 229, C, 0), 'l_up_d3': (.7, 169.4, 276, 176.6, 282.5, 358, 365, C, 0), 'l_up_e1': (.7, 204.4, 46, 210, 54, 120, 127.5, C, 0), 'l_up_e2': (.7, 203, 179, 208.6, 186, 255, 261, C, 0),
    'l_up_e3': (0., 201.6, 307.5, 207.6, 314, 386, 391, C, 0), 'l_up_f1': (0., 231, 106, 236, 114, 157.5, 165, C, 0), 'l_up_f2': (0., 229.6, 217.5, 233.4, 221.5, 282.5, 287, C, 0), 'l_up_f3': (.65, 227.8, 332, 233, 339, 411, 416, C, 0),
    'l_up_g1': (.65, 256, 54, 259.6, 56.8, 95, 100, C, 0), 'l_up_g2': (0., 256, 139, 260, 144, 194, 197.5, C, 0), 'l_up_g3': (.65, 253, 245, 256.4, 248, 307.5, 311, C, 0), 'l_up_g4': (0., 252, 355, 256, 359, 430, 434, C, 0),
    'tower_1': (.7, 1070.6, 21, 1099, 22, 53.5, 55, C, 11), 'tower_2': (0., 1074, 121.6, 1106.8, 123, 174.6, 175.4, C, 0), 'tower_3': (0., 1176.6, 27, 1202.8, 29, 64, 65.2, C, 10), 'tower_4': (.7, 1226, 33, 1252.2, 35, 68.2, 70, C, 10)}
# sconces: id -> cylinder x0, x1, top, bottom
RIGHT = {'sconce_r1': (1509.5, 1524.5, 356., 404.5), 'sconce_r2': (1290.7, 1302.7, 432.5, 469.2), 'sconce_r3': (1159.5, 1167.5, 470., 499.5), 'sconce_r4': (1070., 1076.6, 499.4, 524.6),
         'sconce_r5': (1001.8, 1008., 520., 541.), 'sconce_r6': (951., 956.8, 532.6, 551.), 'sconce_r7': (911., 916.8, 549.6, 561.)}
LEFT = {'sconce_l1': (53.2, 61.6, 560.5, 576.), 'sconce_l2': (153., 160.7, 584.5, 595.), 'sconce_l3': (221., 227.5, 598., 607.5), 'sconce_l4': (247., 252.5, 603.5, 610.5)}
Y, X = np.mgrid[0:H, 0:W] + .5


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def poly(pts, k=8):
    x0, y0 = (int(np.floor(max(min(v), 0))) for v in zip(*pts)); x1, y1 = (int(np.ceil(max(v))) + 1 for v in zip(*pts)); im = Image.new('L', ((x1 - x0) * k, (y1 - y0) * k)); ImageDraw.Draw(im).polygon([((x - x0) * k, (y - y0) * k) for x, y in pts], fill=255)
    o = np.zeros((H, W)); a = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX)) / 255.; o[y0:min(y1, H), x0:min(x1, W)] = a[:H - y0, :W - x0]; return o


def opening(q):
    _, x0, t0, x1, t1, b0, b1, _, rise = q; u = np.linspace(0, 1, 17); return [(x0 + (x1 - x0) * v, t0 + (t1 - t0) * v - rise * 4 * v * (1 - v)) for v in u] + [(x1, b1), (x0, b0)]


def windows(c, front):
    """Glass is what is neither a dark bar nor brick or stone inside a measured opening. The bar level follows each window."""
    lu = c @ L; rb = c[..., 0] - c[..., 2]; m = np.zeros((H, W)); lit = np.zeros((H, W)); per = {}
    for k, q in WIN.items():
        p = poly(opening(q)); z = p > .5; d, g0 = np.percentile(lu[z], (6, 65)); cut = np.clip(d + .42 * (g0 - d), 34, 67 if q[3] - q[1] > 40 and q[7] == R else 60)
        g = ss(cut - 5, cut + 7, lu) * (1 - ss(q[7], q[7] + 12, rb)); hole, n = ndi.label((g < .5) & z); size = np.bincount(hole.ravel())
        pin = np.isin(hole, [i for i in range(1, n + 1) if size[i] <= 7]); g = np.where(pin, 1, g) * p             # specks of texture in a pane, not bars
        lab, n = ndi.label(g > .5); size = np.bincount(lab.ravel()); g = np.where(ndi.binary_dilation(np.isin(lab, [i for i in range(1, n + 1) if size[i] >= 6])), g, 0) * (1 - front)
        m = np.maximum(m, g); lit = np.maximum(lit, g * q[0]); ys, xs = np.where(g > .02); per[k] = dict(level=q[0], bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], mask_pixels=int((g > .5).sum()))
    return m, lit, per


def rims(c):
    """Open ends of the cylinders: the lower one is seen from below as a thin ellipse, the upper one only as an edge."""
    m = np.zeros((H, W))
    for x0, x1, y0, y1 in (*RIGHT.values(), *LEFT.values()):
        cx, r = (x0 + x1) / 2, (x1 - x0) / 2; b = max(.95, .23 * r); m = np.maximum(m, np.clip((1 - np.hypot((X - cx) / (r - .2), (Y - y1 + b * .9) / b)) * b + .5, 0, 1)); m = np.maximum(m, .8 * np.clip(r - .3 - abs(X - cx) + .5, 0, 1) * np.clip(1.1 - abs(Y - y0 - .3), 0, 1))
    return m


def beam(du, dv, off):
    """Irradiance on the wall from a small source `off` metres before it, shining along +dv in a soft cone."""
    r = np.sqrt(du ** 2 + dv ** 2 + off ** 2); cos = dv / r; return ss(.66, .96, cos) * off / r ** 3


def surfaces(base, pl, lamp, win):
    wall_r = (X > 818) * ss(-3, 2, Y - np.where(X < 909, 497 - (X - 820) * .41, 422 - (X - 908) * .735)); wall_l = (X < 268) * ss(-2, 2, Y - (322 + X * .575)) * 1.
    E = np.zeros((H, W)); s = np.maximum(X - VX, 1); zr, hr = F * DR / s, EYE + (HY - Y) * DR / s; q = np.maximum(VX - X, 1); zl, hl = F * DL / q, EYE + (HY - Y) * DL / q; e = np.zeros((H, W))
    for side, (z, h, wall, D, off, gain) in ((RIGHT, (zr, hr, wall_r, DR, .30, 1.)), (LEFT, (zl, hl, wall_l, DL, .22, .30))):
        for x0, x1, y0, y1 in side.values():
            cx = (x0 + x1) / 2; k = abs(cx - VX); z0 = F * D / k; up, dn = (EYE + (HY - v) * D / k for v in (y0, y1)); e += gain * wall * (beam(z - z0, h - up + .12, off) + beam(z - z0, dn - h + .12, off))
    e = .86 * (1 - np.exp(-(e / .42) ** .75)) * pl['main']
    # pools under the right sconces, on the pavement in front of the wall
    Z = F * EYE / np.maximum(Y - HY, 1.5); GX = (X - VX) * Z / F; g = np.zeros((H, W))
    for x0, x1, y0, y1 in RIGHT.values():
        k = (x0 + x1) / 2 - VX; hgt = EYE + (HY - y1) * DR / k; r2 = (Z - F * DR / k) ** 2 + (GX - DR + .3) ** 2; g += 1 / (1 + r2 / (.42 * hgt) ** 2) ** 2.2
    e += .46 * (1 - np.exp(-1.2 * g)) * pl['front'] * (X > 700)
    cyl = np.zeros((H, W))
    for x0, x1, y0, y1 in (*RIGHT.values(), *LEFT.values()): cyl = np.maximum(cyl, np.clip(X - x0 + 1, 0, 1) * np.clip(x1 + .4 - X, 0, 1) * np.clip(Y - y0 + 1, 0, 1) * np.clip(y1 + 1 - Y, 0, 1))
    e *= (1 - cyl) * (1 - lamp) * (1 - win) * base[..., 3] / 255.; e = np.where(e < .010, 0, e); warm = (base[..., :3] * [1.12, .92, .66] + [12, 6, 0]).clip(0, 255); return np.dstack([warm, e * 255])


def glow(lit, lamp):
    g = ndi.gaussian_filter; sc = np.zeros((H, W)); lp = 0                       # halo grows with the size of the fitting
    for i, side in enumerate((RIGHT, LEFT)):
        for x0, x1, y0, y1 in side.values():
            z = np.zeros((H, W)); c = np.s_[int(y0) - 3:int(y1) + 4, int(x0) - 3:int(x1) + 4]; z[c] = lamp[c]; r = (x1 - x0) / 2; lp = lp + (.62 * g(z, .55 * r) + 1.5 * g(z, 1.7 * r) + 2.6 * g(z, 4.6 * r)) * (.8 if i else 1.)
    wn = .15 * g(lit, 3) + .12 * g(lit, 10) + .08 * g(lit, 30); a = 1 - (1 - .72 * (1 - np.exp(-lp / .72))) * (1 - wn); a = np.where(a < .006, 0, a); t = (lp / np.maximum(lp + wn, 1e-6))[..., None]; return np.dstack([t * [255, 200, 120] + (1 - t) * [255, 208, 142], a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    base = np.array(Image.open(a.scene / 'base_reference.png').convert('RGBA')).astype(float); pl = {k: np.array(Image.open(a.scene / f'occlusion_{k}.png'))[..., 3] / 255. for k in ('main', 'front')}
    w, lit, per = windows(base[..., :3], pl['front']); l = rims(base[..., :3]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=surfaces(base, pl, l, w), light_glow=glow(lit, l)).items():
        v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {k: [round((v[0] + v[1]) / 2, 1), round((v[2] + v[3]) / 2, 1)] for k, v in {**RIGHT, **LEFT}.items()}, 'lamp_px': int((l > .5).sum())}))
