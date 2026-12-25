#!/usr/bin/env python3
"""Karkonosze, Sniezne Kotly BASE V2 layers and DEPTH V1 masks from repair_karkonosze_base_v2.py.

terrain_far (cirque and valley floor) -> architecture (summit station) -> terrain_near (dwarf pines, spruces, boulders) reproduces base_reference.png exactly.
DEPTH: back = walls, screes and station, main = valley floor, front = near dwarf pines and boulders. Masks overlap: each nearer plane covers the one behind it.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
import repair_karkonosze_base_v2 as R

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True)
    r = R.build(); m = r['base']; a = m[..., 3]; im = Image.new('RGBA', (R.W, R.H)); ms = []; Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True)
    for n, k in (('terrain_far', 'far'), ("architecture", "arch"), ("terrain_near", "near")): v = Image.fromarray(r[k]); v.save(q.out / f'{n}.png', optimize=True); im.alpha_composite(v)
    for o, k in r['occ'].items():
        z = np.zeros((R.H, R.W, 4), np.uint8); z[..., 3] = (k * 255).round(); z[z[..., 3] > 0, :3] = 255; Image.fromarray(z).save(q.out / f'occlusion_{o}.png', optimize=True); ms.append(z[..., 3])
    d = np.array(im); d[d[..., 3] == 0] = 0; over = 1 - np.prod([1 - v / 255. for v in ms], 0)
    print(json.dumps({'recompose_diff_pixels': int((d != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs((over * 255).round() - a).max()), 'pixels': [int((v > 0).sum()) for v in ms]}))
