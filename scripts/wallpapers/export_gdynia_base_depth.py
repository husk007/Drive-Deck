#!/usr/bin/env python3
"""Gdynia Dar Pomorza BASE V2 layers and DEPTH V1 masks from repair_gdynia_base_v2.py output.

terrain_far (harbour buildings, tower, quay) -> architecture (ship with masts and rigging) -> terrain_near (water)
reproduces base_reference.png exactly.
DEPTH planes: back = buildings and quay; main = ship; front = water.
Coordinates are in the unmirrored master, like the repair script; masks are mirrored at the end.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import repair_gdynia_base_v2 as R

H, W = R.H, R.W
WATER = 827      # first water row
HULL = [(143, 699), (200, 703), (292, 708), (330, 708), (550, 710), (558, 732), (800, 732), (960, 730), (1112, 726), (1127, 703), (1200, 699), (1290, 688), (1330, 684), (1352, 681), (1400, 673), (1452, 657), (1480, 650), (1490, 664), (1478, 672), (1478, 690), (1441, 699),
        (1437, 706), (1420, 724), (1400, 741), (1385, 752), (1370, 767), (1364, 773), (1354, 792), (1344, 812), (1341, 827), (217, 827), (221, 803), (218, 795), (200, 784), (165, 759), (146, 736), (142, 719)]
GEAR = [[(148, 701), (151, 686), (159, 679), (166, 680), (174, 691), (175, 686), (186, 685), (188, 704)], [(200, 704), (206, 689), (216, 680), (240, 680), (255, 685), (257, 707)], [(257, 707), (257, 697), (266, 697), (268, 687), (292, 687), (292, 709)],
        [(155.5, 667.5), (161, 664.6), (404, 664.4), (404, 671.2), (161, 670.8)], [(405.6, 640), (416.9, 640), (418.5, 686), (406.5, 686)], [(741.5, 640), (754.8, 640), (760.5, 750), (744, 750)], [(1119, 640), (1131.8, 640), (1136.5, 723), (1124, 723)],
        [(328, 686), (333, 672), (345, 665), (352, 668), (356, 684), (417, 684), (419, 670), (426, 666), (434, 671), (442, 685), (431, 710), (431, 713), (340, 713)], [(554, 698), (560, 685), (572, 672), (580, 671), (584, 694), (650, 694), (655, 680), (661, 670), (669, 677), (683, 697), (677, 722), (664, 736), (560, 736), (555, 712)],
        [(612.5, 640), (636.5, 640), (636.5, 664), (633.5, 668), (633.5, 697), (614.5, 697), (614.5, 668), (612.5, 664)], [(995, 640), (1022, 640), (1023, 655), (1013, 668), (1012, 730), (998, 730), (1000, 668), (995, 655)],
        [(457, 711), (457, 698), (471, 698), (471, 711)], [(520, 712), (520, 701), (546, 701), (546, 712)], [(796, 736), (796, 712), (803, 708), (905, 708), (905, 736)], [(800, 736), (800.5, 694), (805, 691), (811, 695), (811.5, 736)], [(892.5, 712), (892.5, 694), (903.5, 694), (903.5, 712)],
        [(932, 736), (932, 693), (974, 692), (974, 736)], [(972, 736), (976, 716), (1045, 712), (1050, 699), (1118, 699), (1130, 704), (1130, 736)], [(1472, 676), (1476.5, 676), (1487.5, 702), (1483, 706)]]
CORRIDORS = [[(337, 634), (436, 634), (454, 712), (316, 712)], [(283, 638), (324, 638), (304, 712), (266, 702)], [(677, 640), (779, 640), (802, 750), (668, 750)], [(591, 634), (666, 634), (642, 702), (578, 702)], [(1061, 634), (1153, 634), (1168, 716), (1038, 732)], [(994, 634), (1057, 634), (1046, 736), (974, 736)],
             [(1355, 776), (1410, 722), (1478, 698), (1490, 694), (1490, 706), (1368, 782)]]
STAYS = [[(560, 620.5), (652, 696)], [(945, 628), (1048, 704)], [(985, 628), (1048, 702)], [(1252, 615), (1327, 687)], [(1364, 565), (1460, 656)], [(1381, 455), (1444, 501)], [(1364, 499), (1444, 555)], [(1404, 438), (1436, 469)], [(212, 572), (186, 616), (162, 664)], [(229, 566), (205, 614)], [(1290, 650), (1352, 682)]]


def plan(m):
    """m: unmirrored RGBA master. Returns boolean back, ship, water."""
    a = m[..., 3]; L = m[..., :3].astype(float) @ R.LUM; town = R.polys([R.SKYLINE]); body = R.polys([HULL] + GEAR + R.VENTS + [R.SPRIT]) > .5
    body |= (R.XX + .5 - 897.5) ** 2 + (R.YY + .5 - 686.5) ** 2 < 9.8 ** 2; body |= (R.polys([R.NET]) > .5)
    strips = R.cover(lambda g: [g.line([(x * R.Q, y * R.Q) for x, y in p], fill=255, width=round(5 * R.Q)) for p in STAYS]) > .5
    thin = (ndi.grey_closing(L, size=(5, 5)) - L > 24) & (L < 145); body |= thin & (strips | (R.polys(CORRIDORS) > .5)) & (town > .5)
    spar = R.polys(R.MASTS) > .02; aerial = R.cover(R.antenna) > .02; rope = R.lines(R.rig()) > .3
    ship = (a > 0) & np.where(town > .02, body | spar | rope & (R.YY < 650) & (R.YY > 600) & (L < 120) & (R.XX < 1290), ~aerial | rope); water = R.YY >= WATER; ship &= ~water
    return (a > 0) & ~ship & ~water, ship, water & (a > 0)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m = np.array(Image.open(q.master).convert('RGBA')); a = m[..., 3]
    back, ship, water = (v[:, ::-1] for v in plan(m[:, ::-1]))
    ls = {n: np.where(k[..., None], m, 0) for n, k in (('terrain_far', back), ('architecture', ship), ('terrain_near', water))}
    ms = {n: np.where(k, a, 0) for n, k in (('occlusion_back', back), ('occlusion_main', ship), ('occlusion_front', water))}
    Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True); im = Image.new('RGBA', (W, H))
    for n, v in ls.items(): Image.fromarray(v).save(q.out / f'{n}.png', optimize=True); im.alpha_composite(Image.fromarray(v))
    for n, v in ms.items(): o = np.zeros((H, W, 4), np.uint8); o[v > 0, :3] = 255; o[..., 3] = v; Image.fromarray(o).save(q.out / f'{n}.png', optimize=True)
    d = np.array(im); d[d[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((d != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(list(ms.values())).astype(int) - a).max()), 'pixels': {n: int((v > 0).sum()) for n, v in ms.items()}}))
