#!/usr/bin/env python3
"""Gdynia Dar Pomorza LIGHT: glazing of the harbour buildings, deckhouse and portholes; warm deck floodlights on masts, furled sails and hull;
soft wash on the walls, spill on the quay, and the reflection of all this on the harbour water. Registered to BASE V2.

The arrangement is the project's own. BASE shows no light fittings, so there is no lamps_mask. The part of light_on_surfaces inside water_mask
is the reflection; it can be split off with that mask and moved with the waves.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); H, W = 941, 1672
Y, X = np.mgrid[0:H, 0:W] + .5
WATER = 827.
ARCH = [(0, 673.5), (20, 674), (41, 675.5), (62, 679), (84, 682.5), (106, 686.5), (127, 692), (148, 698), (168, 704), (183, 709.5), (183, 720), (0, 720)]
# buildings: id, x0, y0, x1, y1, evening level (0 = dark)
WIN = [('entrance', 1.5, 737, 41, 776.5, .95), ('ground_1', 43, 737, 80, 769.5, .9), ('ground_2', 87, 737, 125, 769.5, .84), ('ground_3', 136.5, 737, 166, 769.5, .72), ('ground_4', 189.5, 737, 210.8, 769.5, 0), ('ground_5', 250, 736, 312, 769.5, .78),
       ('tower_top', 242.5, 460, 282, 475.3, .9), ('tower_3', 234.5, 515, 283, 531, 0), ('tower_2', 234.5, 554, 283, 570.2, .74), ('tower_1', 234.5, 593, 301, 603, .6),
       ('mid_up_1', 250, 632.5, 265.3, 652.3, 0), ('mid_up_2', 268.5, 632.5, 284, 652.3, .78), ('mid_up_3', 289, 632.5, 304, 652.3, .7), ('mid_low_2', 268, 670.5, 284, 700, 0), ('mid_low_3', 288.5, 670.5, 304.5, 700, .74),
       ('hall_1', 385.5, 669.5, 425.5, 709, .86), ('hall_2', 451.5, 669.5, 492, 709, .8), ('row_1', 519, 669.5, 536, 690.5, 0), ('row_2', 564, 669.5, 581, 690.5, .74), ('row_3', 612, 669.5, 630, 690.5, 0), ('row_4', 635, 669.5, 657, 690.5, .7), ('row_5', 670, 669.5, 682, 690.5, 0),
       ('row_6', 708.5, 669.5, 720, 690.5, .74), ('row_7', 740.5, 669.5, 758, 690.8, 0), ('row_8', 793.5, 669.5, 810.5, 690.8, .8), ('row_9', 835.5, 669.5, 853, 690.8, .7), ('row_10', 879.5, 669.5, 903, 690.8, 0), ('row_11', 934, 669, 953, 690.8, .76), ('row_12', 959, 669, 974, 690.8, .76), ('row_13', 999.5, 669, 1041, 695, 0), ('row_14', 1062.5, 669, 1102.5, 697, .72),
       ('row_15', 1119.5, 669, 1135.5, 690.5, 0), ('row_16', 1142.5, 669, 1158.5, 690.5, .78), ('row_17', 1165.5, 669, 1181.5, 690.5, .78), ('row_18', 1188.5, 669, 1204.5, 690.5, 0), ('row_19', 1212, 669, 1228, 690.5, .7), ('row_20', 1337, 671, 1347.5, 690.5, .6), ('row_21', 1371, 671, 1391, 690.5, .74),
       ('low_1', 740.5, 711, 758.5, 731, .7), ('low_2', 878, 711, 896, 731, 0)]
ROTUNDA = [(1426.5, 1430.5, 618), (1437, 1444, 617), (1452.5, 1463.5, 616), (1472.5, 1484.5, 615), (1493.5, 1510, 613.8), (1520, 1540.5, 612.8), (1549.5, 1573, 612), (1580.5, 1606, 612), (1613.5, 1638.5, 612), (1647.5, 1668.8, 612)]
SHIP = [('deckhouse_0', 779, 715.5, 786.5, 731, .8), ('deckhouse_1', 790, 716, 810.5, 731.3, .95), ('deckhouse_2', 813.8, 716, 833.3, 731.3, .95), ('deckhouse_3', 836.8, 716, 856.8, 731.3, .95), ('box_door', 711, 714, 718.6, 726, .7)]
DECK = ([0, 200, 330, 540, 556, 560, 800, 1000, 1100, 1122, 1250, 1400, 1530], [640, 690, 706, 723, 742, 746, 754, 755, 753, 733, 731, 727, 719])        # top edge of the hull plating
MASTS = [(546, 560, 82), (922, 938, 28), (1261, 1269, 127)]                                                                                              # x at the deck, x at the truck, y of the truck


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def poly(p, k=6):
    im = Image.new('L', (W * k, H * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in p], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def rect(x0, y0, x1, y1): return np.clip(X + .5 - x0, 0, 1) * np.clip(x1 - X + .5, 0, 1) * np.clip(Y + .5 - y0, 0, 1) * np.clip(y1 - Y + .5, 0, 1)


def windows(c, back, main):
    """Panes are the dark neutral pixels inside measured frames; mullions, ropes and warm wall stay out. The room behind is carried by the alpha."""
    lu, rb = c @ L, ndi.gaussian_filter(c[..., 0] - c[..., 2], .5); lum = ndi.gaussian_filter(lu, .4); m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    items = [('arch', poly(ARCH), .88, back, 0, 673, 184, 721)] + [(n, rect(*b), v, back, b[0], b[1], b[2], b[3]) for n, *b, v in WIN] + [(f'rotunda_{i + 1}', rect(a, t, b, 732), .92, back, a, t, b, 732) for i, (a, b, t) in enumerate(ROTUNDA)] + [(n, rect(*b), v, main, b[0], b[1], b[2], b[3]) for n, *b, v in SHIP]
    for i, (n, a, level, plane, x0, y0, x1, y1) in enumerate(items):
        pane = a > .5
        if (pane & (plane > .5)).sum() < 25: print('skip', n, file=sys.stderr); continue
        ref = np.percentile(lu[pane & (plane > .5)], 45); bar = ss(ref + (24 if n.startswith('tower') else 14), ref + (52 if n.startswith('tower') else 34), lum); own = a * plane * (1 - bar) * (1 - ss(12, 26, rb)); t = np.clip((Y - y0) / (y1 - y0), 0, 1)
        r = np.random.default_rng(7000 + i); xs = np.arange(x0 - 12, x1 + 13, 6.); wall = np.interp(X[0], xs, r.uniform(.74, 1., len(xs)))[None]; low = np.interp(X[0], xs, r.uniform(0, .40, len(xs)))[None]; lamp = np.exp(-((t - .20) / .10) ** 2) * (.5 + .5 * np.cos((X - x0) / (3.2 if x1 - x0 < 45 else 6.5))) ** 2
        own *= np.clip(wall * (1 - .24 * ss(.3, 1, t) - low * ss(.60, .74, t)) * (.86 + .26 * lamp), .3, 1); m = np.maximum(m, own); lit = np.maximum(lit, own * level); per[n] = dict(level=level, bbox_xyxy=[max(int(x0) - 1, 0), int(y0) - 1, min(int(x1) + 2, W), int(y1) + 2], mask_pixels=int((own > .5).sum()))
    # portholes: small dark discs on the plating, found in BASE and redrawn as clean glass
    d = np.interp(X, *DECK); hull = main * (Y > d + 6) * (Y < 806) * (X > 355) * (X < 1520); lab, k = ndi.label((lu < 78) * (hull > .5)); n = 0
    for j, sl in enumerate(ndi.find_objects(lab)):
        q = lab[sl] == j + 1; h, w = q.shape
        if 8 <= q.sum() <= 48 and 3 <= h <= 8 and 3 <= w <= 8:
            cy, cx = ndi.center_of_mass(q); cy, cx = cy + sl[0].start + .5, cx + sl[1].start + .5
            if cx > 1395 and cy > 755: continue                                                    # shadow under the counter, not a porthole
            n += 1; level = (0, .85, 0, .8, .75, 0, .85)[n % 7]; own = np.clip(2.9 - np.hypot(X - cx, Y - cy), 0, 1); m = np.maximum(m, own); lit = np.maximum(lit, own * level); per[f'porthole_{n}'] = dict(level=level, bbox_xyxy=[int(cx) - 4, int(cy) - 4, int(cx) + 5, int(cy) + 5], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def ship(c, main, al):
    """Floodlights stand on deck by the masts and shine up; a row under the rail washes the plating."""
    lu = c @ L; d = np.interp(X, *DECK); hull = main * np.clip(Y - d, 0, 1) * (X > 236); rig = main * (1 - np.clip(Y - d, 0, 1) * (X > 236)); rel = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1., axis=0, order=1)
    e = np.zeros((H, W))
    for x0, x1, top in MASTS:
        v = np.clip((735 - Y) / (735 - top), 0, 1.05); ax = x0 + (x1 - x0) * v; e = np.maximum(e, (.88 - .40 * v ** 1.3) * np.exp(-np.abs((X - ax) / (125 + 95 * (1 - v))) ** 2.2))
    bow = .50 * np.exp(-((X - 330) / 210) ** 2) * (X < 560) * (Y > 560); e = np.maximum(e, bow); near = .34 * ss(660, 735, Y); e = np.maximum(e, near)
    solid = ndi.grey_dilation(ndi.grey_opening(main, (5, 5)), (3, 3)); thin = main * (1 - np.clip(solid, 0, 1)) * (Y > 628) * (Y < 742) * (X > 330) * ss(70, 120, lu); e *= 1 - .80 * thin * ss(742, 716, Y)          # light slivers of wall kept between the ropes stay as dim as the wall
    fr = rig * np.clip(e * np.clip(1 - .020 * rel, .72, 1.18), 0, .92)       # undersides of the furled sails face the lamps
    t = np.clip((Y - d) / (WATER - d), 0, 1); period = .82 + .18 * np.cos(2 * np.pi * (X - 40) / 74.) * np.exp(-t / .5); ends = .55 + .45 * ss(330, 480, X) * ss(1535, 1440, X); fh = hull * np.clip((.24 + .50 * np.exp(-t / .42)) * period * ends, 0, .9); return fr, fh


def shore(c, back, lit):
    lu = c @ L; quay = back * (((X < 340) & (Y > 782)) | ((X > 1440) & (Y > 790.5))); wall = back * (1 - (quay > 0)); g = ndi.gaussian_filter
    lamp = lambda x0, y0, sx, sy: np.exp(-np.abs((X - x0) / sx) ** 2) * np.exp(-np.clip(y0 - Y, 0, None) / sy)
    tower = (X > 228) * (X < 308) * (Y < 606) * (.26 + .46 * np.exp(-np.clip(603 - Y, 0, None) / 62)); rot = (X > 1396) * (Y < 790) * np.where(Y > 611, .30 + .42 * np.exp(-np.clip(742 - Y, 0, None) / 52) * (Y < 742) + .20 * (Y >= 742), .20 + .26 * np.exp(-np.clip(611 - Y, 0, None) / 16)); hall = ((X < 1400) & (Y > 606)) * (.20 + .14 * ss(640, 735, Y)); near = np.clip(g(lit, (9, 9)) * 1.1, 0, .5); e = np.maximum.reduce([tower * 1., rot * 1., hall * 1.]); roof = ss(28, 14, c[..., 0] - c[..., 2]) * (Y < 668)
    fw = wall * (1 - (1 - np.clip(e, 0, .85)) * (1 - near)) * (1 - .8 * roof); prof = np.clip(g((lit * (Y > 700) * (Y < 780)).max(0), 12), 0, 1)[None]; glow = np.where(X > 1440, .34, .06); fq = quay * np.clip((.60 * prof + glow) * np.exp(-np.clip(Y - 782, 0, None) / 20) + .05, 0, .8) * np.where(Y > 805, .45, 1)
    box = back * np.maximum(rect(41, 774, 88.5, 797.5), rect(1577.5, 774, 1623, 798.5)); return fw * (1 - box), fq * (1 - box) + .22 * box          # planters take one even light


def water(c, wm, em):
    """Rippled mirror: lit hull, windows and masts stretched along the vertical and broken by the ripples drawn in BASE."""
    lu = c @ L; k = 1.75; n = H - int(WATER); src = WATER - np.arange(n)[:, None] * k; r = np.zeros((H, W, 3))
    for i in range(3):
        v = ndi.map_coordinates(ndi.gaussian_filter(em[..., i], (5, 1.2)), [np.broadcast_to(src, (n, W)) - .5, np.broadcast_to(np.arange(W), (n, W))], order=1, mode='nearest'); a = np.pad(v, ((60, 90), (0, 0)), mode='edge'); r[int(WATER):, :, i] = (.45 * ndi.gaussian_filter(a, (11, 2.4)) + .60 * ndi.gaussian_filter(a, (30, 3.8)))[60:-90]
    rip = ndi.gaussian_filter(lu, (.6, 1.4)) - ndi.gaussian_filter(lu, (9, 22)); wob = np.clip(1 + .085 * rip, .42, 1.6); s = r.max(2) * wob * np.interp(Y, [827, 845, 941], [.85, 1., .55]); a = (1 - np.exp(-1.15 * s)) * wm * .90; return a, r / np.maximum(r.max(2, keepdims=True), 1e-4) * 255


def build(base, pl, wm):
    c = base[..., :3]; al = base[..., 3] / 255.; back, main = pl['back'], pl['main']; w, lit, per = windows(c, back, main); fr, fh = ship(c, main, al); fw, fq = shore(c, back, lit); g = ndi.gaussian_filter
    warm, white = np.array([1.36, 1.17, .86]), np.array([1.26, 1.18, 1.02]); tot, acc = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in ((fr, c * warm + [6, 3, 0]), (fh, c * white), (fw, c * [1.24, 1.05, .76] + [4, 2, 0]), (fq, c * [1.32, 1.10, .76] + [6, 3, 0])): acc += col * (a * (1 - tot))[..., None]; tot += a * (1 - tot)
    rgb = acc / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .94) * (1 - .94 * np.minimum(1.4 * w, 1)); em = np.clip(rgb, 0, 255) / 255 * a[..., None] * np.array([.62, .64, .70]) + lit[..., None] * np.array([1., .74, .40]) * 1.25; ra, rc = water(c, wm, em); a = np.where(wm > .5, ra, a); rgb = np.where(wm[..., None] > .5, rc, rgb); a[a < .012] = 0
    wn = .13 * g(lit, 3) + .07 * g(lit, 13); dry = 1 - wm; ship_glow = .035 * g(fr + fh, 9) + .05 * g(fr + fh, 34); ga = (1 - (1 - wn) * (1 - ship_glow)) * g(dry, 5); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + ship_glow, 1e-6)[..., None]
    return w, per, np.dstack([rgb.clip(0, 255), a * 255]), np.dstack([(wn[..., None] * [255, 204, 134] + ship_glow[..., None] * [255, 222, 170]) / s, ga * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    w, per, sf, gl = build(rd('base_reference'), {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main')}, (rd('terrain_near')[..., 3] > 0) * 1.)
    for n, v in dict(windows_mask=np.dstack([np.full((H, W, 3), 255.), w * 255]), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'surface_alpha_max': int(sf[..., 3].max())}))
