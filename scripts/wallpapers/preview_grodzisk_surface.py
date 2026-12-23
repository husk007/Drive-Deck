#!/usr/bin/env python3
"""Grodzisk SURFACE evidence from the real layers: lying snow and wet surfaces without rain, day and night. Unlike preview_surface.py, lamp light also falls on snow_cover_back."""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--layers', type=Path); ap.add_argument('--shared', type=Path, required=True); ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--contact', type=float, required=True, help='row where the fence or wall meets the paving'); ap.add_argument('--paving', type=int, nargs=3, default=(0, 120, 255)); ap.add_argument('--wet-season', default='autumn')
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); lay = a.layers or a.scene; W, H = Image.open(a.scene / 'base_reference.png').size
    def rd(n, d=a.scene):
        p = d / f'{n}.png'; return np.array(Image.open(p).convert('RGBA')).astype(float) if p.exists() else np.zeros((H, W, 4))
    base = rd('base_reference'); lum = base[..., :3] @ [.299, .587, .114]; occ = {p: rd('occlusion_' + p)[..., 3:] / 255. for p in ('back', 'main', 'front')}
    def paint(im, v): im.alpha_composite(Image.fromarray(v.round().clip(0, 255).astype(np.uint8)))
    def emit(im, m, lo, hi, tex): t = np.clip((lum - tex[0]) / (tex[1] - tex[0]), 0, 1)[..., None]; m[..., :3] = np.array(lo) * (1 - t) + np.array(hi) * t; paint(im, m)
    ls = rd('light_on_surfaces')
    def lit(f, k, size, sig):      # lamp light on snow: strength from light_on_surfaces, colour of the snow; slivers beside posts and bars are ignored
        w = ndi.gaussian_filter(ndi.grey_dilation(ndi.grey_opening(ls[..., 3] / 255., (1, 7)), size), sig)[..., None]; v = f * k; v[..., :3] = f[..., :3] * (k[:3] * (1 - w) + w * np.array([1.0, .86, .62]) * 1.05); return v
    def frame(s, night, snow, wet):
        k = np.array([.34, .40, .56, 1]) if night else np.ones(4); im = Image.open(a.shared / ('sky_night.png' if night else 'sky_day.png')).convert('RGBA').resize((W, H), 3)
        if night: im.alpha_composite(Image.open(a.shared / 'stars.png').convert('RGBA').resize((W, H), 3))
        cut = lambda v, m: np.dstack([v[..., :3], v[..., 3:] * m]); plane = lambda p: np.dstack([base[..., :3], occ[p] * 255]) * k
        for v in (plane('back'), rd('trunks_back') * k, rd(f'crowns_{s}_back') * k, plane('main')): paint(im, v)
        if snow: b = rd('snow_cover_back', lay); paint(im, lit(b, k, (3, 3), 1) if night else b)
        if night: paint(im, cut(ls, (1 - occ['front']) * (1 - (rd('snow_cover_back', lay)[..., 3:] / 255. if snow else 0)))); emit(im, rd('windows_mask'), (214, 142, 66), (255, 216, 146), (60, 135))
        for v in (rd('trunks_front') * k, rd(f'crowns_{s}_front') * k, plane('front')): paint(im, v)
        if night: paint(im, cut(ls, occ['front']))
        paint(im, rd(f'ground_{s}') * k)
        if snow:
            f = rd('snow_cover_front', lay); v = lit(f, k, (11, 41), 5) if night else f
            paint(im, v)
        if wet:
            m = rd('wetness_mask', lay); w = m[..., 3:] / 255.; p = np.asarray(im).astype(float)[..., :3]; gl = (abs(m[..., :3] - a.paving).max(2) < 4)[..., None] * w * (1 - rd(f'ground_{s}')[..., 3:] / 255.)      # plants standing in front keep their own surface
            if night: emit(im, rd('lamps_mask'), (255, 196, 110), (255, 236, 190), (60, 200)); p2 = np.asarray(im).astype(float)[..., :3]
            else: p2 = p
            y, x = np.mgrid[0:H, 0:W].astype(float); d = np.maximum(y - a.contact, 0); r = np.dstack([ndi.map_coordinates(ndi.gaussian_filter(p2[..., i], (7, 1.5)), [a.contact - 1.6 * d, x], order=1, mode='nearest') for i in range(3)])
            dark = p * (1 - .36 * w); g = gl * np.clip(.30 + .10 * (ndi.gaussian_filter(lum, 1) - ndi.gaussian_filter(lum, 9))[..., None] / 12, .12, .45); im = Image.fromarray(np.dstack([dark * (1 - g) + r * g, np.full((H, W), 255.)]).round().clip(0, 255).astype(np.uint8))
        if night: emit(im, rd('lamps_mask'), (255, 196, 110), (255, 236, 190), (60, 200)); paint(im, rd('light_glow'))
        return im.convert('RGB')
    for n, q in {'day-snow': ('winter', 0, 1, 0), 'night-snow': ('winter', 1, 1, 0), f'day-wet-{a.wet_season}': (a.wet_season, 0, 0, 1), f'night-wet-{a.wet_season}': (a.wet_season, 1, 0, 1)}.items(): frame(*q).save(a.out / f'{n}.png', optimize=True)
