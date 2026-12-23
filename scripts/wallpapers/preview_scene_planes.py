#!/usr/bin/env python3
"""Scene evidence by depth plane: sky, BASE back, trunks_back, BASE main, trunks_front, BASE front, then LIGHT; day and night."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--layers', type=Path); ap.add_argument('--shared', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); lay = a.layers or a.scene
    rd = lambda n, d=a.scene: np.array(Image.open(d / f'{n}.png').convert('RGBA')).astype(float); base = rd('base_reference'); H, W = base.shape[:2]; lum = base[..., :3] @ [.299, .587, .114]
    occ = {p: rd('occlusion_' + p)[..., 3:] / 255. for p in ('back', 'main', 'front')}; cut = lambda v, m: np.dstack([v[..., :3], v[..., 3:] * m])
    def paint(im, v): im.alpha_composite(Image.fromarray(v.round().clip(0, 255).astype(np.uint8)))
    def emit(im, m, lo, hi, tex): t = np.clip((lum - tex[0]) / (tex[1] - tex[0]), 0, 1)[..., None]; m[..., :3] = np.array(lo) * (1 - t) + np.array(hi) * t; paint(im, m)
    for name, night in (('day-trunks', 0), ('night-trunks-light', 1)):
        k = np.array([.34, .40, .56, 1]) if night else np.ones(4); im = Image.open(a.shared / ('sky_night.png' if night else 'sky_day.png')).convert('RGBA').resize((W, H), 3)
        if night: im.alpha_composite(Image.open(a.shared / 'stars.png').convert('RGBA').resize((W, H), 3))
        plane = lambda p: np.dstack([base[..., :3], occ[p] * 255]) * k
        paint(im, plane('back')); paint(im, rd('trunks_back', lay) * k); paint(im, plane('main')); lit = im.copy()
        if night: paint(lit, cut(rd('light_on_surfaces'), 1 - occ['front'])); emit(lit, rd('windows_mask'), (214, 142, 66), (255, 216, 146), (60, 135))
        paint(lit, rd('trunks_front', lay) * k); paint(lit, plane('front'))
        if night: paint(lit, cut(rd('light_on_surfaces'), occ['front'])); emit(lit, rd('lamps_mask'), (255, 196, 110), (255, 236, 190), (60, 200)); paint(lit, rd('light_glow'))
        lit.convert('RGB').save(a.out / f'{name}.png', optimize=True)
