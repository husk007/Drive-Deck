#!/usr/bin/env python3
"""Poznan Town Hall BASE V2 layers and DEPTH V1 masks from repair_poznan_base_v2.py output.

terrain_far (market tenements on both sides) -> architecture (town hall, four street lamps) -> terrain_near (paving)
reproduces base_reference.png exactly. DEPTH planes: back = tenements; main = town hall; front = lamps and paving.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W, K = 941, 1672, 6.5
HALL = [(560, 0), (1110, 0), (1110, 607), (1072, 607), (1068.5, 622), (1066, 628), (1066, 696), (1068.5, 702), (1076.5, 703.5), (1073, 711), (1066.8, 716), (1068.5, 727), (1067, 735), (1067, 800), (1069.5, 806), (1072.2, 808), (1071, 850), (1073.4, 855), (1073.4, 873), (595, 873), (595, 855), (597, 850), (596.6, 808), (599.5, 806), (601.5, 800), (601.5, 735), (600, 727), (601, 716), (597, 711), (593, 703.5), (601, 702), (601, 696), (602.8, 690), (602.8, 628), (600.5, 622), (597, 607), (560, 607)]
FOOT = ([0, 10, 80, 104, 190, 265, 336, 396, 451, 506, 552, 560, 585, 594, 595, 1073, 1074, 1095, 1130, 1182, 1183, 1205, 1206, 1560, 1600, 1671],
        [889.5, 889, 887, 886, 884, 882, 879, 877, 875.5, 873.5, 871, 868, 864, 863.5, 873, 873, 861, 862, 866, 871, 873, 873, 871.5, 871.5, 872.5, 874])
R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
# per lamp: frame origin x, ironwork areas (dark pixels only), solid areas; 6.5x coordinates from y 725
LAMPS = [
    (185, [R(126, 225, 150, 345), R(150, 268, 262, 296), R(258, 268, 286, 345), R(214, 215, 236, 268), R(108, 340, 172, 380), R(238, 340, 298, 380), R(88, 376, 312, 412)], [R(196, 170, 214, 840), R(112, 408, 153, 458), R(250, 408, 290, 452), [(186, 830), (222, 830), (222, 870), (242, 905), (240, 1040), (266, 1068), (266, 1087), (149, 1087), (149, 1068), (172, 1040), (168, 905), (188, 870)]]),
    (524, [R(136, 235, 150, 395), R(144, 200, 232, 300), R(172, 295, 222, 345), R(244, 235, 256, 400), R(98, 382, 184, 446), [(240, 393), (272, 393), (290, 438), (290, 448), (222, 448), (222, 438)]], [R(190, 290, 209, 840), R(117, 445, 170, 497), R(232, 445, 276, 482), [(186, 820), (214, 820), (214, 850), (232, 880), (232, 990), (255, 1018), (255, 1042), (152, 1042), (152, 1018), (176, 990), (176, 880), (184, 850)]]),
    (1230, [R(128, 190, 260, 405), R(102, 400, 288, 462)], [R(183, 215, 203, 800), R(112, 458, 166, 505), R(222, 452, 273, 494), [(176, 780), (210, 780), (212, 845), (228, 855), (228, 965), (248, 990), (248, 1014), (145, 1014), (145, 990), (164, 965), (164, 855), (176, 845)]]),
    (1547, [R(142, 40, 258, 175), R(112, 160, 136, 270), R(78, 262, 322, 338), R(262, 195, 292, 260)], [R(190, 100, 214, 800), R(84, 330, 160, 390), R(236, 322, 310, 390), [(182, 790), (220, 790), (222, 850), (247, 868), (247, 1010), (274, 1040), (274, 1066), (138, 1066), (138, 1040), (164, 1010), (164, 868), (184, 850)]])]


def area(polys):
    im = Image.new('L', (W * 4, H * 4)); g = ImageDraw.Draw(im)
    for p in polys: g.polygon([(x * 4, y * 4) for x, y in p], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) > 127


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m = np.array(Image.open(q.master).convert('RGBA')); a = m[..., 3]; lu = m[..., :3] @ np.array([.299, .587, .114])
    lamp = np.zeros((H, W), bool)
    for ox, iron, solid in LAMPS:
        t = lambda ps: area([[(ox + x / K, 725 + y / K) for x, y in p] for p in ps]); lamp |= t(solid) | t(iron) & (lu < 82)
    ground = (np.mgrid[0:H, 0:W][0] + .5 >= np.interp(np.arange(W), *FOOT)[None]) & ~lamp; hall = area([HALL]) & ~ground & ~lamp; back = ~ground & ~hall & ~lamp
    ls = {n: np.where(k[..., None], m, 0) for n, k in (('terrain_far', back), ('architecture', hall | lamp), ('terrain_near', ground))}
    ms = {n: np.where(k, a, 0) for n, k in (('occlusion_back', back), ('occlusion_main', hall), ('occlusion_front', ground | lamp))}
    Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True); im = Image.new('RGBA', (W, H))
    for n, v in ls.items(): Image.fromarray(v).save(q.out / f'{n}.png', optimize=True); im.alpha_composite(Image.fromarray(v))
    for n, v in ms.items(): o = np.zeros((H, W, 4), np.uint8); o[v > 0, :3] = 255; o[..., 3] = v; Image.fromarray(o).save(q.out / f'{n}.png', optimize=True)
    d = np.array(im); d[d[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((d != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(list(ms.values())).astype(int) - a).max()), 'pixels': {n: int((v > 0).sum()) for n, v in ms.items()}}))
