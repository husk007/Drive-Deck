#!/usr/bin/env python3
"""Reversible candidate-only Wiskitki louver tone repair; not production BASE or LIGHT."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image

SOURCE = 'a2b81b9fe15e96a4ffb71d234981b2e699fa474d75f11213a831ffa63478fd7e'
SOURCE_RGB = '2a29b688ea9f4fb83d137a86a526275cc63e998d94ccb50ece04408409097088'
MASK = '348f5d6c63cb5e148a5e4fc5114ad6632af41767d984ddc459f00adedfed07bb'
CORE_RGB = '5b9de3414be8b2160ece1412a7e0a07056743310ebb97e565aedaf0da618f742'
RESULT_RGB = '9528eb8595ca7a61d3abaa4ee79a3deffe720aa088ce33707e120b023f0223df'
PATCH_RGBA = '9f8d3860c9dc636bd85b382a3958b626dbee533d3ca98ea6adbe38e09ad6acf4'
BOX = (903, 221, 1343, 302)
SIZE = (1672, 941)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def apply_tone(rgb, mask):
    assert rgb.shape == (941, 1672, 3) and rgb.dtype == np.uint8
    assert mask.shape == (941, 1672) and mask.dtype == np.uint8
    assert digest(mask.tobytes()) == MASK
    m = mask > 0
    assert np.count_nonzero(m) == 1253
    assert digest(rgb[m].tobytes()) == CORE_RGB
    n = np.zeros(m.shape, dtype=np.int16)
    n[1:] += m[:-1]
    n[:-1] += m[1:]
    n[:, 1:] += m[:, :-1]
    n[:, :-1] += m[:, 1:]
    weights = np.maximum(n[m], 2)
    # Integer rounding matches the independently inspected connector replay.
    shifted = np.clip(rgb[m].astype(np.int16) +
                      (weights[:, None] * np.array([24, -6, -10]) + 2) // 4,
                      0, 255).astype(np.uint8)
    fixed = rgb.copy()
    fixed[m] = shifted
    assert np.count_nonzero(np.any(fixed != rgb, axis=2)) == 1253
    assert np.array_equal(fixed[~m], rgb[~m])
    patch = np.zeros((*m.shape, 4), dtype=np.uint8)
    patch[m, :3] = shifted
    patch[m, 3] = 255
    x, y, X, Y = BOX
    patch = patch[y:Y, x:X].copy()
    assert digest(patch.tobytes()) == PATCH_RGBA
    return fixed, patch


def save_png(array, path):
    with Path(path).open('xb') as f:
        Image.fromarray(array).save(f, format='PNG', optimize=True)
    with Image.open(path) as check:
        check.load()
        assert np.array_equal(np.array(check), array)
    print(path, digest(Path(path).read_bytes()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('mask')
    parser.add_argument('output')
    parser.add_argument('--patch')
    parser.add_argument('--comparison')
    args = parser.parse_args()
    assert digest(Path(args.source).read_bytes()) == SOURCE
    with Image.open(args.source) as im:
        im.load()
        assert im.size == SIZE and im.mode == 'RGB'
        rgb = np.array(im)
    assert digest(rgb.tobytes()) == SOURCE_RGB
    with Image.open(args.mask) as im:
        mask = np.array(im.convert('L'))
    fixed, patch = apply_tone(rgb, mask)
    assert digest(fixed.tobytes()) == RESULT_RGB
    save_png(fixed, args.output)
    if args.patch:
        save_png(patch, args.patch)
    if args.comparison:
        # Actual source and result crops with architectural context, not a layer.
        comp = Image.new('RGB', (72 * 3 * 2, 115 * 3 * 2))
        for row, (x, y) in enumerate([(871,195),(1302,207)]):
            for col, image in enumerate([rgb, fixed]):
                crop = Image.fromarray(image[y:y+115, x:x+72]).resize((216,345), Image.Resampling.NEAREST)
                comp.paste(crop, (216*col,345*row))
        save_png(np.array(comp), args.comparison)


if __name__ == '__main__':
    main()
