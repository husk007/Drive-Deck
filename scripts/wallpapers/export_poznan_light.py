#!/usr/bin/env python3
"""Poznan Town Hall LIGHT: glazing mask, eight street lantern heads and the portal lantern, warm loggias, floodlit facade, attic, turrets and tower, light on the paving, soft glow; registered to BASE V2.

The arrangement is the project's own: warm light inside the three loggia storeys, whiter and weaker floodlight on the outer wall and the tower.
"""
import argparse, json, warnings
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

L = np.array([.299, .587, .114]); H, W = 941, 1672
Y, X = np.mgrid[0:H, 0:W] + .5
# windows measured on 4x crops: origin of the crop, then id, x0, y0, x1, y1 in crop pixels, evening level (0 = dark)
CROPS = {
    (0, 460): [('a_dormer1', 65, 315, 167, 433, 0), ('a_dormer2', 434, 355, 528, 468, .62), ('b_dormer', 944, 443, 1030, 542, 0), ('a_up1', 105, 660, 230, 828, .74), ('a_up2', 467, 690, 582, 848, 0), ('a_low1', 105, 1028, 232, 1200, 0), ('a_low2', 467, 1045, 582, 1212, .8),
               ('b_up', 832, 745, 934, 888, .7), ('b_low', 832, 1070, 930, 1228, 0), ('c_up', 1112, 765, 1204, 905, 0), ('c_low', 1112, 1090, 1204, 1235, .78)],
    (290, 480): [('d_dormer', 205, 412, 278, 505, .6), ('e_dormer1', 643, 435, 707, 532, 0), ('e_dormer2', 820, 460, 880, 553, .55), ('d_up1', 232, 715, 312, 850, 0), ('d_up2', 453, 735, 528, 865, .72), ('d_low1', 230, 1022, 312, 1165, .82), ('d_low2', 453, 1035, 527, 1170, 0),
                 ('e_up1', 682, 757, 752, 885, .68), ('e_up2', 893, 778, 965, 905, 0), ('e_low1', 682, 1043, 752, 1182, .75), ('e_low2', 893, 1057, 962, 1192, .7), ('f_up1', 1087, 800, 1110, 937, 0), ('f_up2', 1145, 830, 1168, 957, .6), ('f_up3', 1196, 860, 1213, 975, 0), ('f_low1', 1087, 1065, 1112, 1212, .66), ('f_low2', 1145, 1080, 1168, 1222, 0), ('f_low3', 1194, 1095, 1212, 1224, .6)],
    (590, 480): [('hall_top_left', 413, 306, 495, 386, 0), ('hall_top_mid', 916, 288, 1041, 386, 0), ('hall_top_right', 1470, 304, 1536, 386, 0), ('hall_mid_left', 413, 737, 494, 827, 0), ('hall_mid_mid', 916, 711, 1042, 828, 0), ('hall_mid_right', 1472, 737, 1537, 827, 0), ('hall_low_left', 413, 1174, 494, 1303, 0), ('hall_low_right', 1472, 1174, 1537, 1303, 0)],
    (1060, 520): [('g_attic', 765, 288, 808, 368, .55), ('g_up1', 651, 528, 737, 651, 0), ('g_up2', 863, 528, 943, 651, .72), ('g_mid1', 651, 808, 738, 953, .8), ('g_mid2', 865, 808, 948, 953, 0), ('g_low1', 652, 1138, 740, 1298, .7), ('g_low2', 868, 1138, 953, 1298, .7),
                  ('h_up1', 116, 703, 138, 815, 0), ('h_up2', 205, 670, 221, 782, .55), ('h_up3', 296, 630, 314, 749, 0), ('h_up4', 400, 585, 421, 709, .66), ('h_mid1', 116, 925, 139, 1041, .6), ('h_mid2', 206, 900, 222, 1026, 0), ('h_mid3', 297, 874, 315, 1009, .62), ('h_mid4', 402, 848, 421, 990, 0), ('h_low1', 116, 1170, 138, 1293, 0), ('h_low2', 206, 1165, 223, 1299, .5), ('h_low3', 297, 1158, 317, 1301, 0), ('h_low4', 402, 1150, 421, 1301, .6)],
    (1320, 440): [('i_attic', 197, 607, 249, 683, 0), ('i_up1', 95, 843, 176, 966, .68), ('i_up2', 293, 843, 373, 966, 0), ('i_mid1', 95, 1122, 179, 1273, 0), ('i_mid2', 293, 1122, 377, 1273, .82), ('i_low', 300, 1456, 379, 1611, .72),
                  ('j_attic1', 662, 570, 716, 658, .55), ('j_attic2', 822, 570, 877, 658, 0), ('j_up1', 543, 825, 623, 953, 0), ('j_up2', 731, 825, 809, 953, .7), ('j_up3', 918, 825, 997, 953, 0), ('j_mid1', 543, 1112, 624, 1273, .78), ('j_mid2', 730, 1112, 811, 1273, 0), ('j_mid3', 918, 1112, 998, 1273, .78), ('j_low1', 546, 1455, 629, 1616, .66), ('j_low2', 922, 1455, 998, 1616, .66),
                  ('k_up', 1224, 418, 1301, 581, 0), ('k_mid', 1222, 778, 1301, 936, .72), ('k_low', 1224, 1092, 1304, 1249, 0)]}
WIN = [(n, ox + a / 4, oy + b / 4, ox + c / 4, oy + d / 4, v) for (ox, oy), ws in CROPS.items() for n, a, b, c, d, v in ws]
# lantern glass: id, centre x, top, bottom, half width top, bottom
LAMPS = [('lamp1_left', 205.9, 787, 794.6, 3.1, 2.3), ('lamp1_right', 226.2, 787.6, 795, 3.3, 2.4), ('lamp2_left', 545.6, 793.6, 800.6, 3.9, 2.7), ('lamp2_right', 563.4, 793.6, 798.8, 3.8, 2.4), ('lamp3_left', 1250.7, 795.6, 802.6, 4.0, 3.0), ('lamp3_right', 1268.1, 795, 800.8, 4.2, 3.2), ('lamp4_left', 1565.8, 775.8, 784.6, 5.2, 3.8), ('lamp4_right', 1589, 775.8, 784.6, 5.2, 3.6), ('portal', 836, 753.4, 761.6, 2.9, 1.6)]
FOOTX = ([0, 104, 265, 396, 506, 594, 595, 1073, 1074, 1130, 1182, 1560, 1671], [889, 886, 882, 877, 873.5, 863.5, 873, 873, 861, 866, 872, 871.5, 874])
# loggia openings: centre, half width at the spring, apex row, spring row, half width below it, sill row
O = lambda cx, a, y0, ys, b, y1: (590 + cx / 4, a / 4, 480 + y0 / 4, 480 + ys / 4, b / 4, 480 + y1 / 4)
TOP = [O(384 + 133.45 * i, 57, 141, 193, 58, 386) for i in range(10)]
MID = [O(451 + 267 * i, 107, 595, 692, 112, 829) for i in range(5)]
LOW = [O(428, 90, 1015, 1108, 87, 1305), O(652, 88, 1015, 1108, 87, 1305), O(1326, 88, 1015, 1108, 87, 1305), O(1546, 88, 1015, 1108, 84, 1305)]
PORTAL = O(985, 157, 1012, 1145, 151, 1462)


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def arch(o, k=6):
    cx, a, y0, ys, b, y1 = o; t = np.linspace(0, np.pi, 60); pts = [(cx - b, y1), (cx - b, ys)] + [(cx - a * np.cos(q), ys - (ys - y0) * np.sin(q)) for q in t] + [(cx + b, ys), (cx + b, y1)]
    im = Image.new('L', (W * k, H * k)); ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def openings(c):
    """Interior behind the arches. Columns, capitals and soffits are lighter than the shaded wall and stay out."""
    lu = ndi.gaussian_filter(c @ L, .4); shade = ss(152, 126, lu); up = np.maximum.reduce([arch(o) for o in TOP + MID + LOW]) * shade
    lab, _ = ndi.label(up > .5); sz = np.bincount(lab.ravel()); sz[0] = 0; keep = ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz > 60)), np.ones((3, 3)))
    return up * keep, arch(PORTAL)


def windows(c, body):
    """Panes inside measured frames. Bars are the columns and rows that break the profile of their window; bright frames and columns are never glass."""
    lu = c @ L; m, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, x0, y0, x1, y1, level in WIN:
        s = np.s_[int(y0) - 1:int(y1) + 2, int(x0) - 1:int(x1) + 2]; p = lu[s]; x, y = X[s], Y[s]; narrow = x1 - x0 < 8; f = .7 if narrow else 1.4
        box = ss(.2, f, x - x0) * ss(.2, f, x1 - x) * ss(.4, 1.5, y - y0) * ss(.4, 1.5, y1 - y); q = np.where(box > .5, p, np.nan); med = np.nanmedian(q)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore'); cp, rp = np.nan_to_num(np.nanmedian(q, 0), nan=med), np.nan_to_num(np.nanmedian(q, 1), nan=med)
        bar = lambda v: ss(8, 20, v - ndi.median_filter(v, 9, mode='nearest')) * .9; rb = np.where(box > .5, c[s][..., 0] - c[s][..., 2], np.nan)
        with warnings.catch_warnings(): warnings.simplefilter('ignore'); wc, wr = (np.nan_to_num(np.nanmedian(rb, k), nan=0) for k in (0, 1))
        wood = 1 - (1 - ss(13, 24, wc)[None]) * (1 - ss(13, 24, wr)[:, None]) if n.endswith(('low', 'low1', 'low2')) and n[0] in 'gij' else 0; limit = 150 if n.startswith('hall') else max(med + 28, 118 if not narrow else 95)
        own = box * ss(limit + 22, limit, p) * (1 - wood) * (1 - bar(cp)[None]) * (1 - bar(rp)[:, None]) * (1 - body[s]); m[s] = np.maximum(m[s], own); lit[s] = np.maximum(lit[s], own * level)
        per[n] = dict(level=level, bbox_xyxy=[int(x0) - 1, int(y0) - 1, int(x1) + 2, int(y1) + 2], mask_pixels=int((own > .5).sum()))
    return m, lit, per


def trapezoid(x, y0, y1, a, b, k=6):
    im = Image.new('L', (W * k, H * k)); ImageDraw.Draw(im).polygon([((x - a) * k, y0 * k), ((x + a) * k, y0 * k), ((x + b) * k, y1 * k), ((x - b) * k, y1 * k)], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def flood(c, main, inside, portal):
    """Outer wall and tower: beams rise from the square, from the cornice above the loggias and from the tower gallery. Mouldings are lit from below."""
    lu = c @ L; rise = lambda foot, d, lo, hi: lo + (hi - lo) * np.exp(-np.clip(foot - Y, 0, None) / d); tower = (X > 772) & (X < 912) & (Y < 376) & ~((X > 812) & (X < 860) & (Y > 252)); shaft = tower & (Y > 318)
    e = np.where(Y > 488, rise(873, 210, .40, .72), rise(488, 90, .46, .80)); e = np.where(tower, rise(318, 95, .30, .72), e); e = np.where(shaft, rise(384, 60, .42, .74), e); e = np.where(Y < 62, .62, e)
    beam = 1 + .08 * np.cos(2 * np.pi * (X - 836) / 66.7) * ss(488, 873, Y); side = np.where(tower, .60 + .40 * np.sqrt(np.clip(1 - ((X - 842) / 72) ** 2, 0, 1)), 1); turret = np.where((Y < 488) & (abs(X - 646) < 36), .66 + .34 * np.sqrt(np.clip(1 - ((X - 646) / 37) ** 2, 0, 1)), np.where((Y < 488) & (abs(X - 1020) < 36), .66 + .34 * np.sqrt(np.clip(1 - ((X - 1020) / 37) ** 2, 0, 1)), 1))
    v = ndi.gaussian_filter1d(ndi.gaussian_filter(lu, .7), 1.2, axis=0, order=1); e = e * beam * side * turret * np.clip(1 + .025 * v, .74, 1.2); dial = np.exp(-(np.hypot(X - 836, Y - 414) / 34) ** 6); e = np.maximum(e, .84 * dial)
    return np.clip(e, 0, .92) * main * (1 - np.maximum(inside, portal))


def loggias(inside, portal):
    """Lamps stand on the floor behind each balustrade: the wall is brightest low between the columns, the vault catches the rest."""
    e = np.zeros((H, W))
    for row, d in ((TOP, 26), (MID, 34), (LOW, 42)):
        y1 = row[0][5]; y0 = row[0][2]; g = .60 + .32 * np.exp(-np.clip(y1 - Y, 0, None) / d); s = 0
        for cx, a, *_ in row: s = np.maximum(s, np.exp(-((X - cx) / (1.25 * a)) ** 2))
        e = np.where((Y > y0 - 2) & (Y < y1 + 1), g * (.80 + .20 * s), e)
    d = np.hypot((X - 836) / 38, (Y - 758) / 52); return np.clip(e, 0, .93) * inside, (.30 + .62 / (1 + d ** 2) ** 1.2) * portal


def street(back, main, paving):
    """Pools of the lanterns on walls and paving, the glow of the hall on the square in front of it."""
    w = np.zeros((H, W)); g = np.zeros((H, W)); foot = np.interp(X, *FOOTX)
    for x, base in ((216, 891), (555, 885), (1260, 880), (1577, 888)):
        w = w + .70 / (1 + ((X - x) / 58) ** 2 + ((Y - 806) / 62) ** 2) ** 1.4; g = g + .80 / (1 + ((X - x) / 78) ** 2 + ((Y - base) / 17) ** 2) ** 1.3
    hall = .46 * np.exp(-np.clip(Y - 873, 0, None) / 34) * ss(330, 190, abs(X - 834) - 40 * np.clip((Y - 873) / 68, 0, 1)) + .30 * np.exp(-((X - 834) / 52) ** 2) * np.exp(-np.clip(Y - 873, 0, None) / 30)
    return (1 - np.exp(-1.15 * w)) * np.maximum(back, .55 * main), (1 - np.exp(-1.2 * (g + hall))) * paving * ss(foot - 3, foot + 1, Y)


def build(base, pl, paving):
    c = base[..., :3]; metal = pl['front'] * (1 - paving); inside, portal = openings(c); inside, portal = inside * pl['main'], portal * pl['main']; w, lit, per = windows(c, metal)
    lm = [trapezoid(*v[1:]) * (ss(30, 60, c @ L) if v[0] != 'portal' else 1) for v in LAMPS]; l = np.maximum.reduce(lm); f = flood(c, pl['main'], inside, portal); r, p = loggias(inside, portal); sw, sg = street(pl['back'], pl['main'], paving); near = np.clip(ndi.gaussian_filter(inside + portal, 7) * 1.4, 0, 1) * pl['main'] * (1 - np.maximum(inside, portal)) * .24
    parts = [(f, c * [1.17, 1.06, .84] + [4, 2, 0]), (np.maximum(r, p), c * [1.92, 1.42, .80] + [22, 11, 0]), (near, c * [1.30, 1.02, .66] + [8, 4, 0]), (sw, c * [1.22, .98, .64] + [10, 5, 0]), (sg, c * [1.28, 1.02, .70] + [12, 6, 0])]
    tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, col in parts: rgb = rgb + (col * (a * (1 - tot))[..., None]); tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .95) * (1 - l) * (1 - .92 * w) * base[..., 3] / 255.; a = np.maximum(a, .30 * metal * np.maximum.reduce([np.exp(-((X - x) / 26) ** 2 - ((Y - 800) / 34) ** 2) for x in (216, 555, 1260, 1577)]) * (1 - l)); rgb = np.where((metal > .5)[..., None], c * [1.5, 1.2, .8] + 10, rgb); a[a < .012] = 0
    g = ndi.gaussian_filter; lp = 0
    for (_, _, _, _, b, _), z in zip(LAMPS, lm): lp = lp + 1.1 * g(z, .5 * b + .5) + 1.6 * g(z, 1.5 * b) + 4.2 * g(z, 4.2 * b)
    wn = .13 * g(lit, 3) + .05 * g(lit, 11); fh = .07 * g(f, 14) + .05 * g(f, 42); ar = .10 * g(r + p, 7) + .06 * g(r + p, 24); ga = 1 - (1 - .78 * (1 - np.exp(-lp / .78))) * (1 - wn) * (1 - fh) * (1 - ar); ga = np.where(ga < .006, 0, ga); s = np.maximum(lp + wn + fh + ar, 1e-6)[..., None]
    glow = np.dstack([(lp[..., None] * [255, 206, 134] + wn[..., None] * [255, 206, 140] + fh[..., None] * [255, 230, 190] + ar[..., None] * [255, 200, 120]) / s, ga * 255]); return w * (1 - l), l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, rd('terrain_near')[..., 3] / 255.); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    print(json.dumps({'windows': per, 'lamps': {v[0]: dict(center_xy=[v[1], round((v[2] + v[3]) / 2, 1)], mask_pixels=int((z > .5).sum())) for v, z in zip(LAMPS, lm)}, 'surface_alpha_max': int(sf[..., 3].max())}))
