#!/usr/bin/env python3
"""Zyrardow church BASE V3 layers and DEPTH V1 masks from repair_kosciol_base_v3.py output.

terrain_far (rear yard) -> architecture -> terrain_near (paving and raised beds) reproduces base_reference.png exactly.
DEPTH planes: back = rear yard; main = church, steps, side houses, churchyard fences;
front = square, raised beds, fountain, four lamps, four stone bollards.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W = 941, 1672
# first paving row under walls, fences and church steps, measured on the native master
CONTACT = [(0, 869), (30, 866.5), (60, 863), (80, 861.5), (100, 859), (130, 857), (150, 855.5), (170, 853.2), (190, 852.5), (249, 851.4), (280, 850.6), (300, 848), (322, 844.6),
           (337, 843), (372, 842), (388, 841.6), (458, 841.4), (459, 840), (475, 839.8), (533, 838.4), (547, 837.4), (596, 837.2), (597, 835), (1078, 835), (1079, 837.4), (1127, 838),
           (1141, 838.4), (1200, 839.6), (1216, 841), (1286, 842), (1302, 842.8), (1337, 843.4), (1350, 844.2), (1370, 846), (1390, 848), (1398, 850.6), (1424, 851.4), (1490, 852.8), (1520, 854.6),
           (1550, 858), (1580, 860), (1610, 862.5), (1640, 866), (1671, 869.5)]
OBJECTS = {
    'bollard_left': [(65.5, 872), (76, 869), (80, 866), (88, 866), (95, 870), (102, 872), (102, 874), (98, 878), (98, 889), (96, 892), (96, 904), (97.5, 908), (97, 920), (63.5, 920), (63.5, 906), (67, 904), (67, 880), (65.5, 876)],
    'bollard_right': [(1571, 872), (1579, 869), (1587, 866), (1593, 867), (1600, 870), (1606, 874), (1606, 878), (1605, 905), (1609, 906), (1609, 920.5), (1574.5, 920), (1574.5, 906), (1576, 904), (1575.5, 890), (1573, 888), (1573, 878)],
    'bollard_steps_left': [(592, 841), (596, 839), (596, 836.5), (603, 836.5), (606, 841), (605, 843), (605.5, 861), (594.5, 861), (594.5, 843), (592, 842)],
    'bollard_steps_right': [(1067, 840), (1070, 836), (1077, 835.5), (1082, 840), (1081.5, 842), (1080.5, 861), (1068, 861), (1068, 843)],
    'lamp_left': [(170, 528), (298, 528), (298, 655), (238, 655), (239, 748), (241, 751), (241, 757), (239.5, 760), (239.5, 796), (241, 803), (243, 808), (243, 812), (246, 817), (250, 821.5), (250, 826), (248, 828), (248, 862), (249.5, 866), (250, 870), (252.5, 873), (252.5, 890), (262, 891), (262, 919), (243, 924), (199, 924), (199.5, 894), (203, 891), (209, 891), (209, 873), (213, 872), (213, 866), (214, 862), (214.5, 828), (213, 826), (213, 821.5), (217, 820), (220, 814), (220.5, 804), (224, 800), (226, 796), (226, 757), (223, 755), (226.5, 750), (227.5, 700), (227.5, 655), (170, 655)],
    'lamp_right': [(1372, 528), (1502, 528), (1502, 655), (1445, 655), (1446, 748), (1449, 751), (1449, 757), (1447.5, 760), (1447.5, 796), (1451, 801), (1453, 808), (1454, 818), (1460, 822), (1460, 826), (1458, 828), (1458, 864), (1460, 868), (1463.5, 873), (1463.5, 891), (1473.5, 892.5), (1474, 924), (1429, 924), (1411.5, 919.5), (1411.5, 891), (1420.5, 890), (1420.5, 873), (1423, 868), (1425, 862), (1425, 828), (1422.5, 826), (1422.5, 822), (1425, 819), (1429, 811), (1429, 806), (1433, 799), (1434, 757), (1432, 755), (1434, 750), (1434.5, 655), (1372, 655)],
    'lamp_steps_left': [(462, 670), (530, 670), (530, 728), (499, 728), (499.5, 800), (500, 812), (501, 828), (503, 832), (503, 848), (504, 852), (505, 857), (508, 858), (508, 870), (502, 872.5), (482, 872), (482, 858), (485, 857.5), (485, 853), (487, 850), (486.5, 848), (486.5, 832), (488, 829), (488, 822), (489, 812), (490, 808), (491.5, 800), (491.5, 728), (462, 728)],
    'lamp_steps_right': [(1140, 670), (1212, 670), (1212, 728), (1180, 728), (1181, 800), (1183, 812), (1184, 825), (1185.5, 831), (1185.5, 848), (1186.5, 852), (1187, 857), (1190.5, 858), (1190.5, 871.5), (1165, 872), (1165, 858), (1168, 857), (1168, 852), (1169, 848), (1169, 831), (1170.5, 825), (1171, 808), (1173.5, 800), (1173.5, 728), (1140, 728)],
    'fountain': [(593.5, 902), (605, 898), (614, 897), (617, 895), (617, 880), (615, 877), (615, 871.5), (620, 868.5), (640, 866.8), (670, 864), (700, 862), (740, 861), (801, 861), (803, 858), (804, 850), (804, 845), (801, 841), (800.5, 838), (803, 836), (791, 835.5), (780, 832), (772, 827), (769, 820), (766, 813), (763, 811), (759, 809.5), (761, 807), (766, 805), (818, 803.5), (818, 796), (820, 793), (820, 788), (823, 782), (823.5, 774), (821, 770), (821, 768), (815, 767.5), (806, 763), (803, 760), (799, 757), (800, 753), (804, 751.5), (827, 751), (828, 746), (831, 740), (831, 732), (828, 730), (828, 727.5), (832, 726), (832, 714), (830, 710), (833, 705), (835, 698), (834, 693), (837, 691.5), (839, 695), (840, 700), (843, 706), (844, 711), (842, 715), (840.5, 726), (846, 728), (845, 731), (841.5, 733), (842, 740), (845, 745), (845.5, 751), (869, 751.5), (873, 755), (873.5, 757), (870, 759.5), (865, 763), (858, 767), (851, 768.5), (851, 772), (849.5, 777), (850, 785), (853, 791), (854, 799), (855.5, 804), (909, 805), (914, 809), (913, 810.5), (908, 812), (908, 817), (907, 822), (904, 828), (893, 832), (880, 835), (870, 836.5), (872, 838), (871, 842), (868, 846), (868, 855), (870, 860.5), (875, 861), (930, 861.5), (960, 863), (990, 864.5), (1030, 866), (1050, 869), (1059.5, 871.5), (1059, 875), (1057, 879), (1057, 893), (1068, 894), (1078, 899), (1080.5, 901), (1080.5, 913), (1060, 917), (1040, 919.5), (1000, 923), (940, 925.5), (840, 927), (740, 926.4), (700, 925), (660, 922), (630, 920.4), (610, 916.5), (593, 913)]}


def poly(pts, s=4):
    im = Image.new('L', (W * s, H * s)); ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in pts], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) >= 128


def split(fg, yd):
    yy = np.mgrid[0:H, 0:W][0]; cy = np.floor(np.interp(np.arange(W), *zip(*CONTACT)) + .5).astype(int)
    c = fg[..., :3].astype(int); lu = c.mean(-1); obj = np.zeros((H, W), bool)
    for n, p in OBJECTS.items():  # a 2 px rim keeps its own material only: no brick on lamps, no door or shade on the fountain
        m = poly(p); rim = m & ~ndi.binary_erosion(m, iterations=2) & (fg[..., 3] > 250)
        if n.startswith('lamp'): m &= ~(rim & (c[..., 0] > c[..., 2] + 22) & (yy < 850))
        if n == 'fountain': m &= ~(rim & (lu < 95) & (yy < 804))
        obj |= m
    near = (yy >= cy[None]) & ~obj & (fg[..., 3] == 255)
    arch = fg.copy(); arch[near] = 0
    for x in range(W):  # hidden bleed under the paving edge
        r = cy[x]
        if arch[r - 1, x, 3] == 255:
            m = near[r:r + 3, x]; arch[r:r + 3, x][m] = arch[r - 1, x]
    nr = np.zeros_like(fg); nr[near] = fg[near]
    far = yd.copy(); far[~(ndi.binary_dilation(fg[..., 3] < 255, iterations=4) & (yy < 842))] = 0; far[far[..., 3] == 0] = 0
    return {'terrain_far': far, 'architecture': arch, 'terrain_near': nr}, obj, near


def compose(ls):
    im = Image.new('RGBA', (W, H))
    for n in ('terrain_far', 'architecture', 'terrain_near'): im.alpha_composite(Image.fromarray(ls[n]))
    a = np.array(im); a[a[..., 3] == 0] = 0; return a


def planes(fg, yd, ref, obj, near):
    f = fg[..., 3]; a = ref[..., 3]
    front = np.where(near | obj, f, 0); main = np.where(near | obj, 0, f); back = np.where(f < 255, yd[..., 3], 0)
    lack = np.maximum.reduce([front, main, back]) < a
    back = np.where(lack & (back > 0), a, back)
    return {'occlusion_back': back, 'occlusion_main': main, 'occlusion_front': front}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--work', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True)
    fg, yd, ref = (np.array(Image.open(q.work / f'{n}.png')) for n in ('foreground', 'yard', 'master'))
    ls, obj, near = split(fg, yd); ms = planes(fg, yd, ref, obj, near)
    Image.fromarray(ref).save(q.out / 'base_reference.png', optimize=True)
    for n, v in ls.items(): Image.fromarray(v).save(q.out / f'{n}.png', optimize=True)
    for n, m in ms.items():
        im = np.zeros((H, W, 4), np.uint8); im[m > 0, :3] = 255; im[..., 3] = m; Image.fromarray(im).save(q.out / f'{n}.png', optimize=True)
    print(json.dumps({'recompose_diff_pixels': int((compose(ls) != ref).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(list(ms.values())).astype(int) - ref[..., 3]).max()),
                      'pixels': {**{n: int((v[..., 3] > 0).sum()) for n, v in ls.items()}, **{n: int((m > 0).sum()) for n, m in ms.items()}}}))
