#!/usr/bin/env python3
"""Mszczonow evidence: shared sky, trunks behind and before the church by depth plane, BASE V3 and LIGHT, day and night."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--shared', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--no-trunks', action='store_true'); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    rd = lambda n: np.array(Image.open(a.scene / f'{n}.png').convert('RGBA')).astype(float); base = rd('base_reference'); H, W = base.shape[:2]
    front = rd('occlusion_front')[..., 3:] / 255.; lum = base[..., :3] @ [.299, .587, .114]
    def paint(im, rgba): im.alpha_composite(Image.fromarray(rgba.round().clip(0, 255).astype(np.uint8)))
    def emit(im, m, lo, hi, tex):
        t = np.clip((lum - tex[0]) / (tex[1] - tex[0]), 0, 1)[..., None]; m[..., :3] = np.array(lo) * (1 - t) + np.array(hi) * t; paint(im, m)
    def frame(night, light):
        k = np.array([.34, .40, .56, 1]) if night else np.ones(4); im = Image.open(a.shared / ('sky_night.png' if night else 'sky_day.png')).convert('RGBA').resize((W, H), 3)
        if night: im.alpha_composite(Image.open(a.shared / 'stars.png').convert('RGBA').resize((W, H), 3))
        if not a.no_trunks: paint(im, rd('trunks_back') * k)
        paint(im, base * k)
        if light:
            paint(im, rd('light_on_surfaces')); emit(im, rd('windows_mask'), (214, 142, 66), (255, 216, 146), (60, 135)); paint(im, rd('light_glow'))
        if not a.no_trunks: t = rd('trunks_front') * k; t[..., 3:] *= 1 - front; paint(im, t)
        return im.convert('RGB')
    if a.no_trunks: frame(1, 0).save(a.out / 'night-light-off.png', optimize=True); frame(1, 1).save(a.out / 'night-light-on.png', optimize=True)
    else: frame(0, 0).save(a.out / 'day-trunks.png', optimize=True); frame(1, 1).save(a.out / 'night-trunks-light.png', optimize=True)
