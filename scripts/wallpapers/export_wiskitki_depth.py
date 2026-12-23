#!/usr/bin/env python3
"""Wiskitki DEPTH: coverage masks for three physical planes, registered to frozen BASE V5.

back  - town houses, distant tree line, rear churchyard fence, churchyard ground
main  - the church and the free-standing belfry with its bell
front - street fence with posts, gate, lamp, benches and the paved square
A plane mask is the visible coverage of that plane, not a material class. Back and main continue under
partially covering bars, so max(back, main, front) equals the BASE alpha.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from repair_grodzisk_base_v5 import poly
from export_wiskitki_base_layers import ground_far, paving_objects, L

H, W = 941, 1672
# cap left, apex x, apex y, cap right, body left, body right, foot right (near face), all native px
POSTS = [(141.2, 164, 749.4, 182.8, 144.6, 179, 167), (341.2, 365, 751.4, 380.4, 344, 378, 367), (572.8, 591, 749.4, 610.2, 575.4, 607.4, 599),
         (771.8, 790, 749, 808.4, 775, 806, 801), (919.2, 938, 748.8, 956.4, 922, 953.4, 948), (1043, 1061.6, 749, 1079.4, 1046, 1078, 1075),
         (1164.8, 1182, 749.2, 1199.6, 1167.6, 1196.4, 1196), (1353.2, 1370.6, 749, 1388.8, 1357.4, 1385.6, 1386), (1554.8, 1570, 749.4, 1588.6, 1557.4, 1586.6, 1587)]
COPE = [(166, 824.6), (340, 826), (367, 826), (574, 827), (600, 827.4), (770, 828.6), (800, 829.6), (920, 830.4), (948, 830), (1045, 830.2), (1196, 831.6), (1357, 832.8), (1385, 833.4), (1555, 835), (1587, 835.4), (1672, 836)]
BAYS = [(176, 344), (376, 576), (605, 776), (802, 923), (950, 1047), (1074, 1169), (1194, 1358), (1383, 1558), (1584, 1672)]
BENCHES = [[(382, 809), (481.6, 810), (481, 831), (480, 846), (467, 846), (466, 833), (397, 833), (396, 846), (380, 847), (381, 832)],
           [(764, 812), (855, 812.6), (855, 832), (853, 850), (844, 850), (843, 835), (775, 835), (774, 850), (760, 852), (760, 830)],
           [(1330, 816.6), (1418, 817), (1418.4, 840), (1417, 859), (1413, 859), (1412, 840), (1335, 840), (1334, 859), (1330, 859), (1330, 840)]]
LAMP = [(679, 872.6), (679, 866), (684.4, 856), (686, 812), (689.4, 795), (690, 764), (674, 760), (674, 574), (714, 574), (714, 760), (699, 764), (699, 795), (702, 812), (704, 858), (707.8, 866), (707.8, 872.6)]


def bars(rgb):
    lu = rgb.astype(float) @ L; m = np.zeros((H, W)); y0, y1 = 764, 847
    vert = ndi.grey_closing(lu, (1, 7)) - lu; hor = ndi.grey_closing(lu, (7, 1)) - lu
    n = 0
    for i, (a, b) in enumerate(BAYS):
        gate = i == 5; bot = 847 if gate else 838
        col = np.median(vert[786:816, a:b], 0)
        if gate: col = np.maximum(col, np.median(vert[818:844, a:b], 0))
        ok = ndi.maximum_filter1d((col > 11) & (col >= ndi.maximum_filter1d(col, 5)), 3); n += int(((col > 11) & (col >= ndi.maximum_filter1d(col, 5))).sum())
        c = np.clip(vert[y0:bot, a:b] / 38, 0, 1) * ok
        rows = np.zeros(bot - y0, bool)
        for r0, r1 in ((772, 784), (816, 832)) + (((833, 847),) if gate else ()):
            rows[r0 - y0:r1 - y0] = True
        c = np.maximum(c, np.clip(hor[y0:bot, a:b] / 38, 0, 1) * rows[:, None])
        if gate:
            # wrought gate in front of the dark door: lower contrast, same bar rhythm; solid stiles and rails
            d = slice(1093 - a, 1158 - a)
            fig = np.zeros_like(c); Y = np.arange(y0, bot)
            for x in (1093.4, 1100.4, 1107.4, 1114.4, 1130.4, 1137.4, 1144.4, 1151.4):
                fig[(Y >= 766) & (Y < 820)] = np.maximum(fig[(Y >= 766) & (Y < 820)], np.clip(1.5 - np.abs(np.arange(a, b) + .5 - x), 0, 1))
            c[:, d] = np.maximum(c[:, d], fig[:, d] * .85)
            for ya, yb in ((774, 777), (781, 784), (843.4, 847)): c[(Y >= ya) & (Y < yb)] = 1
            for xa, xb in ((1074, 1079), (1119, 1124), (1165, 1169)): c[Y >= 768, xa - a:xb - a] = 1
        m[y0:bot, a:b] = np.maximum(m[y0:bot, a:b], c)
    return m, n


def masks(base, near):
    a = base[..., 3] / 255.; yy, xx = np.mgrid[0:H, 0:W]; rgb = base[..., :3]
    solid = np.zeros((H, W))
    for l, px, py, r, bl, br, fr in POSTS:
        solid = np.maximum(solid, poly((H, W), [(l, 760.4), (l, 758), (px, py), (r, 758), (r, 760.4), (br, 762), (br, 829), (fr, 833), (fr, 858), (bl - 2, 858), (bl - 2, 838), (bl, 834), (bl, 762)]))
    solid = np.maximum(solid, poly((H, W), [(x, y - 1) for x, y in COPE] + [(1672, 858), (166, 858)]) * ~((xx >= 1075) & (xx < 1168)))
    for b in BENCHES: solid = np.maximum(solid, poly((H, W), b))
    lamp = np.maximum(poly((H, W), LAMP), paving_objects(rgb))
    rail, n = bars(rgb)
    front = np.maximum(np.maximum(np.maximum(solid, lamp), rail), near[..., 3] > 0)
    # against open sky the matte itself already is the coverage of these objects
    open_sky = a < 1; front = np.where(open_sky & (front > .15) & (yy < 772), 1, front) * a
    ground = ground_far(rgb, a > 0)
    ground = ndi.binary_closing(ground, iterations=3) & (yy > 766)
    church = (xx >= 796) & (xx < np.where(yy < 690, 1526, 1519)); belfry = (xx >= 360) & (xx < 517.5) & (yy > 300)
    body = (church | belfry) & ~ground
    # facades end at the lawn; everything lower that is not fence is ground
    main = np.where(body & (front < a), a, 0); back = np.where(~body & (front < a), a, 0)
    return {'occlusion_back': back, 'occlusion_main': main, 'occlusion_front': front}, n


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path)
    a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    base = np.array(Image.open(a.scene / 'base_reference.png')); near = np.array(Image.open(a.scene / 'terrain_near.png'))
    ms, n = masks(base, near); q = {k: (m * 255).round().astype(np.uint8) for k, m in ms.items()}
    for k, m in q.items():
        im = np.zeros((H, W, 4), np.uint8); im[m > 0, :3] = 255; im[..., 3] = m; Image.fromarray(im).save(o / f'{k}.png', optimize=True)
    err = np.abs(np.maximum.reduce(list(q.values())).astype(int) - base[..., 3])
    print(json.dumps({'union_vs_base_alpha_max_error': int(err.max()), 'bars_found': n, **{k: int((m > 0).sum()) for k, m in q.items()}}))
