#!/usr/bin/env python3
"""Gdansk Crane LIGHT: glazing mask, five quay lanterns, floodlit brick towers, eave lights washing the tiles, white light under the timber jetties, streaks on the Motlawa.

The arrangement follows two night photographs on Commons, by Wolskaola and Grazyna Adamczyk (reference only, no pixels copied).
The part of light_on_surfaces that lies inside water_mask is the reflection of these lights; it can be split off with that mask and moved with the waves.
"""
import argparse, json, warnings
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); H, W = 941, 1672
Y, X = np.mgrid[0:H, 0:W] + .5
WATER = 777.
# frames: id, x0, y0, x1, y1, level (0 = dark)
F = [(1333.5, 1360.5), (1378, 1405.5), (1422.5, 1448)]; GX = [(1485.5, 1512), (1528.5, 1556), (1572.5, 1597.5)]
WIN = [('a_up1', 23.5, 474, 48, 512, 0), ('a_up2', 73.5, 474, 98, 512, .72), ('a_up3', 122.5, 475, 147, 512, 0), ('a_mid1', 23, 548.5, 48, 590, .66), ('a_mid2', 73, 548.5, 98, 590, .74), ('a_mid3', 122.5, 549, 147, 590, 0), ('a_shop1', 16, 637, 50.5, 692, .9), ('a_door', 67.5, 637, 104, 690, .82), ('a_shop2', 119.5, 637, 153, 692, .9),
       ('b_round', 219, 419.5, 236.5, 437, .55), ('b_up1', 194, 475, 219, 514, .7), ('b_up2', 237.5, 475, 262.5, 514, 0), ('b_mid1', 193.5, 549, 220, 590.5, 0), ('b_mid2', 237, 549, 263, 590.5, .78), ('b_shop1', 187.5, 637.5, 220.5, 692.5, .88), ('b_shop2', 236, 637.5, 269, 692.5, .88),
       ('c_attic', 342, 433, 361, 454, .6), ('c_up1', 314, 488, 336.5, 520, .74), ('c_up2', 366.5, 488, 388, 520, 0), ('c_mid1', 314, 557, 336, 591.5, .7), ('c_mid2', 366.5, 557, 388, 591.5, .8), ('c_gate', 308.5, 645, 395.5, 697, .95),
       ('d_attic1', 475.5, 387.5, 486, 404.5, 0), ('d_attic2', 474.5, 427.5, 490, 449, .62), ('d_up1', 431.5, 479.5, 454.5, 518, 0), ('d_up2', 475, 479.5, 497.5, 518, .75), ('d_up3', 516.5, 480.5, 540, 519, .68), ('d_mid1', 431.5, 552, 454.5, 594, .8), ('d_mid2', 475, 552, 497.5, 594, 0), ('d_mid3', 516.5, 552.5, 540, 594, .6), ('d_shop1', 428, 638, 457, 694, .92), ('d_door', 473, 638, 501, 692, .8), ('d_shop2', 516, 638, 545, 694, .92),
       ('crane_left', 673.5, 445, 685.5, 472.5, .5), ('crane_right', 1091, 453, 1102, 480.5, .5),
       ('e_attic1', 1227.5, 400.5, 1233, 417.5, 0), ('e_attic2', 1226.5, 437.5, 1234.5, 458.5, .5), ('e_attic3', 1226.5, 478, 1237.5, 500, .6), ('e_up1', 1190.5, 523, 1206.5, 570, .72), ('e_up2', 1230, 523, 1246.5, 570, 0), ('e_up3', 1270.5, 523, 1286.5, 570, .72), ('e_mid1', 1190, 597, 1207.5, 632, 0), ('e_mid2', 1230.5, 597, 1247.5, 632, .66), ('e_mid3', 1270.5, 597, 1287.5, 632, 0), ('e_shop1', 1190, 658.5, 1209.5, 697.5, .85), ('e_door', 1226.5, 658, 1251.5, 690, .7), ('e_shop2', 1270.5, 658.5, 1288.5, 697.5, .85),
       ('f_attic1', 1350, 433.5, 1360.5, 456.5, 0), ('f_attic2', 1377.5, 418.5, 1405, 457.5, .6), ('f_attic3', 1422, 434.5, 1432.5, 458, 0), ('g_attic1', 1502, 441.5, 1512, 464.5, 0), ('g_attic2', 1528.5, 427.5, 1555.5, 465, 0), ('g_attic3', 1571.5, 443, 1582, 466, .5)]
for h, cols, rows in (('f', F, [(477.5, 515.5, (.7, 0, .62)), (537, 577.5, (0, .78, .7)), (598, 639.5, (.66, 0, .74)), (658.5, 697, (.82, .9, .82))]), ('g', GX, [(484, 522, (0, .72, 0)), (541.5, 582, (.7, .64, 0)), (601, 641, (0, .76, .7)), (659.5, 697, (.82, .9, .82))])):
    for r, (y0, y1, lv) in enumerate(rows): WIN += [(f'{h}_row{r + 1}_{c + 1}', x0, y0, x1, y1, lv[c]) for c, (x0, x1) in enumerate(cols)]
WIN += [('h_up', 1638.5, 496.5, 1658, 532.5, .68), ('h_mid', 1638.5, 568.5, 1658, 609.5, 0), ('h_shop', 1639.5, 653.5, 1659, 691.5, .8)]
ARCH = {'b_round': 8.7, 'd_shop1': 9, 'd_door': 9, 'd_shop2': 9, 'e_door': 7, 'crane_left': 5, 'crane_right': 5, 'e_attic1': 3, 'e_attic2': 4, 'e_attic3': 4}         # height of the rounded head
# lanterns: centre x, glass top, bottom, half width top, bottom
LAMPS = [(134.4, 628.3, 639.8, 5.6, 3.7), (650.4, 644.2, 657.2, 5.8, 3.5), (1116.6, 646.5, 657.4, 5.6, 3.5), (1466.8, 647.8, 658.8, 5.2, 3.8), (1647.8, 648, 658.6, 5.1, 3.3)]
# eaves of the tower roofs and the lower edges of the flared jetties (white light), native px
EAVES = [[(562, 436), (600, 423), (680, 421), (745, 423), (808, 427)], [(962, 430), (1050, 431), (1130, 432), (1168, 439)]]
RIDGES = [[(676, 276), (682, 420)], [(676, 276), (616, 424)], [(1056, 283), (1097, 430)], [(1056, 283), (1158, 432)]]
JETTY = [[(849, 220), (893, 222), (890, 262), (846, 261)], [(925, 222), (967, 224), (963, 265), (920, 264)], [(847, 317), (886, 317), (882, 336), (843, 336)], [(921, 318), (962, 318), (959, 338), (917, 338)], [(842, 499), (884, 500), (880, 524), (838, 522)], [(915, 500), (958, 500), (954, 526), (911, 524)]]
CRANE = [(806, 270), (846, 215), (874, 140), (946, 140), (992, 206), (968, 232), (961, 497), (1018, 604), (1002, 609), (956, 609), (956, 727), (828, 727), (828, 609), (746, 604), (823, 493), (811, 493), (809, 430)]


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def poly(pts, k=6):
    im = Image.new('L', (W * k, H * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def seg(p):
    """Distance to a polyline."""
    d = np.full((H, W), 1e9)
    for (ax, ay), (bx, by) in zip(p, p[1:]): t = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); d = np.minimum(d, np.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)))
    return d


def lamp_body():
    """Lantern heads and posts, which stand before some windows."""
    m = np.zeros((H, W), bool)
    for x, y0, y1, a, _ in LAMPS: m |= ((abs(X - x) < a + 2.5) & (Y > y0 - 15) & (Y < y1 + 3)) | ((abs(X - x) < 2.6) & (Y > y1) & (Y < 735))
    return m


def windows(c):
    """Panes inside measured frames. Bars are the columns and rows that break the profile of their window; brown wood is never glass."""
    lu = c @ L; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}; body = lamp_body()
    for n, x0, y0, x1, y1, level in WIN:
        s = np.s_[int(y0) - 1:int(y1) + 2, int(x0) - 1:int(x1) + 2]; p = lu[s]; x, y = X[s], Y[s]; rb = c[s][..., 0] - c[s][..., 2]
        box = ss(.6, 1.8, x - x0) * ss(.6, 1.8, x1 - x) * ss(.6, 1.8, y - y0) * ss(.6, 1.8, y1 - y); h = ARCH.get(n)
        if n == 'b_round': box = ss(8.0, 7.0, np.hypot(x - 227.8, y - 428.2))
        elif h: r = (x1 - x0) / 2; box = box * ss(-.4, .9, y - y0 - h * (1 - np.sqrt(np.clip(1 - ((x - x0 - r) / r) ** 2, 0, 1))))
        q = np.where(box > .5, p, np.nan); wood = ss(12, 24, ndi.gaussian_filter(rb, .5))
        with warnings.catch_warnings():
            warnings.simplefilter('ignore'); cp, rp = np.nan_to_num(np.nanmedian(q, 0), nan=np.nanmedian(q)), np.nan_to_num(np.nanmedian(q, 1), nan=np.nanmedian(q))
        bar = lambda v: ss(6, 15, abs(v - ndi.median_filter(v, 9, mode='nearest'))) * .85
        own = box * (1 - wood) * (1 - bar(cp)[None]) * (1 - bar(rp)[:, None]) * ~body[s]; m[s] = np.maximum(m[s], own); lit[s] = np.maximum(lit[s], own * level)
        per[n] = dict(level=level, bbox_xyxy=[int(x0) - 1, int(y0) - 1, int(x1) + 2, int(y1) + 2], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def lamps(c): lu = c @ L; return [poly([(x - a, y0), (x + a, y0), (x + b, y1), (x - b, y1)]) * ss(45, 95, lu) for x, y0, y1, a, b in LAMPS]


def flood(c, main):
    """Warm light on brick and tiles of the crane building, and white light on the flared undersides of the timber."""
    lu = c @ L; wood = poly(CRANE); base_tone = ss(20, 40, c[..., 0] - c[..., 2])
    eave = np.where(X < 885, np.interp(X, *zip(*EAVES[0])), np.interp(X, *zip(*EAVES[1]))); wall = main * (1 - wood) * (Y > eave) * (Y < 728); curve = np.where(X < 745, np.sqrt(np.clip(1 - ((X - 655) / 100) ** 2, 0, 1)), np.where(X > 1018, np.sqrt(np.clip(1 - ((X - 1090) / 84) ** 2, 0, 1)), .72))
    spots = np.exp(-((728 - Y).clip(0) / 210) ** 1.3) * (.80 + .20 * np.cos(2 * np.pi * (X - 655) / 58) * ss(560, 727, Y)); top = .42 * np.exp(-(Y - eave).clip(0) / 26) * (.8 + .2 * np.cos(2 * np.pi * X / 13.5)); e = np.clip((.30 + .62 * spots + top) * (.52 + .48 * curve), 0, .93) * wall
    # small lamps in the gutter light the tiles from below, hip lines carry a second row
    up = (eave - Y); roof = main * (1 - wood) * (Y <= eave) * (Y > 268) * ((X < 812) | (X > 960)); beads = .72 + .28 * np.cos(2 * np.pi * X / 13.5) * np.exp(-up.clip(0) / 22); wash = .34 * np.exp(-up.clip(0) / 95) + .56 * np.exp(-up.clip(0) / 20); hip = np.zeros((H, W))
    for r in RIDGES: hip = np.maximum(hip, np.exp(-seg(r) / 4.5))
    e = np.maximum(e, np.clip(wash * beads + .34 * hip, 0, .92) * roof); e = np.maximum(e, .12 * main * (1 - wood) * (Y < 280) * base_tone)
    white = np.zeros((H, W))
    for p in JETTY:
        q = poly(p); ys = [v[1] for v in p]; t = np.clip((Y - min(ys)) / (max(ys) - min(ys)), 0, 1); white = np.maximum(white, ndi.gaussian_filter(q, .5) * (.86 - .30 * abs(t - .55) * 2) * ss(14, 34, lu))
    white = np.maximum(white, .13 * wood * main * ss(12, 36, lu) * (.4 + .6 * ss(727, 300, Y)))
    under = .55 * wood * main * (Y > 606) * np.exp(-abs(X - 886) / 60) * ss(735, 640, Y) * ss(14, 40, lu); return np.maximum(e, under), white


def street(c, back, main, front, lit):
    """Pools of the five lanterns on walls and paving, and the evening glow of the ground floors."""
    e = np.zeros((H, W)); wall = np.maximum(back, main); pave = front * (Y < 735.5)
    for x, y0, y1, *_ in LAMPS: y = (y0 + y1) / 2; d2 = ((X - x) / 44) ** 2 + ((Y - y) / 46) ** 2; e = np.maximum(e, .74 / (1 + d2) ** 1.35 * wall); e = np.maximum(e, .80 * np.exp(-((X - x) / 62) ** 2) * pave)
    g = np.clip(ndi.gaussian_filter(lit * (Y > 630), (10, 16)) * 1.5, 0, 1); e = np.maximum(e, .62 * g * back * ss(560, 660, Y)); spill = np.clip(ndi.gaussian_filter1d((lit * (Y > 630)).max(0), 15) * .85, 0, .62); return np.maximum(e, spill[None] * pave), .20 * np.maximum(spill[None], 0) * front * (Y >= 735.5) * np.exp(-(Y - 735) / 14) * (Y < 779)


def water(c, wm, em):
    """Rippled mirror: light sources and lit walls stretched along the vertical, broken by the ripples drawn in BASE."""
    lu = c @ L; k = 1.5; n = H - int(WATER); src = WATER - np.arange(n)[:, None] * k; r = np.zeros((H, W, 3))
    for i in range(3):
        v = ndi.map_coordinates(ndi.gaussian_filter(em[..., i], (6, 1.0)), [np.broadcast_to(src, (n, W)) - .5, np.broadcast_to(np.arange(W), (n, W))], order=1, mode='nearest'); a = np.pad(v, ((60, 90), (0, 0)), mode='edge'); r[int(WATER):, :, i] = (.45 * ndi.gaussian_filter(a, (13, 2.2)) + .75 * ndi.gaussian_filter(a, (34, 3.4)))[60:-90]
    rip = ndi.gaussian_filter(lu, (.6, 1.2)) - ndi.gaussian_filter(lu, (9, 22)); wob = np.clip(1 + .16 * rip, .25, 2.0); s = r.max(2) * wob * np.interp(Y, [777, 800, 941], [1, .92, .50]); a = (1 - np.exp(-1.25 * s)) * wm * .92; col = r / np.maximum(r.max(2, keepdims=True), 1e-4); return a, col * 255


def build(base, pl, water_mask):
    c = base[..., :3]; w, lit, per = windows(c); lm = lamps(c); l = np.maximum.reduce(lm); w *= 1 - l; lit = lit * (1 - l)
    warm, white = flood(c, pl['main']); st, quay = street(c, pl['back'], pl['main'], pl['front'], lit); a = 1 - (1 - warm) * (1 - .85 * st); a = np.maximum(a, quay); a *= (1 - l) * (1 - .92 * w); dark = lamp_body() * 1.; a *= 1 - .8 * ndi.gaussian_filter(dark, .5) * ss(90, 60, c @ L)
    white *= (1 - st) * (1 - l); tot = np.maximum(a + white * (1 - a), 1e-6); rgb = (c * [1.24, 1.02, .66] + [12, 6, 0]) * a[..., None] + (c * [2.05, 2.5, 3.1] + [14, 17, 22]) * (white * (1 - a))[..., None]; rgb /= tot[..., None]
    em = ndi.gaussian_filter(rgb / 255 * tot[..., None], (4, 7, 0)) * np.array([.44, .50, .62]) + lit[..., None] * np.array([1., .74, .40]) * 1.0
    for z in lm: em += (ndi.gaussian_filter(z, (3, 1.6)) * 26)[..., None] * [1., .70, .34]
    ra, rc = water(c, water_mask, em); o = rgb * (1 - water_mask[..., None]) + rc * water_mask[..., None]; tot = np.where(water_mask > .5, ra, tot); tot[tot < .012] = 0
    g = ndi.gaussian_filter; lp = 0
    for (_, _, _, b, _), z in zip(LAMPS, lm): lp = lp + .6 * g(z, .35 * b) + 1.0 * g(z, 1.0 * b) + 2.4 * g(z, 3.0 * b)
    wn = .13 * g(lit, 3) + .05 * g(lit, 12); dry = 1 - water_mask; fh = .07 * g(warm, 12) + .05 * g(warm, 36); wh = .06 * g(white * (white > .3), 6); ga = (1 - (1 - .78 * (1 - np.exp(-lp / .78))) * (1 - wn) * (1 - fh) * (1 - wh)) * g(dry, 6); ga = np.where(ga < .006, 0, ga); s = np.maximum(lp + wn + fh + wh, 1e-6)[..., None]
    glow = np.dstack([(lp[..., None] * [255, 204, 130] + wn[..., None] * [255, 206, 138] + fh[..., None] * [255, 214, 150] + wh[..., None] * [226, 234, 255]) / s, ga * 255]); return w, l, lm, per, np.dstack([o.clip(0, 255), tot * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    base = rd('base_reference'); pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; water_mask = (rd('terrain_near')[..., 3] > 0) * 1.; w, l, lm, per, sf, gl = build(base, pl, water_mask); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {f'quay_lamp_{i + 1}': dict(mask_pixels=int((z > .5).sum())) for i, z in enumerate(lm)}, 'surface_alpha_max': int(sf[..., 3].max())}))
