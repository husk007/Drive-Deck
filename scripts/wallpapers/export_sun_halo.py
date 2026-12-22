#!/usr/bin/env python3
"""Sun halo V2: the V1 colour family with a falloff without the visible rim of V1, 1024x1024, no disc. Dithered alpha, zero on the border."""
import sys
import numpy as np
from PIL import Image

N = 1024; y, x = (np.mgrid[:N, :N] - (N - 1) / 2) / (N / 2); r = np.hypot(x, y)
a = .92 * np.exp(-(r / .085) ** 1.5) + .34 * np.exp(-(r / .24) ** 1.25) + .16 * np.exp(-(r / .52) ** 1.6); w = np.clip((1 - r) / .55, 0, 1); a = np.clip(a, 0, .97) * w * w * (3 - 2 * w)
t = np.clip(r / .55, 0, 1)[..., None] ** .7; rgb = np.array([255, 251, 234.]) * (1 - t) + np.array([255, 226, 178.]) * t
q = np.floor(a * 255 + np.random.default_rng(3).random(a.shape)) * (a > 1e-4); q[[0, -1]] = 0; q[:, [0, -1]] = 0
Image.fromarray(np.dstack([rgb, q]).round().clip(0, 255).astype(np.uint8)).save(sys.argv[1], optimize=True)
