#!/usr/bin/env python3
"""Replay the source-pinned Baltic shore candidate fixture; not a production export."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_propagation

SOURCE_SHA = '37340b9074bb803f8a601ad5735fd52139dee4d3a9dc1d3d93313a6f6715b99a'
FIXTURE_SHA = '5050e3c341c428ef7eb5dfb96494ff0aeae71dd867c6378cd3ccd5fe49e1161b'
MASK_RGBA_SHA = 'd11d44b7ccf6fc79ed29358d612940ef1ba09c1e2cd80d286b79bafdd8747333'
SIZE = (1672, 941)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('fixture', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    if digest(a.source.read_bytes()) != SOURCE_SHA or digest(a.fixture.read_bytes()) != FIXTURE_SHA:
        raise ValueError('Wrong source or fixture SHA-256')
    with Image.open(a.source) as im:
        if im.mode != 'RGB' or im.size != SIZE:
            raise ValueError('Wrong source format')
        rgb = np.array(im)
    with Image.open(a.fixture) as im:
        if im.size != SIZE:
            raise ValueError('Wrong mask dimensions')
        mask = np.array(im.convert('RGBA'))
    if digest(mask.tobytes()) != MASK_RGBA_SHA:
        raise ValueError('Wrong decoded mask')
    water = mask[:, :, 3] == 255
    r, g, b = rgb.astype(np.int16).transpose(2, 0, 1)
    sky = (r > 160) & (b > 150) & (g < 80) & (r-g > 100) & (b-g > 100)
    seed = np.zeros_like(sky)
    seed[0, :] = sky[0, :]
    sky = binary_propagation(seed, mask=sky)
    if np.any(water & sky):
        raise ValueError('Water intersects keyed sky')
    land = ~sky & ~water
    if np.any(water & land) or not np.array_equal(water | land, ~sky):
        raise ValueError('Ownership overlap or gap')
    def layer(domain):
        arr = np.zeros((*domain.shape, 4), dtype=np.uint8)
        arr[domain, :3] = rgb[domain]
        arr[domain, 3] = 255
        return Image.fromarray(arr, 'RGBA')
    water_im, land_im = layer(water), layer(land)
    merged = Image.alpha_composite(land_im, water_im)
    m = np.array(merged)
    if not np.array_equal(m[~sky, :3], rgb[~sky]) or not np.array_equal(m[:, :, 3], (~sky).astype(np.uint8)*255):
        raise ValueError('Source reconstruction differs')
    a.output.mkdir(parents=True, exist_ok=True)
    files = {'water-candidate.png': water_im, 'ground-candidate.png': land_im,
             'water-mask-candidate.png': Image.fromarray(mask, 'RGBA')}
    for name, color in [('day', (157,190,214,255)), ('night', (16,27,51,255))]:
        files[name+'-composite.png'] = Image.alpha_composite(Image.new('RGBA', SIZE, color), merged)
    for name, img in files.items():
        path = a.output / name
        if path.exists():
            raise FileExistsError(path)
        img.save(path, compress_level=9)
        with Image.open(path) as check:
            if not np.array_equal(np.array(check), np.array(img)):
                raise ValueError('PNG roundtrip failed: '+name)
        print(name, path.stat().st_size, digest(path.read_bytes()))


if __name__ == '__main__':
    main()
