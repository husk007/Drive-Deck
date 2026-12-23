#!/usr/bin/env python3
"""Wroclaw Old Town Hall BASE V2 layers and DEPTH V1 masks from repair_wroclaw_base_v2.py output.

terrain_far (market tenements on both sides) -> architecture (town hall, four street lamps) -> terrain_near (paving)
reproduces base_reference.png exactly. DEPTH planes: back = tenements; main = town hall; front = lamps and paving.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W = 941, 1672
HALL = [(274, 0), (1410, 0), (1410, 543), (1404, 546), (1403.5, 568), (1407, 572), (1409, 578), (1405, 584), (1405, 592), (1406.5, 596), (1404.5, 600), (1404, 628), (1406.5, 636), (1405, 640), (1405.5, 664), (1409.5, 669), (1406, 674), (1406, 690),
        (1412.5, 703), (1408, 708), (1409.5, 728), (1409, 752), (1412, 755), (1409, 760), (1410, 782), (1410, 830), (1415, 832), (1415.5, 860), (232, 860), (232, 838), (235, 832), (237, 815), (239, 795), (240, 775), (243, 765), (243, 700), (241, 690), (242, 660), (240, 647), (231, 643.5), (236, 641), (239, 636.5), (250, 625), (262, 610), (276, 594.5), (274, 590)]
# foot of the buildings, steps included
FOOT = ([0, 80, 230, 232, 243, 300, 372, 440, 484, 486, 565, 567, 600, 669, 678, 700, 770, 824, 900, 950, 1040, 1100, 1142, 1144, 1310, 1312, 1330, 1400, 1420.5, 1421, 1550, 1671],
        [835.5, 835.5, 834.5, 838, 838, 838, 839.5, 841.5, 842.5, 844.5, 844.5, 845, 845.5, 848.5, 848.5, 848, 850, 852, 853.5, 852.5, 851.5, 850, 850, 850.5, 850.5, 847.5, 847, 846, 845.5, 836.5, 838, 840])
# lamp outline (y, half width) measured on the lamp by the right corner; axis top and foot, row top and foot of each lamp
LAMP = [(0, 1.5), (4, 1.5), (5, 4), (8, 4.5), (10, 3.5), (13, 6), (16, 8), (17, 14), (20, 13), (22, 11.5), (40, 8), (41, 8), (46, 3), (49, 3), (49.5, 8.5), (52.5, 8.5), (54, 4), (59, 2.5), (102, 2.8), (106, 3.5), (114, 3.5), (120, 5), (124, 5), (128, 3.5), (131, 5), (135, 8), (137, 6.5), (164, 8.5), (168, 9.5), (168, 11), (174, 11)]
LAMPS = [(252, 251.3, 718.5, 842.8), (421, 421, 693, 848), (809.3, 812, 653, 860.5), (1395, 1399.5, 678, 852)]


def area(polys):
    im = Image.new('L', (W * 4, H * 4)); g = ImageDraw.Draw(im)
    for p in polys: g.polygon([(x * 4, y * 4) for x, y in p], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) > 90


def lamp(x0, x1, y0, y1):
    k = (y1 - y0) / 174; f = lambda y, w: (x0 + (x1 - x0) * y / 174 + w * k, y0 + y * k)
    return [f(y, w) for y, w in LAMP] + [f(y, -w) for y, w in LAMP[::-1]]


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m = np.array(Image.open(q.master).convert('RGBA')); a = m[..., 3]; lu = m[..., :3] @ np.array([.299, .587, .114])
    lm = area([lamp(*l) for l in LAMPS]); lm &= ndi.binary_erosion(lm, iterations=2) | (lu < 85); lm |= ndi.binary_dilation(lm) & (lu < 60)      # wall slivers beside the iron are not lamp
    lab, n = ndi.label(lm); lm = (ndi.sum(lm, lab, range(n + 1)) > 300)[lab]
    ground = (np.mgrid[0:H, 0:W][0] + .5 >= np.interp(np.arange(W), *FOOT)[None]) & ~lm; hall = area([HALL]) & ~ground & ~lm; back = ~ground & ~hall & ~lm
    ls = {n: np.where(k[..., None], m, 0) for n, k in (('terrain_far', back), ('architecture', hall | lm), ('terrain_near', ground))}
    ms = {n: np.where(k, a, 0) for n, k in (('occlusion_back', back), ('occlusion_main', hall), ('occlusion_front', ground | lm))}
    Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True); im = Image.new('RGBA', (W, H))
    for n, v in ls.items(): Image.fromarray(v).save(q.out / f'{n}.png', optimize=True); im.alpha_composite(Image.fromarray(v))
    for n, v in ms.items(): o = np.zeros((H, W, 4), np.uint8); o[v > 0, :3] = 255; o[..., 3] = v; Image.fromarray(o).save(q.out / f'{n}.png', optimize=True)
    d = np.array(im); d[d[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((d != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(list(ms.values())).astype(int) - a).max()), 'pixels': {n: int((v > 0).sum()) for n, v in ms.items()}}))
