#!/usr/bin/env python3
"""Bydgoszcz granaries BASE V2 layers and DEPTH V1 masks from repair_bydgoszcz_base_v2.py.

terrain_far (town across the promenade) -> architecture (three granaries) -> terrain_near (promenade, railing and
lamp, quay wall, Brda) reproduces base_reference.png exactly. DEPTH: back = town, main = granaries, front = quay and water.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
import repair_bydgoszcz_base_v2 as R

TOWN = [(-2, 0), (655, 0), (655, 422), (640, 449), (605.5, 511), (606, 517), (613, 530), (617.4, 535), (617.4, 760), (-2, 760)]
GROUND = [(-2, 697), (343, 702.6), (344, 700), (450, 699), (538, 701), (617.4, 703), (617.4, 735), (870, 738.5), (1232, 742), (1432, 743.6), (1674, 744.6), (1674, 943), (-2, 943)]


def plan(a, fence):
    fr = (R.polys([GROUND]) > .5) | (fence > .35); fr &= a > 0; bk = (R.polys([TOWN]) > .5) & (a > 0) & ~fr
    return bk, (a > 0) & ~bk & ~fr, fr


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--master', type=Path, required=True, help='alpha-repaired source master'); ap.add_argument('--out', type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, fence, _ = R.build(np.array(Image.open(q.master).convert('RGBA'))); a = m[..., 3]; im = Image.new('RGBA', (R.W, R.H)); ms = []
    Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True)
    for n, o, k in zip(('terrain_far', 'architecture', 'terrain_near'), ('back', 'main', 'front'), plan(a, fence)):
        v = Image.fromarray(np.where(k[..., None], m, 0).astype(np.uint8)); v.save(q.out / f'{n}.png', optimize=True); im.alpha_composite(v)
        z = np.zeros((R.H, R.W, 4), np.uint8); z[..., 3] = np.where(k, a, 0); z[z[..., 3] > 0, :3] = 255; Image.fromarray(z).save(q.out / f'occlusion_{o}.png', optimize=True); ms.append(z[..., 3])
    d = np.array(im); d[d[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((d != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(ms).astype(int) - a).max()), 'pixels': [int((v > 0).sum()) for v in ms]}))
