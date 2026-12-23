#!/usr/bin/env python3
"""Warsaw, Palace of Culture SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, trunks_back, BASE main, snow_cover_back, BASE front, trunks_front, ground_winter, snow_cover_front.
The front snow also lies on the boughs of trunks_front and on the shrubs of ground_winter. There is no water in the frame.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_pkin_seasons import lawns
from export_town_surface import Ground, X, Y, clumps, merge, noise, paint, poly, rim
from export_town_trunks import lamps_before

G = Ground(725., 1.7, 1100.)                             # the model of lighting.json
# ledges of the palace in native pixels: (points of the top edge, depth of snow, pixels painted below the edge)
TOWER = [[(1014, 299.8), (1158, 281.8)], [(1063, 256.6), (1122, 246.2)], [(1063, 225.4), (1121, 217)], [(1073, 173.4), (1113, 167)], [(1018, 345), (1158, 330.4)], [(1018, 358), (1158, 345)], [(961, 479), (1028, 475)], [(963, 512), (1028, 507.6)], [(1128, 468), (1201, 462.4)], [(1129, 501), (1201, 496)], [(1209, 498), (1228, 497)], [(1130, 608), (1208, 606)]]
WINGS = [[(847.5, 558.6), (1066, 547.6)], [(1249, 584.6), (1436, 578.6)], [(865, 627.4), (903, 626.6)], [(903.7, 625.8), (938.7, 624.8)], [(947.5, 624), (980.5, 622.6)], [(990, 621.6), (1024.5, 620)], [(1025, 621.6), (1075.5, 619.6)], [(1278, 639.4), (1400, 635.8)], [(1241, 644.4), (1278, 643.6)], [(1400.5, 638.6), (1440, 638)], [(1456, 634), (1483, 633.6)], [(536, 670.4), (605, 668)],
         [(850, 717.6), (1075, 712.2)], [(1140, 721), (1240, 720.4)], [(1241, 716), (1276, 716)], [(1401, 716), (1443, 715.6)], [(1444, 716.6), (1512, 715.6)], [(497, 722), (775, 720.4)]]
SILLS = [[(913.7, 660), (933.7, 659.4)], [(954.2, 659.4), (974.2, 659)], [(996, 658.4), (1016.5, 658)], [(911.5, 705.6), (935.5, 705.2)], [(952, 705), (976, 704.8)], [(993.5, 704.8), (1021, 704.6)]] + \
        [[(x0, y), (x1, y - .4)] for x0, x1, ys in ((1148, 1165.5, (659.4, 687, 715.6)), (1180.5, 1198, (659, 686.4, 715.6)), (1214.5, 1232.5, (658, 686.2, 715.4)), (721, 736, (659.4, 667.8, 687.6, 715.4)), (751, 766, (658.6, 666.8, 686.8, 715.2)), (780, 795.5, (658, 665.8, 686.4, 714.8)), (806, 822, (657.4, 664.8, 685.2, 714.4))) for y in ys]
CITY = [([(0, 615.5), (60, 617.5), (110, 625), (150, 638), (178, 654)], 2.2, 1.2), ([(189, 691.7), (279, 687.6), (315, 687.6), (379, 694.5)], 1.7, .8), ([(394, 660.4), (465, 658.8), (499, 661)], 1.7, .8), ([(1480, 668), (1551, 669)], 1.7, .8)]
# benches: top slab, front face, dark side opening
BENCH = [([(127, 737), (254, 737), (255.5, 739.2), (126, 739.2)], [(126, 736), (256, 736), (256, 758), (126, 758)]), ([(885, 731.2), (979, 731.2), (979.5, 733), (884.5, 733)], [(884, 730), (980, 730), (980, 747), (884, 747)]), ([(1193, 732.4), (1240.5, 732.4), (1241, 734), (1192.5, 734)], [(1192, 731), (1242, 731), (1242, 748.5), (1192, 748.5)])]
PATHS = [([(520, 941), (600, 860), (660, 800), (760, 770), (880, 752), (1000, 744), (1180, 741)], .85), ([(790, 941), (735, 850), (745, 790), (850, 760)], .40)]


def bands(c, om):
    """Pale sheet covering the cornices of the wings: almost neutral and bright, unlike the stone."""
    lu = c @ L; rb = ndi.gaussian_filter(c[..., 0] - c[..., 2], .8); m = om * ss(17, 10, rb) * ss(128, 146, ndi.gaussian_filter(lu, .6)) * (Y > 560) * (Y < 645); q = ndi.binary_opening(m > .5, np.ones((2, 9))); lab, _ = ndi.label(q); sz = np.bincount(lab.ravel()); sz[0] = 0; return ndi.gaussian_filter(ndi.binary_dilation(np.isin(lab, np.flatnonzero(sz > 60)), np.ones((3, 3))) * 1., .5) * np.maximum(m, .0) ** .5


def back(rd, scene):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); tb = rd('trunks_back')[..., 3] / 255.; glass = rd('windows_mask')[..., 3] / 255.; lamp = lamps_before(scene, 0); A = np.zeros((H, W)), np.ones((H, W)); one = np.ones((H, W))
    # city: roof edges against the sky; facades and glass stay clean
    r = np.clip(1.25 * ndi.gaussian_filter(rim(np.maximum.reduce([ob, om, of]), 2, 3) * ob * (1 - ndi.grey_dilation(lamp, (3, 5))), .4), 0, 1); A = merge(A, r * .92 * (Y < 720), .93 * one)
    for i, (p, t, u) in enumerate(CITY): a, s = ledge(p, t, u, 1400 + i); A = merge(A, a * ob * .95, s)
    A = A[0] * (1 - .9 * tb), A[1]; A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(tb, 1, 1), .4), 0, 1) * .55 * (1 - om), .93 * one)
    # palace: crests and pinnacles; the spire is too steep to hold more than a trace
    r = np.clip(1.25 * ndi.gaussian_filter(rim(np.maximum(om, of), 3, 1) * om * (1 - ndi.grey_dilation(lamp, (3, 5))), .4), 0, 1) * np.where(Y < 172, .25, .92) * (Y < 712); A = merge(A, r, .95 * one)
    # small crests in front of masonry: their sunlit tops face up
    up = lu - ndi.shift(lu, (2, 0), order=1, mode='nearest'); crest = om * (((Y > np.interp(X, [847, 960, 1036, 1052, 1062], [530, 541, 537, 530, 516])) & (Y < np.interp(X, [847, 1062, 1110], [558, 546, 588])) & (X > 846) & (X < 1064)) | ((X > 1016) & (X < 1160) & (Y > 268) & (Y < np.interp(X, [1016, 1158], [298, 280])))); A = merge(A, crest * ss(12, 34, ndi.gaussian_filter(up, .4)) * .62, .94 * one)
    b = bands(c, om); hp = lu - ndi.gaussian_filter(lu, (2, 6)); A = merge(A, b * .97, .955 + .003 * np.clip(hp, -14, 8) + .018 * noise((H, W), (2, 12), 1431))
    for i, p in enumerate(TOWER + WINGS + SILLS): t = 1.5 if i < len(TOWER) else 1.8 if i < len(TOWER + WINGS) else 1.3; a, s = ledge(p, t, .7, 1440 + i); A = merge(A, a * np.maximum(ndi.grey_dilation(om, (5, 3)), 0) * (1 - glass) * .95, s)
    # steps of the right portico hold snow on the treads
    st = poly([(1277, 713), (1402, 713), (1403, 734), (1277, 734)]) * om; v = ndi.gaussian_filter(lu, (.4, 3)); A = merge(A, st * ss(-4, 6, v - ndi.gaussian_filter1d(v, 2.2, axis=0)) * .72 * (Y > 716), .90 * one)
    strip = om * (Y > 726) * ss(12, 26, ndi.gaussian_filter(c[..., 1] - c[..., 2], .6)); A = merge(A, np.clip(1.4 * ndi.gaussian_filter(strip, .8), 0, 1) * .96, .95 * one)                              # slivers of lawn at the plinth that belong to BASE main
    return A[0] * (1 - of), A[1]


def parts(rd, scene):
    """Front plane: turf, shrub bed, benches, lamps, paving; one owner for each pixel."""
    near = rd('terrain_near'); lamp = lamps_before(scene, 0); col, turf = lawns(near, 'winter', lamp); gr = rd('ground_winter'); tn = near[..., 3] / 255.
    d = np.abs(gr[..., :3] - col[..., :3]).max(2) * (gr[..., 3] > 60) + 99 * ((gr[..., 3] > 60) & (col[..., 3] < 60)); sh = ndi.binary_opening(ndi.binary_closing((d > 7) & (X < 660) & (Y > 742), np.ones((5, 5))), np.ones((4, 31))); lab, _ = ndi.label(sh); sh = lab == np.bincount(lab.ravel())[1:].argmax() + 1; sh[:, :6] = sh[:, 6:7]; shrub = ndi.gaussian_filter(ndi.binary_fill_holes(sh) * 1., .5) * gr[..., 3] / 255.
    bench = np.maximum.reduce([poly(q) for _, q in BENCH]) * tn * (1 - ndi.gaussian_filter(turf * 1., .5)) * (1 - shrub); soil = tn * (X < 660) * (Y > 756) * ss(96, 84, ndi.gaussian_filter(near[..., :3] @ L, 1.2)) * (1 - shrub) * (Y < 906); soil = soil * ndi.binary_opening(soil > .4, np.ones((4, 9))); t = ndi.gaussian_filter(turf * 1., .5) * tn * (1 - shrub) * (1 - bench); return dict(turf=t, shrub=shrub, bench=bench, soil=soil * (1 - t), lamp=lamp, paving=np.clip(tn - t - shrub - bench - soil * (1 - t), 0, 1)), gr, near


def front(rd, scene):
    M, gr, near = parts(rd, scene); lu = near[..., :3] @ L; tn = near[..., 3] / 255.; tf = rd('trunks_front')[..., 3] / 255.; lamp = M['lamp']; A = np.zeros((H, W)), np.ones((H, W)); one = np.ones((H, W))
    rel = G.relief(1500, ((3.2, .055), (1.1, .035), (.42, .020))); prints = ss(-.2, 1., G.field(.5, 1503) + .5 * G.field(1.1, 1504)); walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (1., .8))]); hp = lu - ndi.gaussian_filter(lu, (2.5, 6)); depth = ss(727, 760, Y)
    # frozen blades show in shallow patches of the near lawn only; the kerb stays readable as a soft step
    tuft = ss(.6, 2.2, noise((H, W), (1.5, .55), 1510) + 1.1 * G.field(1.9, 1511)) * ss(770, 850, Y); t2 = ndi.gaussian_filter(M['turf'], 1.2); kerb = 4 * t2 * (1 - t2) * (X > 850) * ss(752, 790, Y); kerb = np.maximum(kerb, ndi.shift(kerb, (1.5, -3), order=1));
    pave = M['paving'] + M['soil']; total = pave + M['turf']; q = M['turf'] / np.maximum(total, .01)          # one cover for the whole square, so no seams between lawn and paving
    A = merge(A, np.clip(total, 0, 1) * (.985 - (1 - q) * walk * (.16 + .34 * prints) - q * .30 * tuft), .925 + .01 * q + .10 * rel * depth - (1 - q) * (walk * (.05 + .10 * prints) - .0035 * np.clip(hp, -14, 8)) - .16 * kerb)
    # shrub block: snow settles on the canopy as one broken cover, the side turned to the viewer keeps bare twigs
    far = ss(872, 772, Y); side = ss(.35, .95, ndi.shift(M['shrub'], (-15, 0), order=1, mode='nearest') + .30 * far); size = ndi.gaussian_filter1d(noise((H, W), (1.1, 2.6), 1512), .8, axis=1); fine = noise((H, W), (.9, .7), 1513); tw = clumps(np.dstack([gr[..., :3], M['shrub'] * 255]), .1, 1.2, 3.2)[0]
    cov = np.clip(.52 + .30 * side + .16 * size + .13 * fine + .22 * tw - .75 * (1 - side), 0, .93); A = A[0] * (1 - M['shrub']), A[1]; A = merge(A, ndi.gaussian_filter(cov, .5) * M['shrub'], .86 + .07 * size.clip(-1.5, 1.5) + .05 * side); A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(M['shrub'], 2, 3), .5), 0, 1) * .8 * (X < 606), .95 * one)
    # benches: a slab of snow on the seat, bare faces
    A = A[0] * (1 - M['bench']), A[1]
    for i, ((q, _), t) in enumerate(zip(BENCH, (4.2, 2.6, 2.2))): p = [((q[0][0] + q[3][0]) / 2, q[0][1] + .6), ((q[1][0] + q[2][0]) / 2, q[1][1] + .6)]; A = merge(A, *ledge(p, t, q[3][1] - q[0][1] + .3, 1520 + i))
    A = A[0] * (1 - np.clip((tf - .5) / .35, 0, 1)), A[1]
    # contact: trees and lamps stand in the snow, blown a little up the foot
    stem = ndi.grey_dilation(ndi.grey_opening(tf, (15, 1)), (1, 3)) * (1 - ndi.grey_opening(tf, (1, 13)))
    for solid, t, k in ((3, 2, .95), (1, 1, .55)): A = merge(A, np.clip(1.3 * ndi.gaussian_filter(rim(tf, t, solid) * (1 - .9 * stem), .4), 0, 1) * k * (Y < 745), .95 * one)
    A = A[0] * (1 - lamp * (1 - M['shrub'])), A[1]                   # shrubs hide the foot of the nearest lamp
    for i, (x0, x1, y, t) in enumerate(((397, 433.5, 548.6, 2.2), (667, 687.5, 635.2, 1.5), (1058.5, 1081.5, 628.2, 1.6), (1248, 1264.5, 653.2, 1.3), (142, 153.6, 650.4, 1.), (482.4, 493.2, 662.2, 1.), (1525.2, 1536.2, 666.2, 1.))): A = merge(A, *ledge([(x0, y), (x1, y)], t, .5, 1530 + i))
    return A


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'curtain_wall': ((160, 160, 200), .20), 'roof_sheet': ((90, 90, 110), .85), 'gilding': ((230, 180, 40), .35), 'metal': ((40, 40, 40), .55), 'concrete': ((150, 150, 150), .80), 'soil': ((120, 70, 40), .90), 'turf': ((60, 170, 60), .55)}


def wet(rd, scene):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); glass = np.maximum(rd('windows_mask')[..., 3] * (om > .5), rd('lamps_mask')[..., 3]) / 255.; M, _, _ = parts(rd, scene)
    M['soil'] = M['soil'] + M['shrub'] * rd('terrain_near')[..., 3] / 255. * (Y > 758); M['turf'] = np.clip(rd('terrain_near')[..., 3] / 255. - M['soil'] - M['bench'] - M['paving'], 0, 1); blue = ndi.gaussian_filter(c[..., 2] - c[..., 0], 2.5); M['curtain_wall'] = ob * ss(4, 12, blue); M['roof_sheet'] = np.minimum(bands(c, om), 1); M['gilding'] = om * (Y < 166); M['stone'] = al.copy(); M['concrete'] = M['bench']; M['metal'] = M['lamp']
    o = np.zeros((H, W, 3)); a = np.zeros((H, W))
    for t in ('stone', 'curtain_wall', 'roof_sheet', 'gilding', 'soil', 'paving', 'turf', 'concrete', 'metal'): m = np.clip(M[t], 0, 1); col, w = TYPES[t]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - glass); o[a <= 0] = 0; return np.dstack([o, a * 255]), {t: int((np.all(o == TYPES[t][0], axis=2) & (a > 0)).sum()) for t in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    save(paint(back(rd, a.scene)), o / 'snow_cover_back.png'); save(paint(front(rd, a.scene)), o / 'snow_cover_front.png'); w, n = wet(rd, a.scene); save(w, o / 'wetness_mask.png'); print(n)
