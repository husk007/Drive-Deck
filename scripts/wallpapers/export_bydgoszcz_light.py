#!/usr/bin/env python3
"""Bydgoszcz granaries LIGHT: glazing of the granaries and the town, the one lantern of BASE, warm ground floodlights on the three half-timbered gables, and the reflection of all this on the Brda.

No night photograph could be fetched, so the arrangement is the project's own. The part of light_on_surfaces inside water_mask is the reflection; it can be split off with that mask and moved with the waves.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_bydgoszcz_base_v2 as R

H, W, L = R.H, R.W, R.LUM
Y, X = R.YY + .5, R.XX + .5
LAMP = (133., 558., 571., 5.2, 3.6)                                        # centre x, glass top and bottom, half width top and bottom
# granaries: id, x0, y0, x1, y1, glazing bar x, y, evening level (0 = dark)
WIN = [('left_attic', 734.2, 361, 750.2, 389.4, 742.2, 375.6, .7), ('left_3a', 684.2, 440.4, 700.2, 468, 693, 454, 0), ('left_3b', 735, 437.4, 751, 467.4, 744, 452.6, .78), ('left_3c', 787.6, 435.4, 805.6, 466, 796.6, 449.4, .74), ('left_2a', 657, 518, 673.4, 547.4, 665, 532, .8), ('left_2b', 735, 516, 752, 545, 743, 529.6, .84), ('left_2c', 816.4, 514, 834, 545, 825.6, 527.8, 0),
       ('left_1a', 657, 596, 673.6, 629, 665, 611, .84), ('left_1b', 734.6, 595.4, 752.6, 630, 743.8, 611.4, 0), ('left_1c', 816, 592.5, 834, 628, 824.8, 610, .86), ('left_door', 661, 672, 675, 728, 667.4, 685.8, .92),
       ('middle_attic_a', 980.6, 243.8, 993, 270.6, 986.6, 255, .6), ('middle_attic_b', 1072, 234, 1082.4, 261.6, 1077.6, 245.6, 0), ('middle_4a', 955.2, 324.6, 972, 356, 964.4, 338.2, 0), ('middle_4b', 1090.6, 314, 1109.6, 345.6, 1100.6, 328.8, .72), ('middle_3a', 955.6, 406, 973, 437, 964.2, 420.6, .78), ('middle_3b', 1091, 397.2, 1110, 430, 1101.2, 411.6, .8),
       ('middle_2a', 955.4, 493, 973.4, 525, 965.8, 507.6, .82), ('middle_2b', 1091.6, 488, 1111, 522.6, 1101.6, 503.8, 0), ('middle_1a', 955.4, 579, 975, 614, 965.4, 595.6, .86), ('middle_1b', 1091.6, 576.4, 1111, 613, 1102.2, 593.2, .88),
       ('right_attic', 1363, 389, 1383, 420.4, 1372.8, 403.6, .7), ('right_2a', 1307.4, 476, 1326.6, 511.4, 1317, 492, .8), ('right_2b', 1363.6, 473, 1384, 508.4, 1373.8, 489, .82), ('right_2c', 1425, 469.4, 1445, 506, 1434.4, 486.4, 0), ('right_1a', 1308.6, 570, 1329, 606, 1319.4, 586.4, 0), ('right_1b', 1365, 568.6, 1385.6, 605, 1375.6, 585, .86), ('right_1c', 1425.4, 566.6, 1447, 603, 1437, 583.4, .84),
       ('right_door', 1313, 667, 1346, 716, 1330.5, 683.8, .95), ('right_side_door', 1426.6, 666.6, 1447.4, 716, 1437.6, 682.6, .9), ('side_wall_a', 1579.6, 674, 1592, 705, 1586, 689.4, .74), ('side_wall_b', 1631.6, 678, 1642, 707, 1637, 692.4, 0)]
DORMERS = [('dormer_middle_1', 1169, 218, 1203, 243, .62), ('dormer_middle_2', 1275, 252, 1310, 278, 0), ('dormer_right_1', 1507, 394, 1535, 413, .6), ('dormer_right_2', 1605, 423, 1633, 442, 0)]
# town: x0, y0, x1, y1 around the frame; panes are the dark neutral pixels inside
P = 21.5
TOWN = [(f'long_top_{k + 1}', x, 545 - .0585 * x - 1, x + 8, 575 - .061 * x) for k, x in enumerate((1.5, 23, 47.5, 69.5, 91.5, 113, 134.5, 156, 177.5, 199, 220.5, 242, 263.5, 285, 306.5, 328))] + [(f'long_mid_{k + 1}', 4.5 + P * k, 597 - .037 * P * k - 1, 13 + P * k, 625 - .022 * P * k) for k in range(16)] + [(f'long_ground_{k + 1}', 3.5 + P * k, 647.5, 13 + P * k, 679) for k in range(16)] \
    + [(f'neighbour_{r}{c + 1}', 354 + 20 * c, y0, 363 + 20 * c, y1) for r, y0, y1 in ((3, 570, 592), (2, 608, 632), (1, 651, 675)) for c in range(3)] + [(f'white_{r}{c}', x, y0, x + 11, y0 + 24) for r, y0 in ((2, 593), (1, 646)) for c, x in ((1, 553.4), (2, 580.4), (3, 606.4))] \
    + [(f'red_3{c + 1}', x - 5, 544, x + 5, 578) for c, x in enumerate((428, 450.4, 473, 496, 519.3))] + [(f'red_2{c}', x - 5, 598, x + 5, 631) for c, x in ((2, 449.7), (3, 472.8), (4, 495.4))] + [(f'red_1{c}', x - 6, 650, x + 6, 682) for c, x in ((1, 427.4), (2, 449.7), (4, 494.8), (5, 518))] + [('red_door', 467, 652, 480, 692)]
LEFT = [(733, 303), (614, 508), (619, 517), (619, 737), (866, 739), (866, 520), (878, 495)]
MIDDLE = [(1028, 112), (850, 396), (864, 402), (868, 500), (868, 739), (1227, 742.5), (1229, 377)]
BEAMS = [(642, 735.5), (716, 736.4), (790, 737.4), (846, 738), (900, 738.8), (986, 739.6), (1064, 740.4), (1172, 741.4), (1256, 742.6), (1292, 743), (1398, 743.6), (1470, 744), (1532, 744.2)]


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def rect(x0, y0, x1, y1): return np.clip(X + .5 - x0, 0, 1) * np.clip(x1 - X + .5, 0, 1) * np.clip(Y + .5 - y0, 0, 1) * np.clip(y1 - Y + .5, 0, 1)


def facades():
    """The three gables without roofs, and the side walls."""
    right = R.polys([np.r_[R.AL[::-1], R.AR[1:], [[1551, 744.4], [1230, 742]]]]); side = R.polys([[(1553, 644), (W + 2, 656), (W + 2, 748), (1551, 745)]]); gap = R.polys([[(1230, 400), (1300, 418), (1300, 560), (1230, 742)]]) * (1 - right)
    return R.polys([LEFT]), R.polys([MIDDLE]) * (1 - right), right, np.maximum(side, gap)


def windows(c, back, main):
    lu, rb = c @ L, ndi.gaussian_filter(c[..., 0] - c[..., 2], .4); m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}; g = np.random.default_rng(8100); fronts = np.maximum.reduce(facades()); items = []
    for n, x0, y0, x1, y1, vx, hy, v in WIN: bar = np.maximum(np.clip(1.25 - abs(X - vx), 0, 1), np.clip(1.15 - abs(Y - hy), 0, 1)); items.append((n, rect(x0, y0, x1, y1) * (1 - .92 * bar) * main, (x0, y0, x1, y1), v))
    for n, x0, y0, x1, y1, v in DORMERS: items.append((n, rect(x0, y0, x1, y1) * ss(4, -4, rb) * ss(92, 80, lu) * ss(52, 62, lu) * main, (x0, y0, x1, y1), v))
    pane = ss(132, 104, lu) * ss(24, 12, rb) * back
    for n, *b in TOWN:
        if n.startswith('red_') and n != 'red_door':                         # round-headed, warm reflections of the first master in the glass: shape drawn, one middle post
            cx, h = (b[0] + b[2]) / 2, 4.6 if n.startswith('red_1') else 3.6; own = np.clip(h - np.hypot(X - cx, np.minimum(Y - b[1] - h - 1, 0)) + .5, 0, 1) * np.clip(b[3] - 2.5 - Y, 0, 1) * (1 - .85 * np.clip(1.1 - abs(X - cx), 0, 1)) * back
        elif n == 'red_door': own = rect(*b) * pane
        else:                                                               # straight casements: one clean column and row profile for the whole window
            q = np.s_[int(b[1]):int(b[3]) + 1, int(b[0]):int(b[2]) + 1]; z = pane[q]; cp = ss(.25, .75, np.median(z[4:-4], 0)); rp = ss(.2, .6, (z * cp).sum(1) / max(cp.sum(), .5)); own = np.zeros((H, W)); own[q] = cp[None] * rp[:, None] * rect(*b)[q] * back[q]
        items.append((n, own, b, float(g.choice([0, 0, 0, .56, .64, .72, .8])) if n != 'red_door' else 0.))
    for i, (n, own, (x0, y0, x1, y1), v) in enumerate(items):
        r = np.random.default_rng(8200 + i); t = np.clip((Y - y0) / (y1 - y0), 0, 1); own = own * np.clip((1 - .30 * ss(.35, 1, t)) * r.uniform(.86, 1) * (1 + .14 * np.exp(-((t - .22) / .14) ** 2)), .3, 1); m = np.maximum(m, own); lit = np.maximum(lit, own * v)
        per[n] = dict(level=v, bbox_xyxy=[max(int(x0) - 1, 0), int(y0) - 1, min(int(x1) + 2, W), int(y1) + 2], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def flood(c, main):
    """Small floodlights stand along the feet of the gables: joined pools below, soft separate cones above, the verge stays dark."""
    left, mid, right, side = facades(); lu = c @ L; rel = lu - ndi.gaussian_filter(lu, 2); e = np.zeros((H, W))
    for m, xs, h in ((left, BEAMS[:4], 235), (mid, BEAMS[4:8], 340), (right, BEAMS[8:], 235)):
        foot = np.interp(X, *zip(*BEAMS)); up = np.clip(foot - Y, 0, None); s = np.zeros((H, W))
        for x, _ in xs: s += np.exp(-((X - x) / (15 + .15 * up)) ** 2) / (1 + (up / 210) ** 1.2)
        v = 1 - np.exp(-1.25 * s); e = np.maximum(e, m * np.clip((.12 + .80 * v) * np.exp(-(up / h) ** 1.5 * .85) * ss(-2, 10, up + 4), 0, .92))
    under = .30 * side * np.exp(-np.clip(np.interp(X, *zip(*BEAMS)) - Y, 0, None) / 70); shadow = 1 - .38 * ss(0, 1, ndi.gaussian_filter(((c[..., 0] < 75) & (lu < 62)) * 1., (1, .8)))            # timbers catch less light than the plaster
    return np.maximum(e, under) * main * np.clip(1 + .006 * rel, .85, 1.12) * shadow


def street(c, back, front, main, lit, fence, wm):
    """Lantern pool, window glow on the walls, spill of the floodlights on the paving and the crest of the quay."""
    x, y = LAMP[0], 566.; g = ndi.gaussian_filter; d2 = ((X - x) / 46) ** 2 + ((Y - y) / 58) ** 2; wall = back * np.clip(.66 / (1 + d2) ** 1.25 + .15 * ss(560, 700, Y) + np.clip(g(lit, (8, 8)) * .8, 0, .34), 0, .8); grey = ss(24, 10, c[..., 0] - c[..., 2]); wall *= 1 - .75 * grey * (Y < 560)
    crest = np.interp(X, *zip(*[(0, 734.6), (400, 737.6), (617, 740.6), (870, 743), (1232, 746.4), (1672, 750)])); pave = front * (1 - wm) * (Y < crest); ys = np.where(X < 617, 716, 742)
    pool = .72 * np.exp(-((X - x) / 74) ** 2 - ((Y - 722) / 22) ** 2); near = np.zeros((H, W))
    for bx, by in BEAMS: near = np.maximum(near, .60 * np.exp(-((X - bx) / 34) ** 2))
    p = pave * np.clip(np.maximum.reduce([pool, near * (X > 612), np.full((H, W), .10)]), 0, .8); face = front * (1 - wm) * (Y >= crest) * .12 * np.exp(-(Y - crest) / 12) * (X > 600)
    return wall, (p + face) * (1 - fence)


def water(c, wm, em):
    """Rippled mirror under a bent waterline: rows are read upwards from the shore of each column, broken by the ripples drawn in BASE."""
    lu = c @ L; ye = np.interp(X, *zip(*R.SHORE)); d = np.clip(Y - ye, 0, None); r = np.zeros((H, W, 3))
    for i in range(3):
        v = ndi.map_coordinates(ndi.gaussian_filter(em[..., i], (5, 1.4)), [np.clip(ye - 1.9 * d, 0, H - 1), X - .5], order=1, mode='nearest'); r[..., i] = .45 * ndi.gaussian_filter(v, (10, 2.6), mode='nearest') + .60 * ndi.gaussian_filter(v, (26, 4.0), mode='nearest')
    in_w = wm > .5; k = lambda q: ndi.gaussian_filter(np.where(in_w, lu, 0), q) / np.maximum(ndi.gaussian_filter(in_w * 1., q), 1e-3); rip = k((.6, 1.4)) - k((9, 22)); s = r.max(2) * np.clip(1 + .055 * rip, .42, 1.55) * ss(-2, 16, d) * np.interp(d, [0, 30, 160], [.9, 1., .55]); return (1 - np.exp(-1.15 * s)) * wm * .90, r / np.maximum(r.max(2, keepdims=True), 1e-4) * 255


def build(base, pl, fence, wm):
    c = base[..., :3]; back, main, front = pl['back'], pl['main'], pl['front']; w, lit, per = windows(c, back, main); g = ndi.gaussian_filter; x, y0, y1, a0, a1 = LAMP
    lamp = R.polys([[(x - a0, y0), (x + a0, y0), (x + a1, y1), (x - a1, y1)]]) * ss(100, 140, c @ L); fl = flood(c, main); wall, quay = street(c, back, front, main, lit, fence, wm)
    tot, acc = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in ((fl, c * [1.34, 1.05, .70] + [6, 3, 0]), (wall, c * [1.24, 1.05, .76] + [4, 2, 0]), (quay, c * [1.30, 1.10, .78] + [6, 3, 0])): acc += col * (a * (1 - tot))[..., None]; tot += a * (1 - tot)
    rgb = acc / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94) * (1 - .94 * np.minimum(1.4 * w, 1)) * (1 - lamp); em = np.clip(rgb, 0, 255) / 255 * a[..., None] * np.array([.62, .64, .70]) + lit[..., None] * np.array([1., .74, .40]) * 1.1 + (g(lamp, (3, 1.6)) * 14)[..., None] * [1., .72, .38]
    ra, rc = water(c, wm, em); a = np.where(wm > .5, ra, a); rgb = np.where(wm[..., None] > .5, rc, rgb); a[a < .012] = 0
    lp = .55 * g(lamp, 1.8) + 1.0 * g(lamp, 5) + 2.2 * g(lamp, 15); wn = .12 * g(lit, 3) + .06 * g(lit, 13); fh = .03 * g(fl, 9) + .05 * g(fl, 34); dry = g(1 - wm, 5); ga = (1 - (1 - .78 * (1 - np.exp(-lp / .78))) * (1 - wn) * (1 - fh)) * dry; ga = np.where(ga < .006, 0, ga); s = np.maximum(lp + wn + fh, 1e-6)[..., None]
    return w, lamp, per, np.dstack([rgb.clip(0, 255), a * 255]), np.dstack([(lp[..., None] * [255, 204, 130] + wn[..., None] * [255, 204, 134] + fh[..., None] * [255, 216, 156]) / s, ga * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); D = Path('assets/wallpapers'); ap.add_argument('--scene', type=Path, default=D / 'scenes/bydgoszcz-spichrze'); ap.add_argument('--master', type=Path, default=D / 'candidates/bydgoszcz-spichrze-alpha-repair-20261212/repaired-master-v2.png'); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    _, fence, wt = R.build(np.array(Image.open(a.master).convert('RGBA'))); wm = (wt > .5) * 1.; w, lamp, per, sf, gl = build(rd('base_reference'), {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}, fence, wm); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(lamp), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {'quay_lamp_1': dict(mask_pixels=int((lamp > .5).sum()))}, 'surface_alpha_max': int(sf[..., 3].max())}))
