#!/usr/bin/env python3
"""LIGHT evidence: real shared night sky, darkened BASE, then surfaces, windows, lamps and glow; plus the same frame unlit."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--shared', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); rd = lambda n: Image.open(a.scene / f'{n}.png').convert('RGBA')
    base = np.array(rd('base_reference')).astype(float); H, W = base.shape[:2]
    im = Image.open(a.shared / 'sky_night.png').convert('RGBA').resize((W, H), 3); im.alpha_composite(Image.open(a.shared / 'stars.png').convert('RGBA').resize((W, H), 3))
    dim = base.copy(); dim[..., :3] *= (.34, .40, .56); im.alpha_composite(Image.fromarray(dim.round().astype(np.uint8)))
    im.convert('RGB').save(a.out / 'night-light-off.png', optimize=True)
    im.alpha_composite(rd('light_on_surfaces'))
    lum = base[..., :3] @ [.299, .587, .114]
    def emit(name, lo, hi, tex):
        m = np.array(rd(name)).astype(float); t = np.clip((lum - tex[0]) / (tex[1] - tex[0]), 0, 1)[..., None]
        m[..., :3] = np.array(lo) * (1 - t) + np.array(hi) * t; im.alpha_composite(Image.fromarray(m.round().astype(np.uint8)))
    emit('windows_mask', (214, 142, 66), (255, 216, 146), (60, 135)); emit('lamps_mask', (255, 214, 140), (255, 244, 208), (80, 170))
    im.alpha_composite(rd('light_glow')); im.convert('RGB').save(a.out / 'night-light-on.png', optimize=True)
