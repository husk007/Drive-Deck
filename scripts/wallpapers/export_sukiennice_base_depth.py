#!/usr/bin/env python3
"""Krakow Cloth Hall BASE V2 layers and DEPTH V1 masks from repair_sukiennice_base_v2.py output.

terrain_far (distant tenements) -> architecture (hall with turrets and arcade lanterns) -> terrain_near (paving)
reproduces base_reference.png exactly. DEPTH planes: back = tenements; main = hall; front = paving.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image

H, W = 941, 1672

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('work', 'old-far', 'old-architecture', 'old-near', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); rd = lambda p: np.array(Image.open(p).convert('RGBA'))
    m, own, back = (rd(q.work / f'{n}.png') for n in ('master', 'hall-and-paving', 'tenements'))
    ground = ((rd(q.old_far)[..., 3] > 0) | (rd(q.old_near)[..., 3] > 0)) & (rd(q.old_architecture)[..., 3] == 0)
    ls = {'terrain_far': back, 'architecture': own.copy(), 'terrain_near': own.copy()}; ls['architecture'][ground] = 0; ls['terrain_near'][~ground] = 0
    al = {n: v[..., 3] for n, v in ls.items()}; a = m[..., 3]
    ms = {'occlusion_back': np.where((own[..., 3] < 255) & (al['terrain_far'] > 0), a, 0), 'occlusion_main': al['architecture'], 'occlusion_front': al['terrain_near']}
    Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True); im = Image.new('RGBA', (W, H))
    for n, v in ls.items():
        Image.fromarray(v).save(q.out / f'{n}.png', optimize=True); im.alpha_composite(Image.fromarray(v))
    for n, v in ms.items():
        o = np.zeros((H, W, 4), np.uint8); o[v > 0, :3] = 255; o[..., 3] = v; Image.fromarray(o).save(q.out / f'{n}.png', optimize=True)
    c = np.array(im); c[c[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((c != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(list(ms.values())).astype(int) - a).max()),
                      'pixels': {**{n: int((v > 0).sum()) for n, v in al.items()}, **{n: int((v > 0).sum()) for n, v in ms.items()}}}))
