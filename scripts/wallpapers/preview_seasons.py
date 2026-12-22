#!/usr/bin/env python3
"""Season evidence from the real layers: BASE by depth plane, trunks, crowns, ground and LIGHT; day for each season and one night."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--layers', type=Path); ap.add_argument('--shared', type=Path, required=True)
    ap.add_argument('--trees-after-front', action='store_true', help='trees rooted in the paving of BASE front')
    ap.add_argument('--night', nargs='*', default=['autumn']); ap.add_argument('--out', type=Path, required=True); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); lay = a.layers or a.scene
    def rd(n, d=a.scene):
        p = d / f'{n}.png'; return np.array(Image.open(p).convert('RGBA')).astype(float) if p.exists() else np.zeros((H, W, 4))   # absent = documented waiver
    W, H = Image.open(a.scene / 'base_reference.png').size; base = rd('base_reference'); lum = base[..., :3] @ [.299, .587, .114]
    occ = {p: rd('occlusion_' + p)[..., 3:] / 255. for p in ('back', 'main', 'front')}; cut = lambda v, m: np.dstack([v[..., :3], v[..., 3:] * m])
    def paint(im, v): im.alpha_composite(Image.fromarray(v.round().clip(0, 255).astype(np.uint8)))
    def emit(im, m, lo, hi, tex): t = np.clip((lum - tex[0]) / (tex[1] - tex[0]), 0, 1)[..., None]; m[..., :3] = np.array(lo) * (1 - t) + np.array(hi) * t; paint(im, m)
    for s in ('spring', 'summer', 'autumn', 'winter'):
        for night in ([0, 1] if s in a.night else [0]):
            k = np.array([.34, .40, .56, 1]) if night else np.ones(4); im = Image.open(a.shared / ('sky_night.png' if night else 'sky_day.png')).convert('RGBA').resize((W, H), 3)
            if night: im.alpha_composite(Image.open(a.shared / 'stars.png').convert('RGBA').resize((W, H), 3))
            plane = lambda p: np.dstack([base[..., :3], occ[p] * 255]) * k
            for v in (plane('back'), rd('trunks_back') * k, rd(f'crowns_{s}_back', lay) * k, plane('main')): paint(im, v)
            if night: paint(im, cut(rd('light_on_surfaces'), 1 - occ['front'])); emit(im, rd('windows_mask'), (214, 142, 66), (255, 216, 146), (60, 135))
            tr = [rd('trunks_front', lay if (lay / 'trunks_front.png').exists() else a.scene) * k, rd(f'crowns_{s}_front', lay) * k]
            for v in ([plane('front')] if a.trees_after_front else tr + [plane('front')]): paint(im, v)
            if night: paint(im, cut(rd('light_on_surfaces'), occ['front']))
            if a.trees_after_front: paint(im, tr[0]); paint(im, tr[1])
            paint(im, rd(f'ground_{s}', lay) * k)
            if night: emit(im, rd('lamps_mask'), (255, 196, 110), (255, 236, 190), (60, 200)); paint(im, rd('light_glow'))
            im.convert('RGB').save(a.out / f"{'night' if night else 'day'}-{s}.png", optimize=True)
