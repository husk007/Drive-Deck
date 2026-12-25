#!/usr/bin/env python3
"""Legnica Herring Houses SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, snow_cover_front.
Snow lies on tiled roofs, gable outlines, mouldings, sills, roof edges of the theatre, the lamp and the setts; trodden paths show the stone. Walls, panes and the arcades stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_legnica_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, merge, noise, paint, rim

G = Ground(750., 1.6, 1185.); g = ndi.gaussian_filter; one = np.ones((H, W)); at = lambda f, *q: [R.F(f(*p)) for p in q]
MAIN, FAR = [], []
for _h in R.HOUSES:
    _f, _i, (_a, _b), _e = _h['f'], _h['id'], _h['x'], _h['eave']; hor = lambda a, b, y, t: MAIN.append((at(_f, (a, y), (b, y)), t))
    hor(_a + 6, _b - 4, _e, 2.0)
    if 'neck' in _h: _p, _q, _y = _h['neck']; hor(_p, _q, _y - 6, 2.0)
    if 'cap' in _h: _x, _p, _y, _t = _h['cap']; MAIN.append((at(_f, (_p, _y - 4), (_x, _t), (2 * _x - _p, _y - 4)) if _i == 1 else at(_f, *R.arc(_x, _y - 14, (_x - _p) * .62, _y - 14 - _t)), 2.0))
    if 'ped' in _h: (_p, _q, _y), (_x, _t) = _h['ped']; MAIN.append((at(_f, (_p, _y - 10), (_x, _t - 4), (_q, _y - 10)), 2.6)); hor(_p + 24, _q - 24, _y - 15, 1.6)
    if 'lunette' in _h: _x, _y, _r, _ = _h['lunette']; hor(_x - _r - 24, _x + _r + 24, _y - 1, 1.8)
    if 'attic' in _h: _p, _q, _r, _s = _h['attic'][1]; hor(_p - 3, _r + 3, _s - .5, 1.4)
    for _, (_p, _q, _r, _s) in _h['win']: hor(_p - 4, _r + 4, _s - .5, 1.6)
    if _i == 1: hor(_a + 30, _b - 18, 516, 1.5)
    if _i in (5, 6): hor(_a, _b, 656 if _i == 5 else 689, 1.6)
    if _i == 7: hor(_a, _b, 673, 1.3); hor(_a, _b, 735, 1.4)
MAIN += [(at(R.D, (100, 150), (738, 150)), 2.4), (at(R.D, (100, 307), (722, 307)), 1.6)] + [(at(R.D, (q[0] - 5, q[3]), (q[2] + 5, q[3])), 1.5) for q in R.NEIGH]
FAR = [(at(R.R, *p), t) for p, t in ((((356, 68), (814, 68)), 2.2), (((346, 100), (820, 100)), 1.8), (((1224, 76), (1657, 76)), 2.2), (((1214, 108), (1663, 108)), 1.8), (((262, 193), (676, 193), (724, 268)), 2.6), (((722, 268), (800, 243), (1228, 243)), 2.6), (((1140, 292), (1648, 292)), 1.8), (((1642, 232), (1696, 232)), 1.8), (((1694, 294), (1766, 294)), 1.8), (((1005, 203), (1123, 203)), 2.0), (((267, 268), (676, 268)), 1.2))] + [(at(R.R, (x - w, y), (x + w, y)), 2.) for x, y, w in ((527, 38, 12), (613, 36, 17), (760, 36, 16), (1447, 44, 11), (922, 216, 10), (967, 216, 10), (1140, 216, 10), (79, 14, 19))] + [(at(R.B, *p), 2.) for p in (((1484, 134), (1520, 96)), ((1520, 78), (1560, 66), (1600, 80)), ((1600, 96), (1640, 118)))]


def back(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9901) + .5 * noise((H, W), (2, 5), 9902); q = np.clip(.95 - .20 * ss(1., 2.2, wind) - .16 * ss(-6, -24, hp), 0, 1)
    A = merge(A, g(ex['tile'], .4) * q, .93 + .004 * np.clip(hp, -20, 10) + .02 * wind); n = 0; up = ndi.grey_dilation
    r = rim(om, 3, 1) * (Y < 470); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * om * .9, .97 * one)
    for m, ls in ((ob, FAR), (om, MAIN)):
        lip = up(m, (7, 3))
        for p, t in ls: n += 1; a, s = ledge([(float(x), float(y)) for x, y in p], t, .6, 9900 + n); A = merge(A, a * lip * (1 if m is om else (1 - om)) * .95, s)
    foot = om * (1 - ex['vault']) * ss(3., .6, R.FOOT - Y + 1.2 * noise((H, W), (1, 5), 9904)); A = merge(A, foot * .8, .93 * one); return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - of) * (1 - ex['vault']), A[1]


def front(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; st = ex['street'] * of; hp = lu - g(lu, (1.6, 5)); depth = ss(803, 860, Y); rel = G.relief(9950, ((1.6, .055), (.7, .035), (.3, .020))); A = np.zeros((H, W)), one
    walk = np.maximum.reduce([G.track(p, h) * k for p, h, k in (([(0, 814), (400, 812), (900, 811), (1300, 813), (1672, 812)], .8, .85), ([(985, 806), (1010, 830), (1130, 941)], .34, .9), ([(300, 941), (640, 880), (1100, 858), (1672, 846)], .40, .75))])
    prints = ss(-.2, 1., G.field(.35, 9953) + .5 * G.field(.8, 9954)); thin = ss(.7, 2., G.field(2., 9955) + .7 * G.field(.8, 9956)); joint = ss(-3, -13, hp) * depth; cover = .97 - walk * (.18 + .42 * prints) - thin * (.18 + .28 * joint) - .10 * joint; A = merge(A, g(st, .4) * st * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    for i, (p, t) in enumerate([(at(R.D, (cx - 56, y + 48), (cx - 40, y + 42), (cx - 25, y + 24), (cx - 20, y - 2), (cx + 20, y - 2), (cx + 25, y + 24), (cx + 40, y + 42), (cx + 56, y + 48)), 2.4) for cx, y in ((243, 604), (379, 879))] + [(at(R.D, (268, 1468), (344, 1468)), 2.), (at(R.D, (262, 1544), (350, 1544)), 1.8), (at(R.D, (286, 1091), (334, 1091)), 1.4)]): a, s = ledge([(float(x), float(y)) for x, y in p], t, .6, 9960 + i); A = merge(A, a * ndi.grey_dilation(ex['iron'], (5, 3)) * .95, s)
    return A[0] * (1 - np.minimum(3 * rd('lamps_mask')[..., 3] / 255., 1)), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((190, 70, 50), .70), 'metal': ((90, 90, 110), .60)}


def wet(rd, ex):
    al = rd('base_reference')[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); dry = np.maximum.reduce([rd('windows_mask')[..., 3] / 255., rd('lamps_mask')[..., 3] / 255., ex['glass'], ex['wood'], ex['vault']]); o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in (('plaster', np.maximum(ob, om)), ('roof_tile', ex['tile']), ('metal', ex['metal'] * (1 - of)), ('paving', ex['street'] * of), ('metal', ex['iron'] * of)): m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['metal'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/legnica-kramy-sledziowe')); ap.add_argument('--out', type=Path); ap.add_argument('--report', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = rd('base_reference')[..., 3]; up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    rep = {'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((S > 25) & (gl > 127)).sum()), 'snow_inside_arcades_px': int(((sb[..., 3] > 25) & (ex['vault'] > .5)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (al == 0)).sum())}}; print(json.dumps(rep))
    if a.report: a.report.write_text(json.dumps(rep))
