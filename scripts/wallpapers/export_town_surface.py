#!/usr/bin/env python3
"""Shared tools for the SURFACE stage of the town scenes: lying snow and wettability, registered to the frozen BASE.

The snow is the project's own material: relief in metres on the scene's ground plane, lit like BASE, and caps drawn on the
up-facing edges of the real layers. No falling flakes, no snow on vertical walls. No outside pixels.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from export_mszczonow_trunks import H, W, L, ss

SHADE, LIGHT = np.array([168., 182., 206.]), np.array([243., 246., 250.])
Y, X = np.mgrid[0:H, 0:W].astype(float)


def noise(shape, sig, seed):
    n = ndi.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), sig, mode='wrap'); return n / n.std()


def poly(pts, n=4):
    im = Image.new('L', (W * n, H * n)); ImageDraw.Draw(im).polygon([(x * n, y * n) for x, y in pts], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) / 255.


def cap(pts, t, seed, under=.8, n=4):
    """Snow lying on a ledge: pts is the top edge of the ledge, t the depth in px. Rounded ends, uneven top. Returns alpha and shade."""
    p = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.linspace(0, d[-1], max(8, int(d[-1] * 2))); x, y = np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])
    e = np.minimum(s, d[-1] - s); wob = np.clip(noise((len(s) + 400,), 9, seed)[:len(s)], -1.6, 1.6)
    h = t * np.sqrt(np.clip(e / (1.1 * t), 0, 1)) * (1 + .14 * wob); a = poly(list(zip(x, y + under)) + list(zip(x[::-1], (y - h)[::-1])), n)
    top = np.interp(X[0], x, y - h) if x[-1] > x[0] else np.interp(X[0], x[::-1], (y - h)[::-1])
    return a, 1 - .55 * np.clip((Y - top) / (t + under), 0, 1) ** 1.4


def merge(o, a, s):
    """Collect patches as (alpha, shade); the later one lies on top."""
    A, S = o; n = a + A * (1 - a); return n, np.where(n > 1e-3, (s * a + S * A * (1 - a)) / np.maximum(n, 1e-3), S)


def paint(o):
    A, S = o; S = np.clip(S, 0, 1.03)[..., None]; g = noise((H, W), .6, 5)[..., None]; c = SHADE * (1 - S) + LIGHT * S + 1.1 * g; A = np.where(A < .02, 0, A)
    return np.dstack([np.where(A[..., None] > 0, c, 0), A * 255]).clip(0, 255)


def rim(a, t, solid=1):
    """Up-facing edge of a silhouette: inside a, but outside it t px higher. Upright sides never qualify."""
    q = ndi.grey_opening(a, (solid, solid)) if solid > 1 else a; up = np.zeros_like(q); up[t:] = q[:-t]; return np.clip(q - up, 0, 1)


def clumps(rgba, lo, hi, sig=3.0):
    """Snow resting on the boughs of an evergreen: where the foliage itself faces the light, denser at the top of each tuft."""
    a = rgba[..., 3] / 255.; lu = rgba[..., :3] @ L; f = np.maximum(ndi.gaussian_filter(a, sig), .05); loc = ndi.gaussian_filter(lu * a, sig) / f; dev = lu - loc
    up = np.zeros_like(lu); up[2:] = lu[:-2]; d = dev / (np.sqrt(ndi.gaussian_filter(dev ** 2 * a, 12) / np.maximum(ndi.gaussian_filter(a, 12), .05)) + 3) + .35 * np.clip((lu - up) / 14, -1, 1)
    return a * ss(lo, hi, ndi.gaussian_filter(d, .55)), .80 + .12 * np.clip(d, -1.5, 1.5)


class Ground:
    """Flat ground seen from eye height: metres for each pixel below the horizon."""
    def __init__(s, horizon, eye, f, cx=W / 2):
        s.f, s.h, s.eye, s.cx = f, horizon, eye, cx; s.z = f * eye / np.maximum(Y - horizon, 2.); s.x = (X - cx) * s.z / f; s.step = s.z ** 2 / (f * eye)
    def depth(s, cm): return cm / 100. * s.f / s.z                                     # px height of a vertical cm at that ground row
    def at(s, x, y): z = s.f * s.eye / max(y - s.h, 2.); return (x - s.cx) * z / s.f, z
    def field(s, lam, seed):
        """Isotropic relief of wavelength lam in metres, faded out where one row covers more than it."""
        n = noise((768, 768), 5, seed); k = 24. / lam; v = ndi.map_coordinates(n, [s.z * k, s.x * k], order=1, mode='wrap'); return v * ss(.55, .20, s.step / lam)
    def relief(s, seed, octaves=((3.2, .055), (1.1, .035), (.42, .018))):
        """Slope towards the light (upper left, slightly behind the viewer), as in BASE."""
        o = 0
        for i, (lam, amp) in enumerate(octaves): o = o + amp / .055 * (s.field(lam, seed + i) - s.shifted(lam, seed + i))
        return o
    def shifted(s, lam, seed):
        n = noise((768, 768), 5, seed); k = 24. / lam; v = ndi.map_coordinates(n, [s.z * k - 4, s.x * k + 5], order=1, mode='wrap'); return v * ss(.55, .20, s.step / lam)
    def track(s, pts, half):
        """Closeness (1 inside, 0 outside) to a path given by image points on the ground."""
        q = [s.at(*p) for p in pts]; d = np.full((H, W), 1e9)
        for (x0, z0), (x1, z1) in zip(q, q[1:]):
            t = np.clip(((s.x - x0) * (x1 - x0) + (s.z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); d = np.minimum(d, np.hypot(s.x - x0 - t * (x1 - x0), s.z - z0 - t * (z1 - z0)))
        return ss(half * 1.25, half * .75, d + .12 * s.field(.9, 77))


def raise_up(m, t):
    """Ground snow has depth: its far edge climbs t px (map) over whatever stands behind it."""
    o = m.copy()
    for k in range(1, int(np.ceil(t.max())) + 1): o[:-k] = np.maximum(o[:-k], m[k:] * np.clip(t[k:] - k + 1, 0, 1))
    return o
