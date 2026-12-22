#!/usr/bin/env python3
"""Skierniewice DEPTH: visible coverage of three physical planes from the frozen BASE V5 layers.

back  - park lawn behind the palace corners
main  - palace, connecting wing and pavilion
front - forecourt, planting beds, kerbs and lawn
BASE layers carry a hidden bleed, so visible ownership is resolved near over architecture over far.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image

def evidence(scene, shared, out, q):
    """fog bank raised to roof height (the palace fills the frame width), behind and in front of the palace"""
    out.mkdir(parents=True, exist_ok=True); base = np.array(Image.open(scene / 'base_reference.png')); H, W = base.shape[:2]
    rd = lambda n: Image.open(shared / f'{n}.png').convert('RGBA')
    al = np.array(rd('fog_far').resize((W, 520), 3))[..., 3].astype(float); fog = np.zeros((H, W, 4), np.uint8)
    fog[40:560, :, :3] = (222, 228, 233); fog[40:560, :, 3] = al / al.max() * 235; fog = Image.fromarray(fog)
    pl = {k: Image.fromarray(np.dstack([base[..., :3], m.astype(np.uint8)])) for k, m in q.items()}
    for n, seq in {'fog-behind-palace': ['back', fog, 'main', 'front'], 'fog-before-palace': ['back', 'main', fog, 'front']}.items():
        im = rd('sky_day').resize((W, H), 3)
        for x in seq: im.alpha_composite(pl[x] if isinstance(x, str) else x)
        im.convert('RGB').save(out / f'{n}.png', optimize=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--out', type=Path); ap.add_argument('--shared', type=Path); ap.add_argument('--evidence', type=Path)
    a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    al = lambda n: np.array(Image.open(a.scene / f'{n}.png'))[..., 3].astype(int)
    base, far, arch, near = (al(n) for n in ('base_reference', 'terrain_far', 'architecture', 'terrain_near'))
    # soft architecture edges keep the lawn continuing underneath
    q = {'back': np.where((near == 0) & (arch < 255), far, 0), 'main': np.where(near == 0, arch, 0), 'front': near}
    for k, m in q.items():
        im = np.zeros((*m.shape, 4), np.uint8); im[m > 0, :3] = 255; im[..., 3] = m; Image.fromarray(im).save(o / f'occlusion_{k}.png', optimize=True)
    if a.evidence: evidence(a.scene, a.shared, a.evidence, q)
    err = np.abs(np.maximum.reduce(list(q.values())) - base)
    print(json.dumps({'union_vs_base_alpha_max_error': int(err.max()), **{k: int((m > 0).sum()) for k, m in q.items()}}))
