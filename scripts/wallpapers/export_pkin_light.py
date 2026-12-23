#!/usr/bin/env python3
"""Warsaw, Palace of Culture LIGHT: glazing mask, illuminated clock dial, seven lamp bowls, lamp light on the square, facade floodlighting, soft glow; registered to BASE V2.

The floodlighting follows a night photograph by NosyLens on Commons (18.10.2019, reference only): the setbacks light the tower from below, the clock storey is white,
the spire amber, the low wings stay dark. The real installation changes colour; this layer keeps a neutral warm white.
Ground model: horizon row 725, eye 1.7 m; the nearest four lamps then measure 6-7 m.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); H, W = 941, 1672; CX = W / 2; HY, EYE, F = 725., 1.7, 1100.
Y, X = np.mgrid[0:H, 0:W] + .5
# lamp bowls: outline of the pale diffuser (left, right, top row; left, right, bottom row), foot row of the post
LAMPS = {'x414': (396.5, 434, 549, 404.5, 425.5, 558, 795), 'x677': (667, 687, 635.6, 673.6, 681.6, 641, 761), 'x1070': (1058.6, 1081, 628.6, 1064.6, 1076, 634, 754.5), 'x1256': (1248, 1264, 653.6, 1253, 1259, 658, 749.5),
         'x147': (142, 153.4, 650.6, 145.6, 150, 654, 732), 'x487': (482.6, 493, 662.4, 486, 489.8, 665.6, 736), 'x1530': (1525.4, 1536, 666.4, 1529, 1532.6, 669.6, 735)}
DIAL = (1094.2, 201.4, 11.2, 9.6)                                            # centre and half axes of the clock dial
NOT_GLASS = [(1039, 483), (1205, 474), (1082, 585), (1105, 573), (1234, 603), (649, 651), (1336, 593), (1443, 609), (1321, 650), (1465, 657), (1466, 681), (1466, 698)]      # dark recesses that are not windows
# city glass facades: corners TL, TR, BR, BL, columns, rows, share of lit cells
QUADS = {'city_a_side': ([(0, 560), (25, 558), (25, 616), (0, 614)], 3, 9, .3), 'city_a_front': ([(25, 558), (97.5, 569), (97.5, 624), (25, 616)], 9, 9, .34), 'city_b_side': ([(98, 611), (118, 610), (118, 629), (98, 623)], 3, 4, .3), 'city_b_front': ([(118, 610), (155.5, 613), (155.5, 641), (118, 630)], 5, 5, .4),
         'city_d_side': ([(325, 636), (350, 641), (350, 687), (326, 678)], 3, 6, .3), 'city_d_front': ([(351, 641), (397.5, 648), (397.5, 694), (350, 687)], 6, 7, .4), 'drum_hall': ([(0, 650), (130, 660), (130, 703), (0, 700)], 20, 5, .14), 'drum_lobby': ([(0, 701), (130, 704), (130, 719), (0, 719)], 20, 2, .75),
         'rondo_front': ([(549, 516), (597, 516), (597, 630), (549, 630)], 8, 19, .30), 'rondo_side': ([(601, 512), (610.5, 513), (610.5, 630), (601, 630)], 2, 19, .35), 'city_e': ([(458, 624), (510, 621), (502, 659), (460, 650)], 7, 6, .35), 'right_tower': ([(1567, 546), (1629, 541), (1629, 691), (1567, 690)], 10, 24, .28), 'right_tower_side': ([(1556, 546), (1566, 546), (1566, 688), (1556, 664)], 2, 20, .28)}
ZONES = {'block_c': (170, 590, 246, 688, .34), 'white_row': (189, 697, 382, 722, .42), 'old_house_left': (394, 660, 497, 722, .4), 'old_house_right': (1480, 666, 1556, 735, .4), 'low_houses_right': (1568, 696, 1672, 725, .4)}
PARAPET = [(958, 545), (985, 543), (1036, 536), (1056, 531), (1059, 516), (1067, 516), (1070, 540), (1085, 552), (1110, 574), (1127, 600), (1139, 607), (1234, 607)]      # wings stand in front of the lit tower below this line
AMBER, WHITE, WARM = np.array([1.18, .95, .52]), np.array([1.22, 1.16, 1.03]), np.array([1.20, 1.09, .90])


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def poly(pts, k=6):
    im = Image.new('L', (W * k, H * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def windows(c, back, main, front):
    """Palace: dark or bluish openings in warm stone, boxed one by one, without mullions. City: evening state of single cells is already in the alpha."""
    lu = c @ L; rb = c[..., 0] - c[..., 2]; g = (main > .9) & (Y > 335) & (Y < 718) & ((rb < 6) & (lu < 175) | (lu < 58) & (rb < 16)); lab, _ = ndi.label(ndi.binary_opening(ndi.binary_closing(g, np.ones((3, 3))), np.ones((3, 3)))); m, lit, per, r = np.zeros((H, W)), np.zeros((H, W)), {}, np.random.default_rng(1953)
    for i, s in enumerate(ndi.find_objects(lab)):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop; w, h = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if not (4 <= w <= 24 and 5 <= h <= 62) or (lab[s] == i + 1).mean() <= .6 or 470 < cy < 506 and (cx < 1035 or cx > 1127) or any(abs(cx - a) < 5 and abs(cy - b) < 8 for a, b in NOT_GLASS): continue
        if 640 < cy < 660 and 910 < cx < 1020 and h < 21: y1 += 4                 # pale lower panes of the three middle windows
        if cx < 1310 and cx > 1285 and y1 > 709: y1 = 709                         # a post stands before this one
        q = np.s_[y0:y1, x0:x1]; bars = lambda ax: (lambda z: ss(.60, .84, z / np.median(z)))(np.percentile(lu[q], 65, axis=ax)); v = bars(0)[None, :] * bars(1)[:, None] * (1 - .8 * ss(14, 26, rb[q])); v = v * main[q] * (1 - front[q]); m[q] = np.maximum(m[q], v)
        hall = cy > 612 and w >= 15 or cx < 610 and cy > 670; p = r.random(); level = float(np.round((.80 + .2 * r.random()) if p < (.80 if hall else .42) else 0, 2)); lit[q] = np.maximum(lit[q], v * level); per[f'palace_{len(per) + 1:03d}'] = dict(level=level, bbox_xyxy=[x0, y0, x1, y1], mask_pixels=int((v > .5).sum()))
    city, n = np.zeros((H, W)), {}; loc = ndi.gaussian_filter(lu, 3); pane = ss(.70, .95, lu / np.maximum(loc, 1))
    for k, (q, nx, ny, share) in QUADS.items():
        a, b, cc, d = map(np.array, q); at = lambda u, v: tuple((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + cc * u) * v); j = 0
        for iy in range(ny):
            busy = r.choice([.45, .8, 1.7])                                      # whole floors are busy or empty
            for ix in range(nx):
                if r.random() > share * busy: continue
                e = .12; z = poly([at((ix + e) / nx, (iy + .22) / ny), at((ix + 1 - e) / nx, (iy + .22) / ny), at((ix + 1 - e) / nx, (iy + .88) / ny), at((ix + e) / nx, (iy + .88) / ny)], 4); city = np.maximum(city, z * pane * r.uniform(.35, .85)); j += 1
        n[k] = [j, nx * ny]
    for k, (x0, y0, x1, y1, share) in ZONES.items():
        q = np.s_[y0:y1, x0:x1]; dk = (lu[q] < .86 * ndi.gaussian_filter(lu, 6)[q]) & (back[q] > .9); lab, nn = ndi.label(dk); j = t = 0
        for i, s in enumerate(ndi.find_objects(lab)):
            h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
            if not (2 <= w <= 9 and 2 <= h <= 14) or (lab[s] == i + 1).mean() < .55: continue
            t += 1
            if r.random() < share: city[q][s] = np.maximum(city[q][s], r.uniform(.45, .9)); j += 1
        n[k] = [j, t]
    # Zlota 44: dark bands between the white ribs, cut into flats that shift from floor to floor
    z = poly([(243, 420), (284, 407), (303, 424), (327, 436), (325, 520), (320, 575), (325, 677), (241, 677), (245, 560)], 3) * back; band = (z > .9) & (lu < loc - 3); lab, nn = ndi.label(band); lab = np.where(band, lab * 40 + ((X + 5 * np.sin(lab * 2.4)) // 9).astype(int), 0); ids, inv = np.unique(lab, return_inverse=True); on = r.random(len(ids)) < .30; on[0] = False
    lv = r.uniform(.35, .85, len(ids)) * on; city = np.maximum(city, lv[inv].reshape(H, W)); n['zlota44'] = [int(on.sum()), len(ids) - 1]
    city = ndi.gaussian_filter(city, .35) * back * (1 - main) * (1 - front); m = np.maximum(m, city); lit = np.maximum(lit, city); return m, lit, per, n


def lamps(c, front):
    lu = c @ L; o = {}
    for k, (a, b, t, d, e, u, _) in LAMPS.items(): o[k] = poly([(a, t), (b, t), (e, u), (d, u)]) * front
    r = np.hypot((X - DIAL[0]) / DIAL[2], (Y - DIAL[1]) / DIAL[3]); o['clock'] = np.clip((1 - r) * DIAL[2] + .5, 0, 1) * ss(120, 205, lu); return o


def field(px, pz, py=0., n=(0, 1, 0)):
    o = 0
    for a, b, t, *_, foot in LAMPS.values():
        s = (foot - HY) / EYE; d = [((a + b) / 2 - CX) / s - px, 6. - py, F / s - pz]; r = np.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2 + .3); o = o + np.clip((n[0] * d[0] + n[1] * d[1] + n[2] * d[2]) / r, 0, 1) / r ** 2
    return o


def flood(c, main, win):
    """Upward light from the setbacks. Returns strength and colour gain; reliefs are lit from below, so their undersides are bright."""
    lu = c @ L; lim = np.interp(X, *zip(*PARAPET), left=-1, right=-1); reg = main * ss(1, -1.5, Y - lim); up = lambda y0, y1, lo, hi: np.clip((y0 - Y) / (y0 - y1), 0, 1) * (hi - lo) + lo
    fl = (X < 1042) & (Y > 452) & (X < np.interp(Y, [452, 476, 540], [1034, 1043, 1043])); fr = (X > 1127) & (Y > 442); rear = fr & (X > 1210)
    e = up(520, 350, .80, .46); e = np.where(Y < 345, up(345, 287, .74, .56), e); e = np.where(Y < np.interp(X, [1015, 1100, 1160, 1182], [290, 280, 272, 300]), .50, e)      # shaft, arcade storey, crest
    e = np.where((Y < 285) & (X > 1062) & (X < 1135) & (Y < np.interp(X, [1062, 1098, 1122, 1135], [283, 281, 272, 262])), up(283, 216, .76, .56), e); e = np.where(Y < 216, up(216, 170, .92, .80), e); e = np.where(Y < 170, up(170, 36, .92, .60), e)
    e = np.where(fl | fr, up(607, 455, .78, .50) - .14 * rear, e); e = np.where((fl | fr) & (Y < 508), e + .12 * ss(508, 480, Y), e)
    side = np.where(Y < 170, 0, np.where(Y < 216, ss(1111, 1113, X), np.where(e * 0 + (Y < 285) * (X < 1136) > 0, ss(1120, 1123, X), ss(1157, 1160, X)))); side = np.where(fr, ss(1200, 1203, X), np.where(fl, ss(1026, 1029, X), side)); e = e * (1 - .42 * side)
    v = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1.2, axis=0, order=1); e = e * np.clip(1 + .035 * v, .72, 1.22)                                                  # darker below than above = underside in BASE light
    t = ss(216, 210, Y)[..., None]; s = ss(172, 164, Y)[..., None]; gain = (WARM * (1 - t) + WHITE * t) * (1 - s) + AMBER * s; return np.clip(1.10 * e, 0, .94) * reg * (1 - .85 * win), gain


def surfaces(base, pl, lamp, win):
    c = base[..., :3]; sg = np.maximum((Y - HY) / EYE, 1.2); ground = field((X - CX) / sg, F / sg) * ss(727, 731, Y); near = ground / .020
    wall = field((X - CX) / ((733 - HY) / EYE * 3.0), F / ((733 - HY) / EYE * 3.0), np.clip((735 - Y) / 18., 0, 30), (0, 0, -1)) / .040      # facade taken about 20 m behind the lamps
    f, gain = flood(c, pl['main'], win); post = pl['front'] * (Y < 727); w = .50 * (1 - np.exp(-1.2 * wall ** .8)) * pl['main'] * ((X > 495) & (X < 1520) & (Y > 560)); g = .84 * (1 - np.exp(-1.0 * near ** 1.05)) * pl['front'] * (1 - post)
    a = np.maximum(np.maximum(f, w), g) * (1 - lamp) * (1 - .9 * win); a = np.where(a < .012, 0, a); fw = (f > np.maximum(w, g))[..., None]; return np.dstack([np.where(fw, c * gain + 6, c * [1.10, .93, .70] + [8, 4, 0]).clip(0, 255), a * 255]), f


def glow(lit, lm, f):
    g = ndi.gaussian_filter; lp = 0
    for k, z in lm.items():
        if k == 'clock': lp = lp + .25 * g(z, 3) + .5 * g(z, 12)
        else: r = max((LAMPS[k][1] - LAMPS[k][0]) / 2, 5); lp = lp + .55 * g(z, .3 * r) + 1.0 * g(z, 1.1 * r) + 2.4 * g(z, 3.0 * r)
    wn = .16 * g(lit, 3) + .12 * g(lit, 10); fh = .10 * g(f, 14) + .05 * g(f, 45); a = 1 - (1 - .72 * (1 - np.exp(-lp / .72))) * (1 - wn) * (1 - fh); a = np.where(a < .006, 0, a); s = np.maximum(lp + wn + fh, 1e-6)[..., None]
    return np.dstack([(np.asarray(lp)[..., None] * [255, 208, 138] + wn[..., None] * [255, 208, 142] + fh[..., None] * [255, 226, 184]) / s, a * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    base = rd('base_reference'); pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, lit, per, city = windows(base[..., :3], pl['back'], pl['main'], pl['front']); lm = lamps(base[..., :3], pl['front']); lm['clock'] = lm['clock'] * pl['main']; l = np.maximum.reduce(list(lm.values())); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255]); sf, f = surfaces(base, pl, l, w)
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=glow(lit, lm, f)).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'city_lit_of_cells': city, 'lamps': {k: dict(mask_pixels=int((v > .5).sum())) for k, v in lm.items()}, 'surface_alpha_max': int(sf[..., 3].max())}))
