#!/usr/bin/env python3
"""Zielona Gora Town Hall LIGHT: windows of the town hall and houses, three double street lamps, floodlight on the town hall, lamp light on walls and paving, soft glow. Registered to BASE V2.

Floodlight after a night photo of the square (Wikimedia Commons, "Ratusz noca, widok z Rynku", looked at only): ground and first floor lit white from the pavement, both cornices bright, upper storey and tower dim, clock lit, helm dark.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_zielona_base_v2 as R
from export_wroclaw_light import H, L, W, X, Y, area, ss

Z = R.Z; box = lambda P, a, b, t, d: R.on(P, (a, t), (b, t), (b, d), (a, d))
HALL = [(f'front_upper_{n + 1}', box(Z.FRONT, a, b, t, d), v) for n, (a, b, t, d, v) in enumerate(((74, 129, 745, 843, 0), (267, 321, 747, 845, .66), (461, 514, 748, 846, 0)))]
HALL += [(f'front_first_{n + 1}', box(Z.FRONT, a, b, t, d), v) for n, (a, b, t, d, v) in enumerate(((84, 140, 972, 1101, .78), (283, 337, 976, 1101, 0), (473, 527, 978, 1102, .74)))] + [(f'front_ground_{n + 1}', box(Z.FRONT, a, a + 54, 1227, 1351), v) for n, (a, v) in enumerate(((92, .8), (283, .72)))]
HALL += [('eyebrow', R.on(Z.FRONT, (219, 662), (230, 645), (246, 632), (262, 628), (280, 634), (296, 650), (304, 663)), 0)]
for _n in range(5):
    _t = 96.5 * (_n - 1); HALL += [(f'side_upper_{_n + 1}', box(Z.SIDE, *((28, 52) if _n == 0 else (124.5 + _t, 148.5 + _t)), 745, 847 if _n == 0 else 837), (0, .64, 0, 0, .6)[_n]), (f'side_first_{_n + 1}', box(Z.SIDE, *((38, 62) if _n == 0 else (134.5 + _t, 158.5 + _t)), 970, 1103), (0, .74, .7, 0, .66)[_n])]
    _u = 28 + (0 if _n == 0 else 97 + _t); HALL.append((f'side_ground_{_n + 1}', box(Z.SIDE, _u + 10, _u + 34, 1226, 1352), (.7, 0, 0, .74, 0)[_n]))
for _n, _u in enumerate([745, 899, 1053, 1232, 1411, 1565, 1719, 1873, 2027, 2181, 2335]):
    HALL.append((f'wing_first_{_n + 1}', box(Z.WING, _u - 27, _u + 4, 1048, 1147), (0, .72, 0, .76, 0, .68, 0, 0, .7, 0, .66)[_n]))
    if _n != 3: HALL.append((f'wing_ground_{_n + 1}', box(Z.WING, _u - 26, _u + 17, 1254, 1357), (.78, 0, .8, 0, .74, 0, .7, 0, 0, .68, 0)[_n]))
K = lambda x, y: (x / 4 + 1200, y / 4 + 500)                                 # enlargement of the master the houses were measured on


def houses():
    rng = np.random.default_rng(91); o = []; lev = lambda p=.45: round(float(rng.choice([.62, .68, .74, .8])), 2) if rng.random() < p else 0
    def row(name, q, shift=0.):
        (x0, y0), (x1, y1) = K(q[0], q[2]), K(q[1], q[3]); uv = lambda x, y: (lambda k: ((k - 1) * R.ROW.d + shift, R.ROW.yv + (y - R.ROW.yv) * k))(R.ROW.d / (R.ROW.xv - x)); a, t = uv(x0, y0); b, _ = uv(x1, y0); _, d = uv(x0, y1); p = [R.ROW.at(u, v) for u, v in ((a, t), (b, t), (b, d), (a, d))]; o.append((name, [(float(x), float(y)) for x, y in p], lev(.6 if 'shop' in name else .45), 1))
    for n, q in enumerate(((385, 437, 562, 765), (497, 545, 582, 775), (645, 692, 606, 795), (782, 824, 634, 812), (890, 927, 652, 830))): row(f'yellow_first_{n + 1}', q)
    for n, q in enumerate(((380, 555, 985, 1272), (775, 832, 1010, 1272), (886, 937, 1016, 1272))): row(f'yellow_shop_{n + 1}', q)
    for name, s in (('pink', 0), ('cream', 262.)):
        for n, q in enumerate(((1048, 1082, 652, 822), (1148, 1182, 675, 838), (1240, 1274, 697, 852))): row(f'{name}_first_{n + 1}', q, s)
        row(f'{name}_ground', (1245, 1281, 1034, 1206), s)
    for name, ss_ in (('white', (0, 63.5)), ('green_right', (260.5,))):
        for i, s in enumerate(ss_):
            for n, q in enumerate(((1352, 1384, 732, 875), (1418, 1445, 752, 890))): row(f'{name}_first_{2 * i + n + 1}', q, s)
            for n, q in enumerate(((1352, 1390, 1046, 1290), (1440, 1482, 1056, 1290))): row(f'{name}_shop_{2 * i + n + 1}', q, s)
    _, gx0, gx1, fy = R.HOUSES_L[0]; k = (gx1 - gx0) / 160; top = fy + .5 - 211 * k
    for f, x0, x1, y0, y1 in (('upper', 1621.5, 1641, 712.5, 738), ('middle', 1623.5, 1642.5, 759.5, 787), ('ground', 1623.5, 1643, 810, 836.5)):
        for i in range(4):
            if f == 'ground' and i == 2: continue
            a, b, t, d = gx0 + (40 * i + x0 - 1612) * k, gx0 + (40 * i + x1 - 1612) * k, top + (y0 - 647) * k, top + (y1 - 647) * k; o.append((f'grey_{f}_{i + 1}', [(a, t), (b, t), (b, d), (a, d)], lev(), 1)) if a > 1 else None
    _, gx0, gx1, fy = R.HOUSES_L[1]; k = (gx1 - gx0) / 145; top = fy + .5 - 193 * k
    for f, t0 in (('first', 44 + 26), ('ground', 44 + 100)):
        for i in range(5):
            if f == 'ground' and i in (1, 4): continue
            a, t = gx0 + (29 * i + 6.5) * k, top + t0 * k; o.append((f'green_{f}_{i + 1}', [(a, t), (a + 12 * k, t), (a + 12 * k, t + (40 if f == 'first' else 36) * k), (a, t + (40 if f == 'first' else 36) * k)], lev(), 1))
    _, gx0, gx1, fy = R.HOUSES_L[2]; k = (gx1 - gx0) / 105; h = 350 * (gx1 - gx0) / 224; m = lambda x, y: (gx0 + (x - 1347.5) * k, fy + .5 - h + h * (y - (683 - (x - 1347.5) * .1143)) / (853 - (683 - (x - 1347.5) * .1143)))
    for f, xs in (('first', ((1351, 1362, 762, 787), (1382, 1393, 760, 785), (1414.5, 1426.5, 758, 783))), ('ground', ((1382, 1394, 809, 834), (1414.5, 1426.5, 808, 833)))):
        for i, (a, b, t, d) in enumerate(xs): o.append((f'salmon_{f}_{i + 1}', [m(a, t), m(b, t), m(b, d), m(a, d)], lev(), 1))
    return o


HOUSES = houses()
CLOCK = [R.F(*q) for q in Z.A((393, 1655), (512, 1700), (512, 1852), (393, 1810))]
POOLS = {n: (x, y + 2, 1.55 * k) for n, (x, y, k) in R.LAMPS.items()}


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front, back = pl['main'], pl['front'], pl['back']; w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    def add(n, a, v, p):
        nonlocal w, lit; x, y = zip(*p)
        if (a > .5).sum() < 5: return                                              # hidden or outside the frame
        w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[max(int(np.floor(min(x))), 0), max(int(np.floor(min(y))), 0), min(int(np.ceil(max(x))), W), int(np.ceil(max(y)))], mask_pixels=int((a > .5).sum()))
    for n, p, v in HALL: add(n, area(p) * main * ss(172, 138, lu), v, p)
    for n, p, v, o in HOUSES: add(n, area(p) * back * ss(172, 136, lu), v, p)
    lm = {n: area(p) * front * ss(112, 142, lu) for n, p in R.GLASS.items()}; l = np.maximum.reduce(list(lm.values())); part = ex['part'] * (main > 0); hp = np.clip(1 + .016 * (lu - g(lu, 1.8)), .6, 1.3)
    # flat coordinates of each wall
    px, py = (X - R.OX) / R.S, (Y - R.OY) / R.S
    def uv(P): q = (P.xv - P.x0) / (P.xv - px); return (q - 1) * P.d, P.yv + (py - P.yv) * q
    fu, fv = uv(Z.FRONT); su, sv = uv(Z.SIDE); wu, wv = uv(Z.WING); isf = (part == 3) & (px >= 843.5); iss = (part == 2) | (part == 3) & (px < 843.5); isw = part == 1
    def flood(v, foot, s):
        r = np.clip(foot - v, 0, None); e = s * (.66 * np.exp(-(r / 540.) ** 2) + .22 * np.exp(-r / 60.)); hi = ss(884, 893, v) * ss(925, 905, v) * .62 + ss(686, 694, v) * ss(735, 716, v) * .56; return e, hi
    e = np.zeros((H, W))
    for m, u, v, s, sp in ((isf, fu, fv, 1., 97.), (iss, su, sv, .90, 96.5)):
        a, hi = flood(v, 1450., s); a = np.where(v < 893, 0, a); up = np.where((v > 716) & (v < 860), .26, np.where(v < 690, .05, 0)); e = np.where(m, np.maximum(np.maximum(a * (1 + .14 * np.cos(u / sp * 2 * np.pi)), hi * s), up), e)
    r = np.clip(1440 - wv, 0, None); e = np.where(isw, np.where(wv > 966, .50 * np.exp(-(r / 380.) ** 2) + .16 * np.exp(-r / 70.), .06) + .16 * ss(966, 972, wv) * ss(1010, 990, wv), e); tile = ss(34, 60, g(c[..., 0] - c[..., 2], 1.5)) * ((part == 3) & (fv < 892) | (part == 1) & (wv < 967)); e = e * (1 - .8 * tile)
    tow = part == 4; e = np.where(tow, np.where(Y > 352, .30 - .10 * ss(470, 360, Y), .05), e); clock = area(CLOCK) * tow; e = np.maximum(e, clock * .74)
    d = {n: np.hypot(X - x, (Y - y) * .85) for n, (x, y) in R.HEADS.items()}; near = lambda reach: sum(.40 * np.exp(-(q / reach) ** 1.3) for q in d.values()); bk = back * (.07 + near(120.) + .10 * np.exp(-np.clip(840 - Y, 0, None) / 40.)); warmth = near(95.) * main * (1 - tow)
    e = np.clip(np.maximum(e, 0) * hp, 0, .84); warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b)
    pool = sum(s * np.exp(-(((X - x) / (120 * s)) ** 2 + ((Y - y) / (22. * s)) ** 2)) for x, y, s in POOLS.values()); st = ex['street'] * front; foot = R.foot; spill = np.where((X > 446) & (X < 895), .60, np.where((X >= 895) & (X < 1274), .34, .10)) * np.exp(-np.clip(Y - foot, 0, None) / 17.); gr = st * (1 - np.exp(-(.95 * pool + spill + .06))) * hp
    low = np.maximum(ex['soil'], ex['crate']) * front * (.06 + .8 * pool.clip(0, .6) + .45 * ex['crate'] * spill) * hp; iron = ex['iron'] * front * (1 - l) * (.05 + .5 * np.exp(-np.minimum.reduce(list(d.values())) / 24.)) * hp
    parts = [(e, warm([1.10, 1.02, .86], [9, 7, 3])), (np.clip(warmth * hp, 0, .5), warm([1.16, .98, .70], [10, 5, 0])), (np.clip(bk * hp, 0, .7), warm([1.14, .97, .70], [8, 4, 0])), (np.clip(gr, 0, .8), warm([1.16, 1.0, .74], [10, 6, 0])), (np.clip(low, 0, .7), warm([1.2, 1.02, .72], [8, 5, 0])), (np.clip(iron, 0, .7), warm([1.3, 1.1, .8], [6, 4, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .10 * g(lit, 3) + .07 * g(lit, 14); lg = sum(.42 * np.exp(-np.hypot((X - x) / 1.4, (Y - y) / 1.4) / 5.) + .10 * np.exp(-np.hypot(X - x, Y - y) / 24.) for x, y in R.HEADS.values()); ha = e * (main > 0); fh = .05 * g(ha, 9) + .06 * g(ha, 36) + .10 * g(clock, 6)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 226, 190] + lg[..., None] * [255, 218, 160]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/zielona-gora-ratusz')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; bad = [(list(per)[i], list(per)[j]) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1]; print('overlap', bad[:8])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    rep = {'windows': per, 'lamps': {n: dict(center_xy=[round(float(q), 1) for q in R.HEADS[n]], mask_pixels=int((m > .5).sum())) for n, m in lm.items()}, 'surface_alpha_max': int(sf[..., 3].max())}
    if a.report: a.report.write_text(json.dumps(rep))
    print(len(per), 'windows', sum(v['level'] > 0 for v in per.values()), 'lit', sum(v['mask_pixels'] == 0 for v in per.values()), 'empty', rep['lamps'])
