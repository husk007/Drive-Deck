#!/usr/bin/env python3
"""SURFACE of Hiellego: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front, trunks and crowns of the pavement trees, ground_<season>, snow_cover_front.
Ledges above eye height are seen from below, so they show only the front edge of the snow; its depth follows the distance of the wall.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_light import LEFT, RIGHT, VX
from export_mszczonow_trunks import H, W, L, save, ss
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, raise_up, rim

G = Ground(668., 1.6, 1100., 570.)                       # the model of lighting.json
R, B = 16., 10.                                          # metres from the camera axis to the right and left wall
# ledges in native pixels: top edge of the ledge, centimetres of snow, pixels painted below the edge
WALL_R = [([(906, 409), (1000, 351), (1150, 239), (1300, 134), (1484, 0)], 7, 1.2), ([(920, 380), (1018, 306), (1072, 259), (1150, 200), (1262, 118), (1290, 93), (1415, 0)], 5, .8),
          ([(1340, 266), (1397, 217)], 5, .8), ([(1395, 199.5), (1425, 189)], 6, .8), ([(1419, 205), (1490, 185)], 5, .8), ([(1196, 337), (1227, 304)], 5, .8), ([(1225, 296), (1247, 288)], 6, .8), ([(1242, 304), (1285, 296)], 5, .8),
          ([(1099, 387), (1118, 365)], 5, .7), ([(1117, 356), (1131, 351)], 6, .7), ([(1130, 361), (1157, 357)], 5, .7), ([(1025, 427), (1040, 410)], 5, .6), ([(1037, 401), (1049, 398)], 6, .6), ([(1046, 405), (1067, 403)], 5, .6),
          ([(971, 452), (982, 439)], 5, .5), ([(979, 432), (990, 429)], 6, .5), ([(989, 436), (1002, 434)], 5, .5), ([(928, 474), (938, 461)], 5, .5), ([(936, 457), (943, 454)], 6, .5), ([(941, 460), (952, 459.5)], 5, .5),
          ([(1590, 421.5), (1672, 404)], 8, 1.5), ([(1346, 476.5), (1485, 447.5)], 8, 1.4), ([(1201, 506.5), (1280, 489)], 8, 1.2), ([(1102, 528.5), (1154.5, 517)], 8, 1.), ([(1028.6, 545), (1067.4, 537.6)], 8, .8), ([(973, 557.8), (1001, 551)], 8, .8), ([(931, 565.6), (952, 561)], 8, .7),
          ([(892, 566), (910.6, 560)], 9, 1.2), ([(868, 574), (883, 568)], 9, 1.2), ([(844.4, 579), (860, 573)], 9, 1.2), ([(823, 583.6), (839, 578)], 9, 1.2),
          ([(1597.5, 346.5), (1672, 325)], 4, .6), ([(1351, 419.5), (1487, 379.5)], 4, .6), ([(1204, 462.5), (1280.5, 439.5)], 4, .6), ([(1104, 491.5), (1154.5, 476)], 4, .5), ([(1032, 513), (1067, 503.5)], 4, .4),
          ([(1203, 700), (1280.5, 700)], 5, 1.4), ([(1103, 692.5), (1155, 693.7)], 5, 1.2), ([(1030, 687.6), (1067.4, 688.4)], 5, 1.), ([(974, 684), (1001, 685)], 5, .9), ([(930.6, 681), (951.6, 680.6)], 5, .8), ([(896, 676.6), (911.4, 676)], 5, .7),
          ([(818.5, 497), (850, 484), (885, 470), (912, 458.5)], 14, 5)]
WALL_L = [([(0, 266), (45, 298), (100, 341), (150, 377), (200, 413), (266, 461)], 7, 1.2), ([(7.5, 31.5), (46, 77)], 6, .9), ([(2.5, 223), (46, 258)], 6, .9), ([(71, 109), (103, 145.5)], 6, .9), ([(67, 276.5), (102.5, 306.5)], 6, .9), ([(124, 7.5), (150, 46)], 6, .8), ([(123, 169.5), (147.5, 196.5)], 6, .8), ([(121, 324), (150, 346.5)], 6, .8),
          ([(171, 69), (190.5, 98.5)], 6, .7), ([(169, 219), (188, 240.5)], 6, .7), ([(165, 360), (188, 376)], 6, .7), ([(202.5, 120), (218, 141.5)], 6, .6), ([(201, 254), (217, 271.5)], 6, .6), ([(199.5, 388), (217, 402)], 6, .6), ([(229, 159.5), (244, 178)], 6, .5), ([(228, 284), (243, 299)], 6, .5), ([(227, 412.5), (243, 423.5)], 6, .5),
          ([(0, 512.5), (41, 522.5)], 6, 1.), ([(62.5, 529), (99, 538.5)], 6, .9), ([(119, 545), (146, 551)], 6, .8), ([(163, 559), (184.5, 564)], 6, .8), ([(197.5, 568), (215.5, 572.5)], 6, .7), ([(226, 575.5), (241, 579)], 6, .6)]
FLAT = [([(267, 379.5), (405, 382.8), (470, 384.6), (593, 389.6), (690, 393.6), (830, 399.4), (909, 402.4)], 3.4, 1.6),          # bridge roof
        ([(982, 82.5), (1018, 83.5), (1155, 100.5), (1210, 104.5)], 2.4, .8), ([(860, 249), (978, 91)], 1.8, .7), ([(993, 190.5), (1107, 200)], 2.4, .8), ([(860, 328), (983, 200.5)], 1.8, .7),
        ([(1069, 55.5), (1105, 57.5)], 2.2, .8), ([(1072.6, 175.5), (1109, 178)], 2.2, .8), ([(1176.6, 64.5), (1209, 67)], 2., .8), ([(1226, 69.5), (1258, 71.5)], 2., .8), ([(1069, 107), (1091.6, 104.3), (1113, 108.4)], 2., .7)]
COPING = [(0, 698.5), (100, 689.2), (187.5, 681.4), (275, 673), (350, 666.4), (400, 663)]
RAILS = [[(0, 723.5), (24, 720.5)], [(47, 718), (195, 699.5)], [(205, 698), (277, 689.5)], [(284, 688), (325, 683)], [(330, 682), (355, 679)], [(360, 678.5), (377, 676)], [(0, 855), (24, 846)], [(47, 834), (193, 777.5)], [(205, 774), (275, 747)]]
BALLS = [((35, 705.6), 6.4), ((199, 689.4), 3.2)]
BOX = [(1521, 663), (1540, 659.2), (1564, 658.6), (1590, 665.4)]
# bollards: centre x, top and front foot of the dome, half width of the dome and of the plinth
BOLLARDS = [(712.5, 689.5, 700, 6, 8), (739, 692, 705, 7.5, 9.5), (773, 697, 711.5, 9, 11), (819, 703.5, 720, 10.8, 13), (909, 716, 733.5, 13.5, 16.5), (1030.5, 733.5, 757, 17, 21.8), (1182.5, 756, 787, 22.8, 28.8), (1334.7, 777.5, 817, 29.8, 37), (1628.5, 816.5, 871, 43, 55)]
KERB = [(265, 941), (281, 912), (307, 891), (367, 831), (420, 754), (460, 709), (480, 680)], [(281, 941), (307, 906), (370, 843), (424, 759), (462, 711), (481, 681)]
RUTS = [[(501, 675), (460, 941)], [(527, 675), (730, 941)], [(556, 675), (1040, 941)], [(580, 675), (1310, 941)]]
WALKS = [[(440, 690), (130, 941)], [(700, 681), (880, 709), (1180, 752), (1420, 790), (1672, 836)]]


def ledge(p, t, under, seed, gap=None):
    """Snow on a ledge given by its top edge; t is the depth in px, a number or a function of x. Rounded ends, uneven top."""
    x, y = zip(*p); on = (X[0] + .5 >= x[0]) & (X[0] + .5 <= x[-1]); yy = np.interp(X[0] + .5, x, y); tt = t(X[0] + .5) if callable(t) else np.full(W, float(t)); e = np.clip(np.minimum(X[0] + .5 - x[0], x[-1] - X[0] - .5) / np.maximum(1.2 * tt, 1), 0, 1) ** .5
    h = tt * e * (1 + .15 * np.clip(ndi.gaussian_filter1d(np.random.default_rng(seed).standard_normal(W), 6) * 4.6, -1.6, 1.6)); a = np.clip(Y + 1 - (yy - h), 0, 1) * np.clip(yy + under * e - Y, 0, 1) * on; return a, .99 - .42 * np.clip((Y - yy + h) / (tt + under), 0, 1) ** 1.5


def domes():
    """Silhouettes of the measured bollard domes; terrain_near has a small notch in the nearest one."""
    return np.maximum.reduce([np.clip((1 - np.maximum(np.hypot((X + .5 - cx) / r, np.minimum((Y - yb) / (yb - yt), 0)), (Y - yb) / 3 + 1)) * r, 0, 1) for cx, yt, yb, r, _ in BOLLARDS])


def back(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; om, of, ob = (rd('occlusion_' + p)[..., 3] / 255. for p in ('main', 'front', 'back')); tn, far = rd('terrain_near')[..., 3] / 255., rd('terrain_far')[..., 3] / 255.; A = np.zeros((H, W)), np.ones((H, W))
    top = base[..., 3] / 255.; r = ndi.gaussian_filter(rim(top, 3, 3), .4) * ob * (Y < 663) * (1 - far); A = merge(A, np.clip(1.25 * r, 0, 1) * .95, np.full((H, W), .93)); A = merge(A, far * .72 * ob, .86 + .03 * noise((H, W), (1, 9), 901))
    a, s = ground(tn * ob, lu); A = merge(A, a, s); A = A[0] * (1 - om), A[1]
    C = np.zeros((H, W)), np.ones((H, W))
    for i, (p, cm, u) in enumerate(WALL_R): C = merge(C, *ledge(p, lambda x: np.maximum(cm / 100 * (x - VX) / R, 1.1), u, 910 + i))
    for i, (p, cm, u) in enumerate(WALL_L): C = merge(C, *ledge(p, lambda x: np.maximum(cm / 100 * (VX - x) / B, 1.1), u, 960 + i))
    for i, (p, t, u) in enumerate(FLAT): C = merge(C, *ledge(p, t, u, 1000 + i))
    for i, (x0, x1, y0, _) in enumerate((*RIGHT.values(), *LEFT.values())): C = merge(C, *ledge([(x0, y0 + .4), (x1, y0 + .4)], .17 * (x1 - x0) + .5, .4, 1020 + i))
    n = merge(A, C[0] * np.maximum(ndi.grey_dilation(om, (7, 3)), 0), C[1]); return n[0] * (1 - of), n[1]


def track(p, half, wave, seed):
    """Closeness to a path along the street: its centre drifts slowly, its edge is only slightly uneven."""
    q = [G.at(*v) for v in p]; xs, zs = [v[0] for v in q][::-1], [v[1] for v in q][::-1]; n = noise((1, 4096), 60, seed)[0]; f = noise((1, 4096), 7, seed + 1)[0]; i = np.clip(G.z * 28, 0, 4095).astype(int); return ss(half * 1.35, half * .65, np.abs(G.x - np.interp(G.z, zs, xs) - wave * n[i]) + .10 * half * f[i])


def ground(m, lu):
    """Snow on street and pavements with wheel tracks and trodden paths; cobbles show through where it is pressed thin."""
    rel = G.relief(840, ((3.2, .055), (1.1, .035), (.42, .020))); prints = ss(-.2, 1.0, G.field(.5, 843) + .5 * G.field(1.1, 844)); rut = np.maximum.reduce([track(p, .15, .025, 870 + 2 * i) for i, p in enumerate(RUTS)]); walk = np.maximum.reduce([track(p, .42, .06, 880 + 2 * i) for i, p in enumerate(WALKS)]); near = ss(676, 720, Y)
    hp = lu - ndi.gaussian_filter(lu, (2.5, 5)); u, l = (np.interp(Y[:, 0], [q[1] for q in p][::-1], [q[0] for q in p][::-1])[:, None] for p in KERB); face = np.clip(X - u + .5, 0, 1) * np.clip(l - X + .5, 0, 1) * (Y > 681); foot = np.clip(1 - (X - l) / np.maximum(.05 * (Y - 660), 1), 0, 1) * (X >= l) * (Y > 690)
    a = m * (1 - near * np.clip(rut * (.46 + .28 * prints), 0, .8)) * (1 - near * walk * (.20 + .34 * prints)) * (1 - .42 * face) * .985
    s = .915 + .12 * rel - near * (.10 * rut + .07 * rut * prints + .05 * walk + .10 * walk * prints) - .10 * face - .10 * foot + .0035 * np.clip(hp, -16, 8) * near; return a, s


def front(rd):
    base = rd('base_reference'); lu = base[..., :3] @ L; of = rd('occlusion_front')[..., 3] / 255.; tn = rd('terrain_near')[..., 3] / 255.; tf = rd('trunks_front')[..., 3] / 255.; gw = rd('ground_winter')[..., 3] / 255.; dm = domes(); tn = tn * (1 - dm); A = ground(tn * of, lu)
    obj = of * (1 - tn); A = A[0], A[1] - .16 * ndi.gaussian_filter(np.clip(ndi.shift(obj * (X > 690), (2, 5), order=1) - obj, 0, 1), 1.6)
    # grates: iron ribs stay readable under a thinner cover
    dark = ss(98, 78, ndi.gaussian_filter(lu, 2)) * tn * (X > 830) * (Y > 706) * (Y < 725 + (X - 830) * .19); A = A[0] * (1 - .30 * dark), A[1] - .03 * dark
    F = np.zeros((H, W)), np.ones((H, W)); green = gw * (X > 690) * (Y < 860)
    F = merge(F, green * ss(-.1, 1.2, noise((H, W), 1.1, 1200)) * .8, np.full((H, W), .96))                       # winter tufts poke out of the snow
    for i, (cx, yt, yb, r, rp) in enumerate(BOLLARDS):                        # measured domes: a cap on the crown and a ring on the plinth
        h = yb - yt; u = (X + .5 - cx) / r; v = np.sqrt(np.clip(1 - u ** 2, 0, 1)); w = np.sqrt(np.clip(1 - (u / .86) ** 2, 0, 1)); wave = ndi.gaussian_filter1d(np.random.default_rng(1210 + i).standard_normal(W), .16 * r)[None, :]; wave = wave / wave.std()
        hi = yb - .10 * r - (h - .10 * r) * v ** .8 - .07 * h * w; lo = yt + h * (.22 + .24 * w + .025 * wave); d = np.clip((Y + .5 - hi) / np.maximum(lo - hi, 1), 0, 1)
        cap = np.clip(Y + 1 - hi, 0, 1) * np.clip(lo - Y, 0, 1) * (np.abs(u) < .86); ry, yc = .13 * rp, yb - .13 * r; e = np.hypot((X + .5 - cx) / rp, (Y + .5 - yc) / ry); core = np.maximum((np.abs(u) < 1) & (Y + .5 < yc), np.hypot(u, (Y + .5 - yc) / (.13 * r)) < 1); ring = np.clip((1 - e) * ry + .5, 0, 1) * (1 - core)
        F = merge(F, ring * .95, np.full((H, W), .93) - .06 * (u > 0)); F = merge(F, cap * .98, 1. - .10 * np.clip(u + .2, 0, 1) - .34 * d ** 3 - .05 * d)
    rack = obj * ss(92, 72, lu) * (1 - tf) * (((X > 1064) & (X < 1110) & (Y > 708) & (Y < 757)) | ((X > 1318) & (X < 1494) & (Y > 740) & (Y < 806) & ~((X < 1372) & (Y > 775)))); F = merge(F, np.clip(1.35 * ndi.gaussian_filter(rim(rack, 2), .4), 0, 1) * .95 * (1 - tf), np.full((H, W), .96))
    sc = lambda cm: (lambda x: np.maximum(cm / 100 * (Y0(x) - 668) / 1.6, 1.0)); Y0 = lambda x: np.interp(x, [0, 200, 300, 400], [880, 793, 748, 705])
    F = merge(F, *ledge(COPING, sc(4), 2.6, 1100))
    for i, p in enumerate(RAILS): F = merge(F, *ledge(p, sc(1.7), .5, 1101 + i))
    for i, ((x, y), r) in enumerate(BALLS): v = np.linspace(-1, 1, 9) * r * .8; F = merge(F, *ledge([(x + k, y + r - np.sqrt(r * r - k * k)) for k in v], .40 * r, .5, 1120 + i))
    F = merge(F, *ledge(BOX, 5.2, 1.2, 1130))
    # pavement trees: boughs, rails and tops of the stakes; upright stems stay bare
    stem = ndi.grey_dilation(ndi.grey_opening(tf, (15, 1)), (1, 3)) * (1 - ndi.grey_opening(tf, (1, 13)))
    for solid, t, k in ((3, 2, .95), (1, 1, .50)): F = merge(F, np.clip(1.3 * ndi.gaussian_filter(rim(tf, t, solid) * (1 - .9 * stem), .4), 0, 1) * k, np.full((H, W), .95))
    A = A[0] * (1 - .92 * tf), A[1]
    return merge(A, *F)


TYPES = {'paving': ((0, 120, 255), 1.0), 'brick': ((200, 90, 60), .42), 'stone': ((90, 160, 220), .60), 'roof_sheet': ((90, 90, 110), .85), 'metal': ((40, 40, 40), .55)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; lu = c @ L; rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], 2.2); ch = c.max(2) - c.min(2); of = rd('occlusion_front')[..., 3] / 255.; tn = rd('terrain_near')[..., 3] / 255.; tn = tn * (1 - domes()); glass = np.maximum(rd('windows_mask')[..., 3], rd('lamps_mask')[..., 3]) / 255.
    M = {'stone': al.copy(), 'brick': ndi.gaussian_filter((ndi.median_filter(rb, 7) > 42).astype(float), .8), 'metal': np.maximum(ndi.gaussian_filter(((lu < 74) & (ch < 24)).astype(float), .5), (X > 1518) * (X < 1592) * (Y > 656) * (Y < 787) * of) * (1 - tn)}
    M['roof_sheet'] = np.maximum(ledge(WALL_R[-1][0], 3, 6, 1)[0], ledge(FLAT[0][0], 1, 5, 1)[0]); M['paving'] = tn; o = np.zeros((H, W, 3)); a = np.zeros((H, W))
    for t in ('stone', 'brick', 'roof_sheet', 'metal', 'paving'): m = np.clip(M[t], 0, 1); col, w = TYPES[t]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - glass); o[a <= 0] = 0; return np.dstack([o, a * 255]), {t: int((np.all(o == TYPES[t][0], axis=2) & (a > 0)).sum()) for t in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    save(paint(back(rd)), o / 'snow_cover_back.png'); save(paint(front(rd)), o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); print(n)
