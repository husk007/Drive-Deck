#!/usr/bin/env python3
"""DEPTH evidence: the shared fog_far shape (alpha amplified for readability) and test
particles (diagnostic dots, not the shared snow atlas) drawn between scene planes, using the occlusion masks.

Order: sky, back, effect A, main, effect B, front. An effect behind a plane must be hidden by it and
must stay visible in every sky gap and gate opening.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--shared', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--fog-rows', type=int, nargs=2, default=(480, 900), help='vertical extent of the test fog bank')
    a = ap.parse_args(); y0, y1 = a.fog_rows; base = np.array(Image.open(a.scene / 'base_reference.png')); H, W = base.shape[:2]
    def plane(n, f=1.):
        p = base.astype(float); p[..., :3] *= f; p[..., 3] = np.array(Image.open(a.scene / f'occlusion_{n}.png'))[..., 3]; return Image.fromarray(p.round().astype(np.uint8))
    sh = lambda n: Image.open(a.shared / f'{n}.png').convert('RGBA')
    fog = sh('fog_far').resize((W, W * sh('fog_far').height // sh('fog_far').width), 3); f = np.zeros((H, W, 4), np.uint8)
    # fog bank stands on the ground line; strong alpha makes the ordering readable
    al = np.array(fog)[..., 3].astype(float); al = np.array(Image.fromarray(al.astype(np.uint8)).resize((W, y1 - y0), 3)).astype(float)
    f[y0:y1, :, :3] = (222, 228, 233); f[y0:y1, :, 3] = (al / max(al.max(), 1) * 235).astype(np.uint8); fog = Image.fromarray(f)
    rng = np.random.default_rng(3); snow = np.zeros((H, W))
    yy, xx = np.mgrid[-6:7, -6:7]
    for x, y, r in zip(rng.integers(8, W - 8, 900), rng.integers(8, H - 8, 900), rng.uniform(1.6, 3.6, 900)):
        snow[y - 6:y + 7, x - 6:x + 7] = np.maximum(snow[y - 6:y + 7, x - 6:x + 7], np.clip(r - np.hypot(xx, yy), 0, 1))
    s = np.full((H, W, 4), 255, np.uint8); s[..., 3] = (snow * 245).astype(np.uint8); snow = Image.fromarray(s)
    def comp(sky, dim, seq):
        im = sh(sky).resize((W, H), 3)
        for q in seq:
            im.alpha_composite(q if isinstance(q, Image.Image) else plane(q, dim))
        return im.convert('RGB')
    a.out.mkdir(parents=True, exist_ok=True)
    comp('sky_day', 1, ['back', fog, 'main', 'front']).save(a.out / 'fog-behind-church.png', optimize=True)
    comp('sky_day', 1, ['back', 'main', fog, 'front']).save(a.out / 'fog-behind-wall.png', optimize=True)
    comp('sky_night', .4, ['back', snow, 'main', 'front']).save(a.out / 'particles-behind-church-night.png', optimize=True)
    ref = sh('sky_day').resize((W, H), 3); ref.alpha_composite(Image.fromarray(base))
    d = np.abs(np.array(comp('sky_day', 1, ['back', 'main', 'front'])).astype(int) - np.array(ref.convert('RGB')))
    print({'planes_vs_base_max_channel_diff': int(d.max()), 'pixels_diff_gt8': int((d.max(-1) > 8).sum())})
