#!/usr/bin/env python3
"""Replay two candidate-only wetness weights from verified ownership archives."""
import argparse, hashlib, io, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

SPECS = {
    'wisla': ('QA-20261211-Wisla-contact-conflict-V7a.zip', 'v7a-labels.png', 'c828396a1fe72a3a9d5684043816b120cb8f8ed955a632c975e028232b555f4c', [(2, .64), (3, .28)], '781ea656862e37c66a2c96eef1b90c105a9b04d898e9e7dca10b086a08c95d6c'),
    'mazowsze': ('QA-20261211-Mazowsze-road-material.zip', 'v2-labels.png', '9f1236f7e973d04646e8da2a036cff06f3d31d7f75049b2a0ec98d8e232cce65', [(4, .76)], 'a18a8298963e79f067db3de5176989a80501be8082496378f5a6720180da1c61'),
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name, (archive, member, expected_input, classes, expected_output) in SPECS.items():
        with zipfile.ZipFile(args.root / archive) as z:
            raw = z.read(member)
        if sha(raw) != expected_input:
            raise ValueError(f'{name}: ownership source hash mismatch')
        labels = np.array(Image.open(io.BytesIO(raw)))
        if labels.shape != (941, 1672) or labels.dtype != np.uint8:
            raise ValueError(f'{name}: invalid native label plane')
        weights = np.zeros(labels.shape, np.uint8)
        for label, cap in classes:
            mask = labels == label
            v = np.clip(distance_transform_edt(mask) / 5., 0, 1)
            v = v * v * (3 - 2 * v)
            weights[mask] = np.round(255 * cap * v[mask]).astype(np.uint8)
        buf = io.BytesIO()
        Image.fromarray(weights).save(buf, format='PNG', optimize=True)
        data = buf.getvalue()
        if sha(data) != expected_output:
            raise ValueError(f'{name}: encoded output differs; check Pillow/zlib versions')
        if not np.array_equal(np.array(Image.open(io.BytesIO(data))), weights):
            raise ValueError(f'{name}: PNG roundtrip mismatch')
        target = args.out / f'{name}-wetness-soft.png'
        with target.open('xb') as f:
            f.write(data)
        print(name, len(data), sha(data))

if __name__ == '__main__':
    main()
