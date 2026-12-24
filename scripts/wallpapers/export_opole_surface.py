#!/usr/bin/env python3
"""Opole town hall SURFACE: wetness_mask, snow_cover_back, snow_cover_front (tools: export_town_surface.py, export_hiellego_surface.py).

Order: BASE back, BASE main, snow_cover_back, BASE front (paving, monument, planters, benches), ground_<season>, snow_cover_front. The arcades and the panes stay dry and free of snow. There is no water in the frame.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import repair_opole_base_v2 as R
from export_hiellego_surface import ledge
from export_mszczonow_trunks import H, W, L, save, ss
from export_opole_light import ARCHES
from export_town_surface import Ground, X, Y, merge, noise, paint, poly, rim

G = Ground(832., 1.7, 1400.)
hood = lambda x: 678.5 - .099 * (x - 558)
# front windows of the lower rows: outer ends of the hoods; then hoods of the low wing, the tower and the side face
HOODS = [[(a, hood(a)), (b, hood(b))] for a, b in ((542, 575), (586.5, 622), (637, 675), (691, 731), (750, 793), (813.5, 859), (1030, 1086), (1114, 1172), (1203, 1268))] + [[(273, 707), (296, 704.5)], [(304.5, 704), (329, 701)], [(339, 700), (365, 697)], [(375, 695.5), (402, 693)], [(451, 689), (509, 682.5)],
         [(1373, 612.5), (1402, 621)], [(1407, 625), (1434, 634)], [(1436, 636), (1460, 643)], [(1463, 645.5), (1484, 653)], [(1494, 657), (1513, 664)], [(1516, 665), (1534, 671.5)], [(1537.5, 673), (1554, 678.5)]]
COURSES = [([(251, 762), (430, 750), (533, 743)], 1.8), ([(541, 742), (1200, 705.5), (1347, 698)], 2.2), ([(1348, 698), (1362, 702.5), (1566, 747)], 1.9), ([(427.5, 343.5), (535, 303), (651.5, 346)], 1.9), ([(428.5, 383), (535, 345), (649.5, 385)], 1.7), ([(479, 227), (517, 209.5), (558, 209.5), (602, 228.5)], 1.6), ([(503, 128.5), (529, 117.5), (556, 117.5), (581, 128.5)], 1.6), ([(441, 578), (534, 561.5)], 1.6)]
FACES = [[(539, 877.5), (712, 882), (806, 878.5), (806, 899), (712, 903), (539, 896)], [(806, 884), (846, 883), (920, 887), (920, 904), (806, 899.5)], [(918.5, 890), (1129, 898.5), (1240, 887.5), (1374, 874.5), (1374, 891.5), (1209, 916), (1129, 924), (918.5, 914)]]
RIMS = [([(539, 877), (712, 881.5), (806, 878)], 3.2), ([(806, 883.5), (846, 882.5), (919, 886.5)], 3.2), ([(918.5, 889.5), (1129, 898), (1240, 887), (1374, 874)], 3.8), ([(845.5, 856), (933, 858), (1045.5, 854.5)], 3.), ([(856, 773.5), (933, 771.5), (1038, 776)], 2.6), ([(581, 877), (677, 880)], 2.6), ([(1264, 880.5), (1339, 877.5)], 2.6), ([(873, 640), (873.1, 640)], .1)]
PATHS = [([(1040, 941), (500, 905), (0, 872)], 1.2), ([(1672, 905), (1420, 900), (1130, 938)], 1.0), ([(300, 868), (420, 900), (640, 941)], .9)]
PLINTH = [q for q in R.PLINTH]


def roofs(c, ob):
    g = lambda v: ndi.gaussian_filter(v, .8); lu = g(c @ L); tile = (g(c[..., 0] - c[..., 2]) > 48) & (lu < 138) & (g(c[..., 0] - c[..., 1]) > 38) & (Y < 672); tile = ndi.binary_opening(ndi.binary_closing(tile & (ob > .5), np.ones((3, 5))), np.ones((3, 4))); sheet = (X > 1636) & (Y < 652) & (g(c[..., 2] - c[..., 0]) > 2) & (lu < 130) & (ob > .5); return ndi.gaussian_filter(tile * 1., .5) * ob, ndi.gaussian_filter(ndi.binary_opening(sheet, np.ones((3, 3))) * 1., .5) * ob


def sills(per):
    out = []
    for k, w in per.items():
        x0, y0, x1, y1 = w['bbox_xyxy']
        if abs(y1 - np.interp(x0, [251, 430, 533, 541, 1200, 1347, 1362, 1566], [762, 750, 743, 742, 705.5, 698, 702.5, 747])) < 13: continue      # these windows stand on the string course
        if k.startswith('side'): out.append(([(x0 + .5, y1 + .5), (x0 + 6 + (1545 - x0) * .045, y1 + .5 + .42 * (6 + (1545 - x0) * .045))], 1.6))
        elif k.startswith('arcade') or x1 - x0 < 8: continue
        else: s = .115 if k.startswith('hall') else .0; out.append(([(x0 - 2.5, y1 + .2 + s * 2), (x1 + 2, y1 + .2 - s * (x1 - x0))], 1.9 if x1 - x0 > 20 else 1.6))
    return out


def dry_area(): return np.maximum.reduce([poly(p) for p in ARCHES])


def back(rd, per):
    base = rd('base_reference'); c = base[..., :3]; lu = c @ L; ob, om, of = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main', 'front')); glass = rd('windows_mask')[..., 3] / 255.; one = np.ones((H, W)); A = np.zeros((H, W)), one; solid = np.maximum(ob, om); hp = lu - ndi.gaussian_filter(lu, (3, 3)); wind = noise((H, W), (10, 20), 8601) + .5 * noise((H, W), (4, 7), 8602)
    for m, k in zip(roofs(c, ob), (.8, .6)): A = merge(A, m * np.clip(.95 - .16 * ss(-5, -18, hp) - .30 * ss(1.0, 2.3, wind), 0, 1), .94 + .003 * np.clip(hp, -18, 8) + .018 * wind)
    A = merge(A, np.clip(1.25 * ndi.gaussian_filter(rim(ob, 3, 2), .4), 0, 1) * ob * (Y < 760) * .93, .97 * one)
    r = ndi.grey_opening(rim(om, 3, 1), (1, 3)) * (Y > 112) * ~((Y < 124) & (abs(X - 543) > 26)); A = merge(A, np.clip(1.3 * ndi.gaussian_filter(r, .4), 0, 1) * om * (Y < 640) * .95, .97 * one)
    # merlons in front of the wall behind them: dark sheet-metal caps, found as thin dark lines with a lit wall under them
    cap = ndi.gaussian_filter(np.clip((ndi.shift(lu, (-3, 0), order=1) - lu - 34) / 26, 0, 1), .5) * om * (((X > 424) & (X < 655) & (Y > 266) & (Y < 316)) | ((X > 476) & (X < 604) & (Y > 178) & (Y < 206))); cap *= 1 - np.maximum.reduce([np.clip((1 - np.hypot((X + .5 - x) / 14, (Y + .5 - y) / 15)) * 14 + .5, 0, 1) for x, y in ((499.6, 261.5), (576.6, 262.6))]) * (Y < 276.5); A = merge(A, np.clip(1.5 * np.maximum(cap, np.roll(cap, -1, 0)), 0, 1) * .92, .98 * one); n = 0
    lip = ndi.grey_dilation(solid, (5, 1))
    for p, t in [(h, 2.4 if h[0][0] > 700 and h[0][0] < 1300 else 1.9) for h in HOODS] + COURSES + sills(per): n += 1; a, s = ledge(p, t, .5, 8610 + n); A = merge(A, a * lip * .95, s)
    return A[0] * (1 - np.minimum(1.5 * glass, 1)) * (1 - of) * (1 - dry_area()), A[1]


def flat(rd):
    near = rd('terrain_near')[..., 3] / 255.; foot = np.interp(X, *R.FOOT); st = np.maximum.reduce([poly(p) for p in R.FURN + [PLINTH]]); furn = near * np.maximum(st, (Y < foot - 1) * 1.); low = np.maximum.reduce([poly(p) for p in FACES]); d = R.build()[2]
    lu = rd('base_reference')[..., :3] @ L; box = np.zeros((H, W)); box[866:906, 576:698] = 1; box[858:904, 722:751] = 1; box[862:913, 1208:1242] = 1; box[850:908, 1258:1342] = 1; iron = box * ndi.gaussian_filter((lu < 74) * 1., .5) * ((X < 700) | (X > 1256)) + poly([(723, 859), (749, 859), (749, 902), (723, 902)]) + poly([(1209.5, 863), (1240, 863), (1239, 912), (1210.5, 912)]); return near, foot, np.clip(furn, 0, 1), low * near, np.clip(iron, 0, 1) * near, d['bed'], d['statue']


def front(rd):
    near, foot, furn, low, iron, bed, st = flat(rd); lu = rd('base_reference')[..., :3] @ L; hp = lu - ndi.gaussian_filter(lu, (2.0, 7)); depth = ss(862, 905, Y); rel = G.relief(8700, ((3.6, .055), (1.4, .035), (.6, .020))); A = np.zeros((H, W)), np.ones((H, W)); gw = rd('ground_winter'); tuft = gw[..., 3] / 255.
    walk = np.maximum.reduce([G.track(p, h) * k for (p, h), k in zip(PATHS, (.8, .65, .6))]); prints = ss(-.2, 1., G.field(.7, 8703) + .5 * G.field(1.4, 8704)); thin = ss(.7, 2.1, G.field(5., 8705) + .7 * G.field(1.7, 8706)); joint = ss(-3, -15, hp) * depth; stop = np.maximum.reduce([furn, low, iron]); walk = walk * (1 - ss(.02, .5, ndi.gaussian_filter(np.maximum(stop, bed), 5)))
    cover = .975 - walk * (.16 + .40 * prints) - thin * (.20 + .32 * joint) - .10 * joint; edge = ss(-.5, 3, Y - foot + 1.0 * noise((H, W), (1, 9), 8707)); g = near * (1 - np.clip(1.15 * stop, 0, 1)) * (.66 + .34 * edge); A = merge(A, g * cover.clip(0, 1), .925 + .10 * rel * depth - walk * (.05 + .10 * prints) + .004 * np.clip(hp, -16, 8) - .03 * thin)
    b = np.maximum(bed, tuft); tips = ss(.35, 1.5, noise((H, W), (1.0, 1.3), 8708) + .3 * noise((H, W), (2, 6), 8709)); A = A[0] * (1 - b), A[1]; A = merge(A, b * (1 - np.clip(iron, 0, 1)) * (.94 - .62 * tips), .95 + .035 * noise((H, W), (1.2, 3), 8710))
    shape = near * np.maximum(st, np.maximum(furn, iron)); smooth = ndi.gaussian_filter(shape, .8); r = ndi.grey_opening(rim(ss(.35, .65, smooth), 3, 1), (1, 4)) * (Y < foot + 16); A = merge(A, np.clip(1.1 * ndi.gaussian_filter(r, (.5, .9)), 0, 1) * ss(.2, .6, smooth) * .92, .97 * np.ones((H, W)))
    # snow held by the back of the horse, the cloak and the arms: lit upper sides of the bronze
    up = np.zeros((H, W)); up[2:] = lu[:-2]; hold = st * ss(8, 26, lu - up) * (Y < 716) * ss(-1.0, .3, noise((H, W), (2, 3), 8711)); A = merge(A, .55 * ndi.gaussian_filter(hold, .5), .95 * np.ones((H, W)))
    for i, (p, t) in enumerate(RIMS[:-1]): a, s = ledge(p, t, .7, 8720 + i); A = merge(A, a * ndi.grey_dilation(near, (5, 1)) * (1 - np.clip(iron, 0, 1) * (t > 3)) * .96, s)
    return A


TYPES = {'paving': ((0, 120, 255), .85), 'stone': ((90, 160, 220), .60), 'plaster': ((220, 205, 150), .55), 'roof_tile': ((170, 60, 90), .70), 'roof_sheet': ((90, 90, 110), .85), 'metal': ((40, 40, 40), .55), 'soil': ((120, 80, 40), .75)}


def wet(rd):
    base = rd('base_reference'); al = base[..., 3] / 255.; c = base[..., :3]; ob, om = (rd('occlusion_' + p)[..., 3] / 255. for p in ('back', 'main')); near, foot, furn, low, iron, bed, st = flat(rd); tile, sheet = roofs(c, ob); dry = np.maximum(rd('windows_mask')[..., 3] / 255., dry_area() * om); spire = om * (X > 500) * (X < 590) * (Y < 119)
    socle = om * (Y > foot - np.interp(X, [242, 533, 1200, 1372, 1373, 1571], [10, 12, 15, 17, 16, 10])); o, a = np.zeros((H, W, 3)), np.zeros((H, W)); pave = near * (Y >= foot - 1)
    for k, m in [('plaster', np.maximum(om, ob)), ('stone', socle), ('roof_tile', tile), ('roof_sheet', np.maximum(sheet, spire)), ('paving', pave), ('stone', np.maximum(low, furn * near)), ('soil', bed * near), ('metal', np.maximum(iron, st * near))]: m = np.clip(m, 0, 1); col, w = TYPES[k]; o[m > .5] = col; a = a * (1 - m) + w * m
    a *= al * (1 - dry); a[a < .01] = 0; o[a <= 0] = 0; o[(a > 0) & (o.sum(2) == 0)] = TYPES['stone'][0]; return np.dstack([o, a * 255]), {k: int((np.all(o == TYPES[k][0], axis=2) & (a > 0)).sum()) for k in TYPES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, default=Path('assets/wallpapers/scenes/opole-ratusz')); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True); rd = lambda n: np.asarray(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float)
    per = {w['id']: w for w in json.loads((a.scene / 'lighting.json').read_text())['sources']['windows']}; sb, sf = paint(back(rd, per)), paint(front(rd)); save(sb, o / 'snow_cover_back.png'); save(sf, o / 'snow_cover_front.png'); w, n = wet(rd); save(w, o / 'wetness_mask.png'); g = rd('windows_mask')[..., 3] > 127; al = np.maximum(rd('base_reference')[..., 3], rd('ground_winter')[..., 3]); up = ndi.maximum_filter(al, (11, 5))
    print(json.dumps({'types_px': n, 'checks': {'snow_on_window_glass_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 25) & g).sum()), 'wetness_on_glass_px': int(((w[..., 3] > 25) & (rd('windows_mask')[..., 3] > 250)).sum()), 'snow_in_arcades_px': int(((sb[..., 3] > 25) & (dry_area() > .9)).sum()), 'snow_over_5px_above_base_px': int(((np.maximum(sb[..., 3], sf[..., 3]) > 25) & (up == 0)).sum()), 'wetness_outside_base_px': int(((w[..., 3] > 0) & (rd('base_reference')[..., 3] == 0)).sum())}}))
