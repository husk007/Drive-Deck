#!/usr/bin/env python3
"""Elblag Market Gate SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, crowns_<season>_back, BASE main, snow_cover_back, BASE front, ground_<season>, snow_cover_front.
Snow lies on roofs, gable copings, sills, cornices, steps, handrails, lamps, bollards, boughs and the street. The passage, panes and walls stay free. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_elblag_base_v2 as R
from export_elblag_light import BOX
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_olsztyn_surface import boughs
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(772., 1.7, 1400.); g = ndi.gaussian_filter; one = np.ones((H, W))
PL = lambda p: [(x / 2.125, y / 2.125) for x, y in p]; PR = lambda p: [(x / 2.2706 + 1040, y / 2.2706 + 60) for x, y in p]
GATE_ROOF = [(846, 132), (752, 262), (749, 266), (945, 266), (942, 262)]
HALL_ROOF = PR([(22, 1355), (270, 1105), (360, 1040), (470, 965), (664, 838), (658, 1075), (640, 1088), (400, 1190), (130, 1312)])
SMALL_ROOFS = [PR([(830, 612), (900, 622), (872, 748), (838, 690)]), PR([(1150, 352), (1200, 360), (1180, 420), (1150, 385)]), PL([(862, 526), (922, 526), (905, 625), (870, 600)]), PL([(752, 72), (806, 72), (770, 118)]), PR([(1420, 150), (1435, 150), (1435, 232), (1420, 215)]), PR([(785, 640), (822, 640), (838, 700), (872, 745), (852, 750), (812, 715)]), PR([(1372, 218), (1420, 222), (1435, 240), (1435, 305), (1400, 270)])]
CORNICES = [(PL([(0, 945), (135, 1028)]), 3.4), (PL([(175, 975), (520, 1190)]), 3.6), (PL([(745, 1228), (860, 1312)]), 2.2), (PR([(1143, 1226), (1435, 1138)]), 3.0), ([(R.CX - 98, 688.5), (R.CX - 45, 688.5)], 2.0), ([(R.CX + 45, 688.5), (R.CX + 98, 688.5)], 2.0)]
STEPS = [(PL([(190, 1838), (450, 1822)]), 4), (PL([(266, 1874), (475, 1857)]), 4.5), (PL([(344, 1912), (580, 1880)]), 5), (PL([(425, 1950), (604, 1912)]), 5.5), (PL([(566, 1808), (622, 1802)]), 3), (PL([(700, 1832), (792, 1826)]), 3), (PL([(792, 1822), (862, 1816)]), 2.5), (PL([(812, 1846), (912, 1838)]), 3), (PL([(846, 1884), (945, 1864)]), 3.5), (PL([(868, 1789), (985, 1791)]), 2.5), (PL([(985, 1830), (1028, 1828)]), 2.2), (PR([(980, 1790), (1107, 1787)]), 3.5), (PR([(935, 1814), (1107, 1812)]), 4), (PR([(890, 1838), (1107, 1838)]), 4)]
RAILS = [PL([(197, 1648), (300, 1650), (478, 1738), (500, 1762)]), PL([(382, 1656), (470, 1657), (632, 1745)]), PL([(690, 1688), (820, 1756)]), PL([(860, 1692), (905, 1694), (1000, 1757)]), PL([(1118, 1706), (1168, 1738)])]


def lantern(dx, dy): return [(188 + dx, 403 + dy), (205 + dx, 383 + dy), (223 + dx, 374 + dy), (241 + dx, 383 + dy), (259 + dx, 404 + dy)]


def sills():
    o = []
    for n, p, _ in BOX:
        (x0, _), (x1, _), (x2, y2), (x3, y3) = p; w = x1 - x0
        if n in ('left_3', 'left_6', 'left_7', 'left_8', 'right_13', 'right_27', 'right_28') or w < 4.5: continue
        m = 1.6 if n[0] == 'l' else 1.2; k = (y2 - y3) / (x2 - x3); e = min(5., .22 * w + 1.5); a, b = (x3 - 1, x2 + (2.2 * e if n[0] == 'l' else 1)) if n[0] == 'l' else (x3 - 2.2 * e, x2 + 1); d = 2.2 if w > 14 else 1.2; o.append(([(a, y3 + k * (a - x3) + d), (b, y3 + k * (b - x3) + d)], 2.4 if w > 14 else 1.5))
    for n, (x, y, w, h) in R.WINDOWS.items(): o.append(([(round(x - 8) + 8 - 7, y + h - .6), (round(x - 8) + 8 + 7, y + h - .6)], 1.5))
    return o


def back(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; A = np.zeros((H, W)), one; hp = lu - g(lu, (3, 3)); wind = noise((H, W), (6, 16), 9401) + .5 * noise((H, W), (2, 5), 9402)
    grass = ob * ss(816, 820, Y) * (Y < 827); A = merge(A, grass * .92, .92 * one); wood = ob * (Y < 818) * ss(812, 772, Y); wood *= ~((X > 803) & (X < 890)); A = merge(A, g(np.clip(rim(ob, 2), 0, 1), .5) * wood * .5 + wood * .20 * ss(0, 1, wind), .94 * one)
    A = merge(A, boughs(rd('trunks_back'), 9411)[0] * (1 - om) * .85, .95 * one); A = A[0] * (1 - om), A[1]
    red = ss(30, 46, g(c[..., 0] - c[..., 2], .7)); lay = lambda p, k: g(poly(p), .5) * om * np.clip(k - .30 * ss(.9, 2.2, wind) - .14 * ss(-5, -18, hp), 0, 1)
    dorm = poly([(834, 214), (846, 204), (859, 214), (859, 252), (834, 252)]); A = merge(A, lay(GATE_ROOF, .95) * (1 - dorm), .93 + .005 * np.clip(hp, -20, 10) + .02 * wind); a, s = ledge([(834, 220), (846.5, 207.5), (859, 220)], 2.4, .6, 9420); A = merge(A, a * om * .95, s)
    dark = PR([(340, 1100), (450, 1098), (398, 1180), (345, 1200)]); light = PR([(500, 1085), (640, 985), (610, 1030), (525, 1085)]); A = merge(A, lay(HALL_ROOF, .95) * (1 - poly(dark)) * (1 - .5 * poly(light)), .92 + .005 * np.clip(hp, -20, 10) + .02 * wind)
    for p in SMALL_ROOFS: A = merge(A, lay(p, .92), .93 + .004 * np.clip(hp, -20, 10))
    # copings, chimneys and the finial: up-facing edges of the silhouette
    r = ndi.grey_opening(rim(np.maximum(om, of), 4, 1), (1, 3)) * (Y < 700) * (Y > 5); A = merge(A, np.clip(1.25 * g(r, .5), 0, 1) * om * .94, .97 * one); lip = ndi.grey_dilation(om, (5, 1)); n = 0
    for p, t in CORNICES + sills() + STEPS + [(p, 1.6) for p in RAILS]: n += 1; a, s = ledge(p, t, .7, 9430 + n); A = merge(A, a * lip * .95, s)
    foot = om * ss(3.5, 0, R.FOOT - Y + 1.2 * noise((H, W), (1, 5), 9403)) * (abs(X - R.CX) < 98) * (abs(X - R.CX) > 37); A = merge(A, foot * .85, .93 * one); return A[0] * (1 - np.minimum(8 * glass, 1)) * (1 - of), A[1]


def front(rd, ex):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; st = ex['street'] * of; hp = lu - g(lu, (1.6, 5)); depth = ss(835, 880, Y); rel = G.relief(9450, ((3.0, .055), (1.1, .035), (.45, .020))); iron = of * (1 - ex['street'])
    walk = np.maximum.reduce([G.track(p, h) * k for p, h, k in (([(560, 941), (585, 890), (600, 850), (640, 832)], .55, .9), ([(1672, 928), (1420, 886), (1220, 858), (1060, 838)], .5, .85), ([(870, 941), (846, 880), (846, 840)], .35, .6), ([(1130, 941), (930, 870), (870, 841)], .28, .75), ([(1290, 941), (985, 866), (890, 841)], .28, .75))]); prints = ss(-.2, 1., G.field(.55, 9453) + .5 * G.field(1.2, 9454)); thin = ss(.7, 2.0, G.field(4., 9455) + .7 * G.field(1.4, 9456)); joint = ss(-3, -13, hp) * depth
    cover = .97 - walk * (.18 + .42 * prints) - thin * (.20 + .30 * joint) - .10 * joint; hole = np.exp(-((X - R.CX) / 40.) ** 4) * ss(846, 839, Y); A = np.zeros((H, W)), one; A = merge(A, g(st, .4) * st * (1 - .75 * hole) * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    gw = rd('ground_winter')[..., 3] / 255.; A = merge(A, gw * np.clip(.86 - .25 * ss(.6, 1.8, noise((H, W), (1.2, 4), 9457)), 0, 1), .93 * one)
    r = ndi.grey_opening(rim(ss(.3, .7, g(iron, .6)), 3, 1), (1, 3)) * (Y > 550); A = merge(A, np.clip(1.3 * g(r, .5), 0, 1) * iron * .95, .97 * one); n = 0
    for p, t in [(lantern(0, 0), 3.2), (lantern(151, -2), 3.2), ([(216, 361), (223, 357), (230, 361)], 1.8), ([(367, 359), (374, 355), (381, 359)], 1.8), ([(228, 488), (296, 487)], 2.0), ([(316, 487), (380, 485)], 2.0), ([(300, 465), (305.5, 461), (311, 465)], 1.6), ([(286, 876), (300, 868)], 2.2), ([(320, 868), (335, 876)], 2.2)]: n += 1; a, s = ledge(p, t, .8, 9480 + n); A = merge(A, a * ndi.grey_dilation(of, (5, 3)) * .95, s)
    lamp = rd('lamps_mask')[..., 3] / 255.; return A[0] * (1 - np.minimum(3 * lamp, 1)), A[1]


TYPES = {'paving': ((0, 120, 255), .85), 'plaster': ((220, 205, 150), .55), 'brick': ((170, 60, 90), .62), 'roof_tile': ((190, 70, 50), .70), 'metal': ((90, 90, 110), .60), 'grass': ((60, 170, 60), .50)}


def wet(rd, ex):
    base = rd('base_reference'); c = base[..., :3]; al = base[..., 3] / 255.; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); red = ss(40, 58, g(c[..., 0] - c[..., 2], 2.)); dry = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.; tile = np.maximum.reduce([poly(p) for p in [GATE_ROOF, HALL_ROOF] + SMALL_ROOFS[:5]]) * om; hole = poly(R.arch(R.CX - .5, 742, 34, 838.5, 777)) * om; o, a = np.zeros((H, W, 3)), np.zeros((H, W))
    for k, m in [('grass', ob), ('plaster', om), ('brick', om * red), ('roof_tile', tile), ('paving', ex['street'] * of), ('metal', of * (1 - ex['street']))]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - np.minimum(6 * dry, 1)) * (1 - .8 * hole); a[a < .01] = 0; o[a <= 0] = 0; b = (a > 0) & (o.sum(2) == 0); o[b] = TYPES['plaster'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/elblag-brama-targowa')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); ex = R.build()[2]
    sb, sf = paint(back(rd, ex)), paint(front(rd, ex)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd, ex); save(w, o / 'wetness_mask.png'); gw, gl = rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]; al = np.maximum(rd('base_reference')[..., 3], rd('trunks_back')[..., 3]); up = ndi.maximum_filter(al, (11, 5)); S = np.maximum(sb[..., 3], sf[..., 3])
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((sb[..., 3] > 25) & (gw > 127)).sum()), 'snow_on_lamp_glass_px': int(((sf[..., 3] > 25) & (gl > 127)).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & ((gw > 127) | (gl > 127))).sum()), 'snow_over_5px_above_base_px': int(((S > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}))
