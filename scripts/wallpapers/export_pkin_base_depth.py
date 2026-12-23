#!/usr/bin/env python3
"""Warsaw PKiN BASE V2 layers and DEPTH V1 masks from repair_pkin_base_v2.py output.

terrain_far (city skyline) -> architecture (palace, lamps) -> terrain_near reproduces base_reference.png exactly.
DEPTH planes: back = skyline; main = palace; front = lawns, bed, paving, benches, seven lamps.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

H, W = 941, 1672
FAR = [[(0, 0), (625, 0), (625, 631), (614, 631.5), (600, 632), (585, 633), (560, 634), (541, 633), (527, 634), (510, 637), (510, 625), (507, 625), (506, 650), (497, 651), (497, 654), (502, 658), (503, 665),
        (500, 669), (492, 671), (492, 674), (494.5, 677), (494.5, 721.5), (489, 722), (489, 750), (0, 750)],
       [(1672, 0), (1500, 0), (1500, 640), (1479, 664), (1479, 678), (1481, 690), (1481, 712), (1484, 716), (1513, 716.5), (1515, 725), (1517, 735.5), (1517, 750), (1672, 750)]]
LAMPS = {
    'x414': [(392, 545), (437, 545), (437, 556), (425, 568), (425, 651), (419, 651), (419, 795), (410, 795), (410, 651), (405, 651), (405, 568), (392, 556)],
    'x677': [(666, 634), (692, 634), (692, 636.5), (684, 642), (680, 646), (680, 762), (674, 762), (675, 646), (671, 641), (666, 636.5)],
    'x1070': [(1057, 628), (1081, 628), (1081, 630), (1074, 637), (1072.5, 641), (1073, 754.5), (1068, 754.5), (1068, 641), (1065, 637), (1057, 630)],
    'x1256': [(1247, 653), (1264, 653), (1264, 655), (1260, 658), (1258, 661), (1259, 749.5), (1255, 749.5), (1254, 661), (1251, 658), (1247, 655)],
    'x147': [(141, 650), (154, 650), (154, 654), (150, 657), (149, 662), (149, 732), (146, 732), (147, 662), (146, 657), (141, 651)],
    'x487': [(482, 662), (493, 662), (493, 664), (490, 667), (489, 669), (489, 736), (486, 736), (486, 668), (482, 664)],
    'x1530': [(1525, 666), (1536, 666), (1536, 668), (1533, 671), (1531, 673), (1531, 735), (1529, 735), (1529, 672), (1525, 668)]}


def poly(pts, s=4):
    im = Image.new('L', (W * s, H * s)); ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in pts], fill=255)
    return np.array(im.resize((W, H), Image.BOX)) >= 128


def split(m, old):
    """old = ground coverage of the field-batch export; its square notches around the lamps are closed."""
    yy = np.mgrid[0:H, 0:W][0]; vis = m[..., 3] > 0
    top = np.where(old.any(0), old.argmax(0), H); smooth = ndi.median_filter(top, 41, mode='nearest')
    top = np.where(top > smooth + 8, smooth, top)
    lamp = np.any([poly(p) for p in LAMPS.values()], 0) & vis
    near = vis & (yy >= top[None]) & ~lamp; far = vis & ~near & ~lamp & (poly(FAR[0]) | poly(FAR[1])); arch = vis & ~near & ~far
    out = {}
    for n, k in (('terrain_far', far), ('architecture', arch), ('terrain_near', near)):
        a = np.zeros_like(m); a[k] = m[k]; out[n] = a
    return out, lamp, near


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('master', 'old-far', 'old-near', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); rd = lambda p: np.array(Image.open(p).convert('RGBA'))
    m = rd(q.master); ls, lamp, near = split(m, (rd(q.old_far)[..., 3] > 0) | (rd(q.old_near)[..., 3] > 0)); a = m[..., 3]
    front = near | lamp; far = ls['terrain_far'][..., 3] > 0
    ms = {'occlusion_back': np.where(far, a, 0), 'occlusion_main': np.where(front | far, 0, a), 'occlusion_front': np.where(front, a, 0)}
    Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True); im = Image.new('RGBA', (W, H))
    for n in ('terrain_far', 'architecture', 'terrain_near'):
        Image.fromarray(ls[n]).save(q.out / f'{n}.png', optimize=True); im.alpha_composite(Image.fromarray(ls[n]))
    for n, v in ms.items():
        o = np.zeros((H, W, 4), np.uint8); o[v > 0, :3] = 255; o[..., 3] = v; Image.fromarray(o).save(q.out / f'{n}.png', optimize=True)
    c = np.array(im); c[c[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((c != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(list(ms.values())).astype(int) - a).max()),
                      'pixels': {**{n: int((v[..., 3] > 0).sum()) for n, v in ls.items()}, **{n: int((v > 0).sum()) for n, v in ms.items()}}}))
