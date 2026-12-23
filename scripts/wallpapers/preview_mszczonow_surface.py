#!/usr/bin/env python3
"""Mszczonow SURFACE evidence from the real layers: lying snow and wet surfaces without rain, day and night. The limes stand behind all of BASE."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--layers', type=Path); ap.add_argument('--shared', type=Path, required=True); ap.add_argument('--out', type=Path, required=True); ap.add_argument('--wet-season', default='autumn')
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); lay = a.layers or a.scene; W, H = Image.open(a.scene / 'base_reference.png').size; y, x = np.mgrid[0:H, 0:W].astype(float)
    def rd(n, d=a.scene):
        p = d / f'{n}.png'; return np.array(Image.open(p).convert('RGBA')).astype(float) if p.exists() else np.zeros((H, W, 4))      # absent = documented waiver
    base = rd('base_reference'); lum = base[..., :3] @ [.299, .587, .114]; of = rd('occlusion_front')[..., 3:] / 255.; ls = rd('light_on_surfaces')
    # ground line that each paved area is mirrored about: churchyard at the door, street at the wall, street at the steps
    contact = np.where(y < 879, 850., np.where((x > 535) & (x < 1141), 937., 923.))
    def paint(im, v): im.alpha_composite(Image.fromarray(v.round().clip(0, 255).astype(np.uint8)))
    def cut(v, m): return np.dstack([v[..., :3], v[..., 3:] * m])
    def emit(im, m, lo, hi, tex): t = np.clip((lum - tex[0]) / (tex[1] - tex[0]), 0, 1)[..., None]; m[..., :3] = np.array(lo) * (1 - t) + np.array(hi) * t; paint(im, m)
    def lit(f, k):      # light on snow: strength from light_on_surfaces, colour of the snow
        w = ndi.gaussian_filter(ndi.grey_dilation(ls[..., 3] / 255., (5, 9)), 3)[..., None]; v = f * k; v[..., :3] = f[..., :3] * (k[:3] * (1 - w) + w * np.array([1.05, .90, .65])); return v
    def frame(s, night, snow, wet):
        k = np.array([.34, .40, .56, 1]) if night else np.ones(4); im = Image.open(a.shared / ('sky_night.png' if night else 'sky_day.png')).convert('RGBA').resize((W, H), 3)
        if night: im.alpha_composite(Image.open(a.shared / 'stars.png').convert('RGBA').resize((W, H), 3))
        for v in (rd('trunks_back'), rd(f'crowns_{s}_back'), base): paint(im, v * k)
        if night: paint(im, ls); emit(im, rd('windows_mask'), (214, 142, 66), (255, 216, 146), (60, 135))
        if snow: b = rd('snow_cover_back', lay); paint(im, lit(b, k) if night else b)
        for v in (rd('trunks_front'), rd(f'crowns_{s}_front')): paint(im, cut(v, 1 - of) * k)
        paint(im, rd(f'ground_{s}') * k)
        if snow: f = rd('snow_cover_front', lay); paint(im, lit(f, k) if night else f)
        if wet:
            m = rd('wetness_mask', lay); w = m[..., 3:] / 255.; plants = 1 - np.maximum(rd(f'crowns_{s}_front')[..., 3:], rd('trunks_front')[..., 3:]) / 255. * (1 - of)
            p = np.asarray(im).astype(float)[..., :3]; gl = (abs(m[..., :3] - [0, 120, 255]).max(2) < 4)[..., None] * w * plants; d = np.maximum(y - contact, 0)
            r = np.dstack([ndi.map_coordinates(ndi.gaussian_filter(p[..., i], (5, 1.5)), [contact - 2 - 2.2 * d, x], order=1, mode='nearest') for i in range(3)])
            dark = p * (1 - .36 * w * plants); g = gl * np.clip(.32 + .10 * (ndi.gaussian_filter(lum, 1) - ndi.gaussian_filter(lum, 9))[..., None] / 12, .12, .45); im = Image.fromarray(np.dstack([dark * (1 - g) + r * g, np.full((H, W), 255.)]).round().clip(0, 255).astype(np.uint8))
            if night: emit(im, rd('windows_mask'), (214, 142, 66), (255, 216, 146), (60, 135))
        if night: paint(im, rd('light_glow'))
        return im.convert('RGB')
    for n, q in {'day-snow': ('winter', 0, 1, 0), 'night-snow': ('winter', 1, 1, 0), f'day-wet-{a.wet_season}': (a.wet_season, 0, 0, 1), f'night-wet-{a.wet_season}': (a.wet_season, 1, 0, 1)}.items(): frame(*q).save(a.out / f'{n}.png', optimize=True)
