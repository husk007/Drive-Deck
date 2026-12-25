#!/usr/bin/env python3
"""Gdansk Crane BASE V2 layers and DEPTH V1 masks from repair_zuraw_base_v2.py output.

architecture (houses, crane, lamps) -> terrain_far (promenade and quay wall) -> terrain_near (Motlawa) reproduces
base_reference.png exactly. DEPTH planes: back = houses beside the crane; main = crane with both towers; front = quay and water.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

H, W = 941, 1672
CRANE = [(892, 10), (912, 24), (912, 84), (962, 134), (995, 205), (985, 262), (1062, 262), (1100, 325), (1147, 395), (1165, 420), (1179, 438), (1163, 447), (1163, 740), (565, 740), (565, 444), (553, 437), (574, 404), (590, 375), (612, 335), (660, 262), (752, 262), (872, 84), (872, 10)]
FOOT = ([0, 566, 590, 650, 735, 752, 830, 840, 950, 960, 1018, 1040, 1090, 1150, 1164, 1671], [722, 722, 725, 727, 724, 724, 727, 727, 727, 727, 724, 727, 727, 724, 722, 722])

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for n in ('master', 'old-far', 'old-near', 'out'): ap.add_argument('--' + n, type=Path, required=True)
    q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); rd = lambda p: np.array(Image.open(p).convert('RGBA')); m = rd(q.master); a = m[..., 3]
    water = (rd(q.old_near)[..., 3] > 0); far = (np.mgrid[0:H, 0:W][0] >= np.interp(np.arange(W), *FOOT)[None]) & ~water; arch = ~water & ~far
    ls = {'architecture': m.copy(), 'terrain_far': m.copy(), 'terrain_near': m.copy()}
    for n, k in (('architecture', arch), ('terrain_far', far), ('terrain_near', water)): ls[n][~k] = 0
    im = Image.new('L', (W, H)); ImageDraw.Draw(im).polygon(CRANE, fill=1); c = np.array(im) > 0
    ms = {'occlusion_back': np.where(arch & ~c, a, 0), 'occlusion_main': np.where(arch & c, a, 0), 'occlusion_front': np.where(water | far, a, 0)}
    Image.fromarray(m).save(q.out / 'base_reference.png', optimize=True); im = Image.new('RGBA', (W, H))
    for n, v in ls.items(): Image.fromarray(v).save(q.out / f'{n}.png', optimize=True); im.alpha_composite(Image.fromarray(v))
    for n, v in ms.items(): o = np.zeros((H, W, 4), np.uint8); o[v > 0, :3] = 255; o[..., 3] = v; Image.fromarray(o).save(q.out / f'{n}.png', optimize=True)
    d = np.array(im); d[d[..., 3] == 0] = 0
    print(json.dumps({'recompose_diff_pixels': int((d != m).any(-1).sum()), 'union_vs_base_alpha_max_error': int(np.abs(np.maximum.reduce(list(ms.values())).astype(int) - a).max()), 'pixels': {n: int((v > 0).sum()) for n, v in ms.items()}}))
