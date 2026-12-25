#!/usr/bin/env python3
"""Karkonosze, Sniezne Kotly LIGHT: windows of the summit station only, their faint light on its facade and on the turf below, small glow. No lamp housing can be seen, so there is no lamps_mask."""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
import repair_karkonosze_base_v2 as R
from repair_karkonosze_base_v2 import H, W, X, Y, g

LEVEL = [.7, 0, .9, 0, .8, 0, .7, .92, 0, .86, .9, .84, .88, 0, .84, .8]
NAME = ['tower_1', 'tower_2', 'upper_1', 'upper_2', 'low_1', 'low_2', 'low_3', 'ground_1', 'ground_2', 'ground_3', 'hall'] + [f'gallery_{i}' for i in range(1, 6)]


def build():
    out, glass = R.station(); a = out[..., 3] / 255.; per, lit, w = {}, np.zeros((H, W)), np.zeros((H, W))
    for n, v, (u0, v0, b, h) in zip(NAME, LEVEL, R.GLASS):
        (x0, y0), (x1, y1) = R.at(u0 - b / 2, v0 - h / 2), R.at(u0 + b / 2, v0 + h / 2); q = [int(np.floor(x0)), int(np.floor(min(y0, y1))) - 1, int(np.ceil(x1)), int(np.ceil(max(y0, y1))) + 1]; m = np.zeros((H, W)); m[q[1]:q[3], q[0]:q[2]] = glass[q[1]:q[3], q[0]:q[2]]; w = np.maximum(w, m); lit = np.maximum(lit, m * v); per[n] = dict(level=v, bbox_xyxy=q, mask_pixels=int((m > .3).sum()))
    r = R.build(); c = r['base'][..., :3].astype(float); al = r['base'][..., 3] / 255.; turf = al * (1 - np.clip(a * 2, 0, 1)); e = np.clip(1.5 * g(lit, 3.0) * a + 5.0 * g(lit, (5, 9)) * turf * (Y > 250), 0, .55) * (1 - np.minimum(w * 2, 1)); e[e < .012] = 0
    sf = np.dstack([(c * [1.18, 1.0, .72] + [10, 6, 0]).clip(0, 245), e * al * 255]); wn = .42 * g(lit, 1.6) + .34 * g(lit, 7); wn[wn < .006] = 0; return w, per, sf, np.dstack([np.broadcast_to([255., 206., 142.], (H, W, 3)), wn * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-karkonosze')); ap.add_argument('--report', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); w, per, sf, gl = build()
    for n, v in dict(windows_mask=np.dstack([np.full((H, W, 3), 255.), w * 255]), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(a.out / f'{n}.png', optimize=True)
    rep = {'windows': per, 'lamps': {}, 'surface_alpha_max': int(sf[..., 3].max())}; print(len(per), 'windows', sum(v['level'] > 0 for v in per.values()), 'lit', [v['mask_pixels'] for v in per.values()])
    if a.report: a.report.write_text(json.dumps(rep))
