#!/usr/bin/env python3
"""Apply the pinned candidate-only church alpha mask; not a production export."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image

MASTER = '8df1e89b9d7127b1420e25b6849eb6be8be96424c67293262a2e43e20eb5570d'
MASK = '6e0d20a988dfcc8dbbb0aaf270703cd08b96d3de0c88a37cc5ec49b58cd4c97f'


def apply(master, mask, output):
    for path, expected in [(master, MASTER), (mask, MASK)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Unexpected source bytes: {path}')
    x = np.array(Image.open(master).convert('RGBA'))
    m = np.array(Image.open(mask).convert('RGBA'))
    if x.shape != (941, 1672, 4) or m.shape != x.shape:
        raise ValueError('Unexpected native canvas')
    sel = m[:, :, 3] == 255
    if not np.isin(m[:, :, 3], [0, 255]).all() or not (m[:, :, :3] == 255).all():
        raise ValueError('Expected binary white alpha mask')
    if int(sel.sum()) != 456431 or not ((x[:, :, 3][sel] >= 240) & (x[:, :, 3][sel] < 255)).all():
        raise ValueError('Unexpected correction support')
    x[:, :, 3][sel] = 255
    if output.exists():
        raise FileExistsError(output)
    Image.fromarray(x, 'RGBA').save(output, compress_level=6)
    print(hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('master', 'mask', 'output'):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    apply(a.master, a.mask, a.output)
