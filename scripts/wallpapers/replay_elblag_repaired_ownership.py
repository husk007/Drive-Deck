#!/usr/bin/env python3
"""Reconcile previously accepted diagnostic ownership roles with the exact repaired matte.
No change to camera, alpha, art, or production status. Inputs are the two historical QA ZIPs.
Usage: python replay_elblag_repaired_ownership.py <joint.zip> <bark.zip> <output-dir>
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
from PIL import Image

EXPECTED = {
    'rest.png': 'c122c9e4bbc0e8e96be1ac6f7af74b003d230109e48fea0c1b47cdf4e115c759',
    'grille.png': 'cf0c79e6bcabe47eb0222e8d13d16a62ea24d901a26a435e3045b2a5cc8186f9',
    'windows.png': '298763b212c7e4baaae071ea58d75862720e2b3087178595480bdcfe511522ec',
    'strong.png': '9aadd493974f2d31cc324dfd462068b021f4b7a41c898aea816fc72cd2bb4f8b',
}


def digest(b):
    return hashlib.sha256(b).hexdigest()


def read(z, name):
    b = z.read(name)
    if digest(b) != EXPECTED[name]:
        raise ValueError(f'Unexpected source bytes: {name}')
    with Image.open(io.BytesIO(b)) as im:
        if im.mode != 'RGBA' or im.size != (1672, 941):
            raise ValueError(f'Unexpected mode or canvas: {name}')
        return b, np.array(im)


def compose(parts):
    occupied = np.zeros(parts[0].shape[:2], dtype=bool)
    joined = np.zeros_like(parts[0])
    for p in parts:
        m = p[:, :, 3] > 0
        if np.any(occupied & m):
            raise ValueError('Overlapping material ownership')
        occupied |= m
        joined[m] = p[m]
    return joined


def save_png(a, path):
    Image.fromarray(a).save(path, format='PNG', optimize=True)


def verify(joint_zip, bark_zip, out):
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(joint_zip) as z, zipfile.ZipFile(bark_zip) as b:
        rest_bytes, rest = read(z, 'rest.png')
        grille_bytes, grille = read(z, 'grille.png')
        windows_bytes, windows = read(z, 'windows.png')
        master_bytes, master = read(b, 'strong.png')
    old = compose([rest, grille, windows])
    if not np.array_equal(old[:, :, 3], master[:, :, 3]):
        raise ValueError('Alpha mismatch with repaired matte')
    changed = np.any(old != master, axis=2)
    if int(changed.sum()) != 4623:
        raise ValueError('Unexpected delta count')
    rm = rest[:, :, 3] > 0
    if np.any(changed & ~rm):
        raise ValueError('Repair touches protected roles or transparent pixels')
    updated = rest.copy()
    updated[changed] = master[changed]
    joined = compose([updated, grille, windows])
    if not np.array_equal(joined, master):
        raise ValueError('Recomposition is not exact')
    save_png(updated, out / 'rest-repaired.png')
    (out / 'grille.png').write_bytes(grille_bytes)
    (out / 'windows.png').write_bytes(windows_bytes)
    save_png(changed.astype(np.uint8) * 255, out / 'delta-mask.png')
    result = {'schema_version': 1, 'source_sha256': EXPECTED, 'changed_pixels': int(changed.sum()),
              'role_pixels': {'grille': int((grille[:, :, 3] > 0).sum()), 'windows': int((windows[:, :, 3] > 0).sum())},
              'changed_protected_pixels': int((changed & ~rm).sum()), 'alpha_differences': 0,
              'recomposed_rgba_differences': int(np.any(joined != master, axis=2).sum()),
              'background_tests': {}, 'production_ready': False}
    for label, color in [('light', (207, 220, 232, 255)), ('dark', (25, 35, 54, 255))]:
        bg = Image.new('RGBA', (1672, 941), color)
        before = Image.alpha_composite(bg, Image.fromarray(old))
        after = Image.alpha_composite(bg, Image.fromarray(joined))
        target = Image.alpha_composite(bg, Image.fromarray(master))
        diff = np.any(np.array(after) != np.array(target), axis=2)
        if np.any(diff):
            raise ValueError('Composite mismatch')
        result['background_tests'][label] = {'before_to_target_pixels': int(np.any(np.array(before) != np.array(target), axis=2).sum()), 'after_to_target_pixels': int(diff.sum())}
        after.convert('RGB').save(out / (label + '-composite.png'), optimize=True)
        # Show actual old and reconciled crops side by side, same magnification.
        box = (490, 640, 735, 820)
        pair = Image.new('RGB', (490, 180))
        pair.paste(before.crop(box).convert('RGB'), (0, 0))
        pair.paste(after.crop(box).convert('RGB'), (245, 0))
        pair.resize((980, 360), Image.Resampling.NEAREST).save(out / (label + '-before-after.png'), optimize=True)
    result['outputs'] = {p.name: {'bytes': p.stat().st_size, 'sha256': digest(p.read_bytes())} for p in sorted(out.glob('*.png'))}
    (out / 'metrics.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('joint_zip', type=Path)
    p.add_argument('bark_zip', type=Path)
    p.add_argument('output_dir', type=Path)
    a = p.parse_args()
    print(json.dumps(verify(a.joint_zip, a.bark_zip, a.output_dir), indent=2))
