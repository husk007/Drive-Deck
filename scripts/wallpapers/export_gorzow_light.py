#!/usr/bin/env python3
"""Gorzow Cathedral LIGHT: windows of the cathedral and houses, five street lamps, floodlight on the cathedral, lamp light on walls, shrubs and paving, soft glow. Registered to BASE V2.

Lamp posts at the aisle and on the right stand in the photo of 2022. The floodlight arrangement is the project's own (no openable night photo of this view was used): from the foot of the tower upwards, with
separate light on the clock storey. The signal mast stays dark: a lamp of a traffic signal would imply a changing state.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_gorzow_base_v2 as R
from export_wroclaw_light import H, L, W, X, Y, area, ss

P = lambda *p: [R.F(*q) for q in p]
# cathedral, photo points: name, outline, evening level, threshold (dark glass) or 0 (whole pane)
CHURCH = [('tower_top_left', P((1212, 922), (1212, 838), (1218, 826), (1228, 823), (1238, 830), (1240, 922)), .7, 0), ('tower_top_right', P((1271, 935), (1271, 850), (1287, 840), (1287, 935)), 0, 0), ('tower_upper', P((1160, 1066), (1160, 1005), (1168, 992), (1186, 998), (1196, 1016), (1196, 1066)), .72, 0),
          ('tower_middle', P((1161, 1322), (1161, 1226), (1196, 1226), (1196, 1322)), .78, -1), ('tower_lower', P((1163, 1533), (1163, 1492), (1174, 1470), (1188, 1494), (1188, 1533)), .74, 0), ('transept', P((539, 1681), (539, 1612), (548, 1594), (569, 1581), (590, 1594), (596, 1612), (596, 1681)), .82, 96),
          ('aisle', P((720, 1770), (720, 1600), (726, 1580), (733, 1600), (733, 1770)), .7, 84), ('tower_side', P((827, 1562), (827, 1470), (833, 1440), (839, 1470), (839, 1562)), .62, 74)]
CORNER = [('corner_front_1', [(0, 581), (17.5, 583), (17.5, 628), (0, 626)], .74), ('corner_front_2', [(0, 681), (13.5, 682), (13.5, 734), (0, 732)], 0), ('corner_front_3', [(0, 788), (11, 791), (11, 836), (0, 836)], .7), ('corner_side_1', [(66, 594), (71, 600), (71, 643), (66, 640)], 0), ('corner_side_2', [(76, 604), (80, 609), (80, 650), (76, 647)], .7), ('corner_side_3', [(64, 690), (69, 694), (69, 739), (64, 737)], .66), ('corner_side_4', [(73, 695), (77, 698), (77, 742), (73, 740)], 0)]
FLOORS = (('upper', 1621.5, 1641, 712.5, 738), ('middle', 1623.5, 1642.5, 759.5, 787), ('ground', 1623.5, 1643, 810, 836.5))


def boxes():
    rng = np.random.default_rng(77); o = []
    for h in R.houses():
        name, plane, b, d, q = h
        for f, x0, x1, y0, y1 in FLOORS:
            for i in range(b):
                if f == 'ground' and i == d: continue
                p = R.on_house(h, i, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); lev = round(float(rng.choice([0, 0, 0, .62, .68, .74, .8])), 2)
                if p[1][0] - p[0][0] > 2.2 and p[0][0] < W - 3 and p[0][0] > 80: o.append((f'{name}_{f}_{i + 1}', p, lev, plane))
    return o


BOX = boxes()
CLOCK = [R.F(1179 + 35 * np.cos(u) + 1.5 * np.sin(u), 632 + 38 * np.sin(u) + 6 * np.cos(u)) for u in np.linspace(0, 2 * np.pi, 40)]
POOLS = {'pole_1': (190, 922, 1.9), 'pole_2': (352, 872, 1.2), 'nave': (517, 866, .95), 'square': (1180, 880, 1.25), 'right': (1520, 882, 1.25)}


def build(base, pl, ex):
    c = base[..., :3]; al = base[..., 3] / 255.; lu = c @ L; g = ndi.gaussian_filter; main, front, back = pl['main'], pl['front'], pl['back']; w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    def add(n, a, v, p):
        nonlocal w, lit; x, y = zip(*p)
        if (a > .5).sum() < 3: return                                              # hidden behind the cathedral or outside the frame
        w = np.maximum(w, a); lit = np.maximum(lit, a * v); per[n] = dict(level=v, bbox_xyxy=[max(int(np.floor(min(x))), 0), max(int(np.floor(min(y))), 0), min(int(np.ceil(max(x))), W), int(np.ceil(max(y)))], mask_pixels=int((a > .5).sum()))
    for n, p, v, t in CHURCH: k = 1. if t == 0 else np.maximum(ss(78, 62, lu), ss(8, 18, c[..., 2] - c[..., 0] + 14) * ss(70, 95, lu)) if t < 0 else ss(t + 14, t - 6, lu); add(n, area(p) * main * k, v, p)
    for n, p, v in CORNER: add(n, area(p) * main * ss(190, 165, lu), v, p)
    for n, p, v, o in BOX: add(n, area(p) * (main if o == 2 else back) * ss(152, 118, lu), v, p)
    lm = {n: area(p) * front * ss(120, 150, lu) for n, p in R.GLASS.items()}; l = np.maximum.reduce(list(lm.values())); clock = area(CLOCK) * main
    hall = ex['hall'] * main; house = main * (1 - np.clip(ex['hall'], 0, 1)); hp = np.clip(1 + .016 * (lu - g(lu, 1.8)), .6, 1.3)
    tower = area(P((903, 730), (1100, 770), (1240, 785), (1441, 836), (1489, 1863), (893, 1863))); side = area(P((768, 854), (903, 740), (893, 1863), (748, 1856))); shaft = area(P((960, 470), (1060, 430), (1185, 430), (1266, 478), (1258, 760), (1236, 780), (1130, 770), (1060, 700), (965, 576))); helm = hall * (1 - np.maximum(shaft, 0)) * (Y < 246); roof = hall * (1 - np.clip(tower + side + shaft, 0, 1)) * (Y >= 246) * (X > 700)
    nave = hall * (1 - np.clip(tower + side + shaft, 0, 1)) * (X < 716) * (Y > 560); wall = ss(26, 44, c[..., 0] - c[..., 2]) * ss(74, 100, g(lu, 1.2)); rise = 860 - Y
    up = .62 * np.exp(-np.clip(rise, 0, None) / 150.) + .24 * np.exp(-np.clip(rise, 0, None) / 520.); beam = 1 + .16 * np.cos((X - 897) / 62. * 2 * np.pi); e = tower * up * beam + side * up * .70 + nave * (.42 * np.exp(-np.clip(rise, 0, None) / 90.) + .06) * (.45 + .55 * wall) + shaft * (.20 + .46 * np.exp(-np.clip(372 - Y, 0, None) / 70.)) + helm * .16 + roof * .07; e = np.maximum(e * (hall > 0), clock * .60)
    d = {n: np.hypot(X - x, (Y - y) * .8) for n, (x, y) in R.HEADS.items()}; hl = .66 * np.exp(-(d['pole_1'] / 190.) ** 1.3) * (Y > 470); bk = back * (.10 + .55 * np.exp(-(d['pole_2'] / 120.) ** 1.3) + .22 * np.exp(-np.clip(840 - Y, 0, None) / 26.)); sq = .60 * np.exp(-(np.hypot((X - 1180) / 1.3, Y - 800) / 95.) ** 1.6) + .60 * np.exp(-(np.hypot((X - 1520) / 1.3, Y - 800) / 95.) ** 1.6) + .07
    e = np.clip(np.maximum.reduce([e, house * np.where(X < 110, hl + .06, sq), bk, nave * .5 * np.exp(-(np.hypot(X - 530, Y - 790) / 70.) ** 1.5)]) * hp, 0, .84); warm = lambda k, b: (lambda q: q * np.minimum(1, 246 / np.maximum(q[..., :1], 1)))(c * k + b)
    pool = sum(s * np.exp(-(((X - x) / (118 * s)) ** 2 + ((Y - y) / (21. * s)) ** 2)) for x, y, s in POOLS.values()); st = ex['street'] * front; gx = ss(560, 720, X) * ss(1075, 1015, X); gr = st * (1 - np.exp(-(.95 * pool + .55 * gx * np.exp(-np.clip(Y - 860, 0, None) / 16.) + .07))) * hp; bush = (ex['shrub'] | ex['planter']) * front * (.10 + .55 * np.exp(-(np.hypot(X - 190, Y - 880) / 130.) ** 1.5) + .42 * np.exp(-(np.hypot(X - 560, Y - 850) / 90.) ** 1.5) + .40 * np.exp(-(np.hypot(X - 1165, Y - 862) / 70.) ** 1.5) + .34 * gx) * hp
    iron = ex['iron'] * front * (1 - l) * (.05 + .5 * np.exp(-np.minimum.reduce(list(d.values())) / 26.)) * hp
    parts = [(e, warm([1.10, .97, .70], [8, 4, 0])), (np.clip(gr, 0, .8), warm([1.16, 1.0, .72], [10, 6, 0])), (np.clip(bush, 0, .7), warm([1.2, 1.02, .72], [8, 5, 0])), (np.clip(iron, 0, .7), warm([1.3, 1.1, .8], [6, 4, 0]))]; tot, rgb = np.zeros((H, W)), np.zeros((H, W, 3))
    for a, q in parts: rgb = rgb + np.clip(q, 0, 250) * (a * (1 - tot))[..., None]; tot = tot + a * (1 - tot)
    rgb = rgb / np.maximum(tot, 1e-6)[..., None]; a = np.minimum(tot, .92) * (1 - .85 * w) * (1 - l) * al; a[a < .012] = 0
    wn = .10 * g(lit, 3) + .07 * g(lit, 14); lg = sum(.42 * np.exp(-np.hypot((X - x) / 1.8, Y - y - 2) / 4.2) + .11 * np.exp(-np.hypot(X - x, Y - y) / 24.) for x, y in R.HEADS.values()); fh = .05 * g(e * hall, 9) + .06 * g(e * hall, 36)
    ga = 1 - (1 - np.clip(wn, 0, 1)) * (1 - fh) * (1 - np.clip(lg, 0, .7)); ga = np.where(ga < .006, 0, ga); s = np.maximum(wn + fh + lg, 1e-6)[..., None]; glow = np.dstack([(wn[..., None] * [255, 206, 142] + fh[..., None] * [255, 206, 146] + lg[..., None] * [255, 218, 160]) / s, ga * 255]); return w, l, lm, per, np.dstack([rgb.clip(0, 255), a * 255]), glow


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/gorzow-katedra')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    pl = {k: rd('occlusion_' + k)[..., 3] / 255. for k in ('back', 'main', 'front')}; w, l, lm, per, sf, gl = build(rd('base_reference'), pl, R.build()[2]); white = lambda m: np.dstack([np.full((H, W, 3), 255.), m * 255])
    b = [v['bbox_xyxy'] for v in per.values()]; bad = [(list(per)[i], list(per)[j]) for i, p in enumerate(b) for j, q in enumerate(b[:i]) if p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1]; print('overlap', bad[:8])
    for n, v in dict(windows_mask=white(w), lamps_mask=white(l), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(o / f'{n}.png', optimize=True)
    rep = {'windows': per, 'lamps': {n: dict(center_xy=[round(float(q), 1) for q in R.HEADS[n]], mask_pixels=int((m > .5).sum())) for n, m in lm.items()}, 'surface_alpha_max': int(sf[..., 3].max())}
    if a.report: a.report.write_text(json.dumps(rep))
    print(len(per), 'windows', sum(v['level'] > 0 for v in per.values()), 'lit', sum(v['mask_pixels'] == 0 for v in per.values()), 'empty', rep['lamps'])
