#!/usr/bin/env python3
"""Mszczonow season evidence. The limes stand behind the hedge, so trunks_back and crowns_back go under all of BASE."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--layers', type=Path); ap.add_argument('--shared', type=Path, required=True)
    ap.add_argument('--night', nargs='*', default=['autumn']); ap.add_argument('--out', type=Path, required=True); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); lay = a.layers or a.scene
    W, H = Image.open(a.scene / 'base_reference.png').size
    def rd(n, d=a.scene):
        p = d / f'{n}.png'; return np.array(Image.open(p).convert('RGBA')).astype(float) if p.exists() else np.zeros((H, W, 4))   # absent = documented waiver
    base = rd('base_reference'); lum = base[..., :3] @ [.299, .587, .114]; front = rd('occlusion_front')[..., 3:] / 255.; cut = lambda v, m: np.dstack([v[..., :3], v[..., 3:] * m])
    def paint(im, v): im.alpha_composite(Image.fromarray(v.round().clip(0, 255).astype(np.uint8)))
    def emit(im, m, lo, hi, tex): t = np.clip((lum - tex[0]) / (tex[1] - tex[0]), 0, 1)[..., None]; m[..., :3] = np.array(lo) * (1 - t) + np.array(hi) * t; paint(im, m)
    for s in ('spring', 'summer', 'autumn', 'winter'):
        for night in ([0, 1] if s in a.night else [0]):
            k = np.array([.34, .40, .56, 1]) if night else np.ones(4); im = Image.open(a.shared / ('sky_night.png' if night else 'sky_day.png')).convert('RGBA').resize((W, H), 3)
            if night: im.alpha_composite(Image.open(a.shared / 'stars.png').convert('RGBA').resize((W, H), 3))
            for v in (rd('trunks_back'), rd(f'crowns_{s}_back', lay), base): paint(im, v * k)
            if night: paint(im, rd('light_on_surfaces')); emit(im, rd('windows_mask'), (214, 142, 66), (255, 216, 146), (60, 135))
            for v in (rd('trunks_front'), rd(f'crowns_{s}_front', lay)): paint(im, cut(v, 1 - front) * k)      # before the facade, behind the fence
            paint(im, rd(f'ground_{s}', lay) * k)
            if night: paint(im, rd('light_glow'))
            im.convert('RGB').save(a.out / f"{'night' if night else 'day'}-{s}.png", optimize=True)
