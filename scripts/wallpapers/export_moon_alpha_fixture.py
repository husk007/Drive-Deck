#!/usr/bin/env python3
"""Export lunar alpha correction and exact binary masks; candidate only."""
import argparse
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, label

EXPECTED = '206a69835f82a5551754756d1c8e0784e0c7470f7e96ee9eb1ddbea18cd6099e'


def export(source, output):
    if hashlib.sha256(source.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError('Unexpected lunar source revision')
    output.mkdir(parents=True, exist_ok=True)
    rgba = np.array(Image.open(source).convert('RGBA'))
    if rgba.shape != (1254, 1254, 4):
        raise ValueError('Unexpected native canvas')
    alpha = rgba[:, :, 3]
    labels, _ = label(alpha > 0, np.ones((3, 3), int))
    counts = np.bincount(labels.ravel())
    counts[0] = 0
    stray = (alpha > 0) & (labels != counts.argmax())
    core = binary_erosion(alpha >= 128, iterations=4)
    assert not np.any(core & stray)
    for name, mask in [('core', core), ('detached', stray)]:
        image = Image.fromarray(mask.astype('uint8'), 'P')
        image.putpalette([0, 0, 0, 255, 255, 255])
        image.info['transparency'] = bytes([0, 255])
        image.save(output / ('moon-' + name + '-alpha-mask-fixture.png'), bits=1, optimize=True)
    candidate = rgba.copy()
    candidate[:, :, 3][core] = 255
    candidate[:, :, 3][stray] = 0
    assert np.array_equal(candidate[:, :, :3], rgba[:, :, :3])
    Image.fromarray(candidate).save(output / 'moon-disc-alpha-corrected-fixture.png', optimize=True)
    for path in sorted(output.glob('moon-*-fixture.png')):
        print(path.name, path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    export(args.source, args.output)
