#!/usr/bin/env python3
"""Bielsko-Biala town hall BASE V2 layers and DEPTH V1 masks from repair_bielsko_base_v2.py.

terrain_far (clipped hedge at the edge of the square, town house on the right) -> architecture (town hall with tower and entrance steps) -> terrain_near (paved square, two walled
beds without plants, three lamp posts) reproduces base_reference.png exactly. DEPTH: back / main / front in the same order.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
import repair_bielsko_base_v2 as R

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True)
    m, own, _ = R.build(); a = m[..., 3]; im = Image.new('RGBA', (R.W, R.H)); ms = []; Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True)
    for n, o, k in zip(('terrain_far', 'architecture', 'terrain_near'), ('back', 'main', 'front'), (own == 1, own == 2, own == 3)):
        v = Image.fromarray(np.where(k[..., None], m, 0).astype(np.uint8)); v.save(q.out / f'{n}.png', optimize=True); im.alpha_composite(v)
        z = np.zeros((R.H, R.W, 4), np.uint8); z[..., 3] = np.where(k, a, 0); z[z[..., 3] > 0, :3] = 255; Image.fromarray(z).save(q.out / f'occlusion_{o}.png', optimize=True); ms.append(z[..., 3])
    d = np.array(im); d[d[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((d != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(ms).astype(int) - a).max()), 'pixels': [int((v > 0).sum()) for v in ms]}))
