#!/usr/bin/env python3
"""Replay the source-pinned PKiN frontal donor fixture (not production BASE)."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image

SOURCE_SHA = 'acaa8766e18a51e95fa868d00407a18e9f39e14e6e8aa447460c9d1746cfbe50'
EXPECTED_SHA = '32c407099a948a895e2e96451cbf39171c72823770960234dc3c691a3b24be76'

def replay(source, target):
    source, target = Path(source), Path(target)
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError('Wrong source bytes')
    if target.exists():
        raise FileExistsError(target)
    im = Image.open(source)
    if im.mode != 'RGBA' or im.size != (1672, 941):
        raise ValueError('Wrong source canvas/mode')
    a = np.array(im)
    al = a[:, :, 3]
    r, g, b = a[:, :, :3].astype(np.int16).transpose(2, 0, 1)
    core = (distance_transform_edt(al >= 248) >= 4) & (al >= 248) & (al < 255)
    chrom = ((r > g+35) & (r > b+35) & (r > 160)) | ((r > b+60) & (g > b+60) & (r > 170) & (g > 170))
    dd, idx = distance_transform_edt(~((al >= 248) & ~chrom), return_indices=True)
    fringe = chrom & (al > 0) & (al <= 8) & (dd <= 5) & (np.indices(al.shape)[0] >= 180)
    result = a.copy()
    result[:, :, 3][core] = 255
    result[:, :, :3][fringe] = a[idx[0][fringe], idx[1][fringe], :3]
    assert core.sum() == 411582 and fringe.sum() == 1185
    assert np.array_equal(result[~(core | fringe)], a[~(core | fringe)])
    assert np.array_equal(result[:, :, 3] > 0, al > 0)
    assert np.array_equal(result[:180, :, :3], a[:180, :, :3])
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as f:
        Image.fromarray(result).save(f, format='PNG', compress_level=9)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA:
        raise ValueError('PNG encoding differs from recorded output: ' + digest)
    return digest

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source')
    p.add_argument('target')
    args = p.parse_args()
    print(replay(args.source, args.target))
