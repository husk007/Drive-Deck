#!/usr/bin/env python3
"""Katowice Spodek BASE V2 layers and DEPTH V1 masks from repair_spodek_base_v2.py output.

terrain_far (congress centre) -> architecture (arena, terraces, ramps, stairs, street lamps, planters) -> terrain_near (paving)
reproduces base_reference.png exactly.
DEPTH planes: back = congress centre; main = arena; front = three lamps, planters and paving.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

H, W = 941, 1672
# congress centre: everything right of the bowl and above the terrace/ramp outline (pixel edges)
FAR = [(1404, 558), (1408, 561), (1420, 562), (1430, 564.5), (1440, 566.5), (1450, 569), (1450, 573), (1457, 576), (1463, 580), (1465, 582), (1465, 606), (1480, 609), (1500, 613.5), (1520, 617.5), (1550, 623), (1580, 631), (1610, 640), (1640, 648), (1661, 653), (1672, 656), (1672, 400), (1600, 440), (1500, 506), (1440, 540), (1407, 556)]
# foot of the arena on the paving
FOOT = ([0, 48, 66, 108, 108.5, 217, 334, 440, 560, 690, 767, 800, 850, 878, 905, 1000, 1090, 1170, 1250, 1300, 1365, 1365.5, 1400, 1440, 1486, 1486.5, 1540, 1615, 1661, 1661.5, 1672],
        [718, 718, 719, 719, 734, 733.5, 732, 731, 730, 729, 728.5, 731, 736, 736.5, 736, 735, 733.5, 732, 729.5, 728, 725.5, 717, 715, 711, 707, 703, 702.5, 702.5, 701, 699, 698])
LAMPS = [
 # lamp 1: shade, collar arms, pole, foot
 [(161.5, 449), (166, 446), (174, 443.5), (182, 442.7), (194, 442.7), (203, 445), (211, 448.7), (217.5, 453), (215, 455.5), (209, 457.5), (200, 458), (180, 457.5), (177, 455.5), (170, 453.5), (162, 451)],
 [(179, 456), (181.5, 456), (187.5, 470.5), (185, 470.5)], [(188.8, 456), (192, 456), (192, 471), (188.8, 471)], [(198, 456), (200.5, 456), (196, 470.5), (193.5, 470.5)],
 [(186, 470), (195, 470), (195, 494.5), (194.2, 495), (194.2, 696), (195.2, 698), (195.2, 757), (199.2, 757.5), (199.2, 760.7), (181, 760.7), (181, 757.5), (185, 757), (185, 698), (187, 696), (187.8, 495), (187, 494.5), (186, 480)],
 # lamp 2
 [(1074, 505.5), (1077, 503.5), (1082, 501.5), (1088, 500), (1101, 500), (1108, 501.7), (1113, 503.5), (1117, 505), (1117, 507.5), (1113, 509), (1105, 510.7), (1082, 510.7), (1074, 508)],
 [(1081.8, 509), (1084, 509), (1090.5, 524), (1088, 524)], [(1092, 510), (1094, 510), (1094, 524), (1092, 524)], [(1101.5, 509), (1103.3, 509), (1097.5, 524), (1095, 524)],
 [(1089.5, 522.5), (1096.5, 522.5), (1096.2, 694), (1098, 697), (1098, 754), (1102, 754), (1102, 757), (1085, 757), (1085, 754), (1089, 754), (1089, 697), (1089.8, 694)],
 # lamp 3
 [(1536.5, 554.5), (1541, 552.5), (1547, 551), (1559, 551), (1565, 552.7), (1569.5, 555), (1569, 557), (1563, 559), (1543, 559), (1537, 557.7)],
 [(1545, 558), (1547, 558), (1552.5, 567), (1550, 567.5)], [(1558, 558), (1560, 558), (1555.5, 567.5), (1553.5, 567)],
 [(1550, 566.5), (1555, 566.5), (1554.3, 694), (1555.2, 696), (1555.2, 734), (1558.5, 734), (1558.5, 736.2), (1545.5, 736.2), (1545.5, 734), (1549, 734), (1549, 696), (1550, 694)]]
PLANTERS = [[(217, 718.5), (232, 716.8), (268, 714.8), (290, 715), (320, 717), (333.5, 718.7), (334, 753), (331, 758.5), (322, 761.5), (300, 763.3), (260, 763.3), (228, 761.7), (219, 757), (217, 752)],
            [(1398, 713), (1420, 711.8), (1431, 710.8), (1447, 711.8), (1474, 713.7), (1473.5, 739), (1471, 743), (1455, 744.8), (1430, 745), (1403, 743), (1399, 738)],
            [(1593, 708), (1606, 707.3), (1623, 706.7), (1645, 708), (1655, 709.2), (1655.3, 731), (1652, 733.5), (1620, 734), (1600, 732.6), (1596, 731), (1593, 727)]]


def area(polys, q=8, thr=127):
    im = Image.new('L', (W * q, H * q)); g = ImageDraw.Draw(im)
    for p in polys: g.polygon([(x * q, y * q) for x, y in p], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) > thr


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m = np.array(Image.open(q.master).convert('RGBA')); a = m[..., 3]
    front = area(LAMPS) | area(PLANTERS); yy = np.mgrid[0:H, 0:W][0]
    ground = (yy + .5 >= np.interp(np.arange(W) + .5, *FOOT)[None]) & ~front; back = area([FAR]) & ~ground & ~front; hall = ~ground & ~front & ~back
    ls = {n: np.where(k[..., None], m, 0) for n, k in (('terrain_far', back), ('architecture', hall | front), ('terrain_near', ground))}
    ms = {n: np.where(k, a, 0) for n, k in (('occlusion_back', back), ('occlusion_main', hall), ('occlusion_front', ground | front))}
    Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True); im = Image.new('RGBA', (W, H))
    for n, v in ls.items(): Image.fromarray(v).save(q.out / f'{n}.png', optimize=True); im.alpha_composite(Image.fromarray(v))
    for n, v in ms.items(): o = np.zeros((H, W, 4), np.uint8); o[v > 0, :3] = 255; o[..., 3] = v; Image.fromarray(o).save(q.out / f'{n}.png', optimize=True)
    d = np.array(im); d[d[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((d != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(list(ms.values())).astype(int) - a).max()), 'pixels': {n: int((v > 0).sum()) for n, v in ms.items()}}))
