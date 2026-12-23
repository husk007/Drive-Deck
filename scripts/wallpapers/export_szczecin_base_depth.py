#!/usr/bin/env python3
"""Szczecin Waly Chrobrego BASE V2 layers and DEPTH V1 masks from repair_szczecin_base_v2.py output.

terrain_far (museum on the upper street) -> architecture (pavilions, terrace wall, fountain, stairs, light towers)
-> terrain_near (lower square) reproduces base_reference.png exactly. DEPTH: back = museum, main = terraces, front = square.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
import repair_szczecin_base_v2 as R

H, W = R.H, R.W
MUSEUM = [(336, 0), (336, 440), (345.2, 470), (345.2, 591), (347, 593.4), (400, 593.4), (408, 592), (407, 583), (412, 576), (425, 571.5), (425, 545), (418.4, 537), (418.4, 535), (430, 533), (430, 523), (440.6, 522), (441, 509), (508, 509), (509, 525.6), (517.4, 533), (535, 549.4), (534, 559), (560, 554),
          (600, 546.8), (620, 541.6), (650, 538.8), (700, 534.6), (750, 531.6), (755, 530.4), (785, 530.6), (895, 530.6), (930, 531.6), (960, 534.4), (1000, 537.6), (1040, 541), (1062, 543.4), (1075, 546.4), (1100, 550), (1125, 554.6), (1141, 558.6), (1140, 550), (1155, 539), (1156, 531.6), (1164, 526),
          (1166, 509), (1226, 509), (1227, 523), (1242, 523.6), (1243, 532), (1255, 535.6), (1254, 541), (1250, 547), (1250, 572), (1258, 576), (1266, 586), (1264, 592.6), (1300, 593), (1331, 590.6), (1330, 578), (1325.2, 575), (1325.2, 462), (1334, 445), (1334, 0)]
GROUND = [(-2, 836), (19, 836), (19, 861.6), (87, 861.6), (110, 861.6), (300, 860.4), (400, 859.4), (489, 856.6), (489, 854), (512, 854), (559, 855), (559, 857), (592, 858), (640, 862), (700, 865.4), (770, 867), (840, 867.6), (910, 867), (980, 865.4), (1040, 862), (1088, 858), (1121, 857), (1121, 855), (1168, 854), (1184, 854),
          (1184, 856.6), (1270, 859.4), (1400, 861), (1585, 862), (1652.6, 862.8), (1652.6, 836), (1674, 836), (1674, 943), (-2, 943)]


def plan(m):
    a = m[..., 3]; tw = np.zeros((H, W))
    for k, cx in enumerate(R.TOWERS): R.tower(m[..., :3].astype(float), tw, cx, k, m[..., :3].astype(float))
    front = (R.polys([GROUND]) > .5) & (a > 0); back = (R.polys([MUSEUM]) > .5) & (tw < .5) & ~((tw > 0) & (R.YY < 372)) & (a > 0) & ~front
    return back, (a > 0) & ~back & ~front, front


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m = np.array(Image.open(q.master).convert('RGBA')); a = m[..., 3]; ps = plan(m); im = Image.new('RGBA', (W, H)); ms = []
    Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True)
    for n, o, k in zip(('terrain_far', 'architecture', 'terrain_near'), ('back', 'main', 'front'), ps):
        v = Image.fromarray(np.where(k[..., None], m, 0).astype(np.uint8)); v.save(q.out / f'{n}.png', optimize=True); im.alpha_composite(v)
        z = np.zeros((H, W, 4), np.uint8); z[..., 3] = np.where(k, a, 0); z[z[..., 3] > 0, :3] = 255; Image.fromarray(z).save(q.out / f'occlusion_{o}.png', optimize=True); ms.append(z[..., 3])
    d = np.array(im); d[d[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((d != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(ms).astype(int) - a).max()), 'pixels': [int((v > 0).sum()) for v in ms]}))
