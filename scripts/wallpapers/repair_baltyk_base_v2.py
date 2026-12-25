#!/usr/bin/env python3
"""Baltyk, beach and dunes of the Slowinski National Park BASE V2: repair of the project's own master. No generation, no outside pixels.

1. Magenta key -> true alpha; rim colours come from clean pixels behind the edge (sea horizon, distant shore, pine crowns).
2. Marram grass lifted off the dunes with its own alpha; continuous sand (level from around, ripples from beside) lies under it. Only the fringe seen against the forest stays in BASE.
3. Sand to pale quartz tone, pink cast out.
4. Pine tips: grey, lilac and acid specks of the key turned back into needles; the bright block at the end of the coast fades into the horizon.
Planes: back = pine forest and distant shore, main = sea, beach and dunes, front = near dune with ripples. near covers far.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[2]; SRC = REPO / 'assets/wallpapers/candidates/region-baltyk-v1/source_master.png'
H, W = 941, 1672; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); L = np.array([.299, .587, .114], np.float32); g = ndi.gaussian_filter
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
CREST = [(686, 424), (783, 426), (900, 428), (960, 431), (1000, 434), (1060, 437), (1100, 439), (1157, 434), (1200, 435), (1240, 438), (1280, 448), (1340, 456), (1383, 464), (1433, 468), (1480, 474), (1527, 480), (1550, 475), (1583, 470), (1672, 467)]      # foot of the forest = top of the dunes
RIDGE = [(400, 946), (470, 934), (548, 906), (600, 880), (680, 852), (745, 822), (800, 805), (870, 806), (945, 816), (985, 796), (1040, 768), (1100, 744), (1160, 724), (1222, 704), (1300, 694), (1380, 688), (1440, 686), (1500, 668), (1560, 654), (1620, 652), (1672, 650)]      # top of the near dune


def noise(s, seed):
    v = g(np.random.default_rng(seed).normal(size=(H, W)), s); return (v / v.std()).astype(np.float32)


def fill(c, ok, s):
    """Level of the clean pixels around, from near to far."""
    o, w = np.zeros_like(c), np.zeros((H, W), np.float32)
    for k in s: a = g(ok * 1., k); v = np.dstack([g(c[..., i] * ok, k) for i in range(3)]) / np.maximum(a, 1e-4)[..., None]; t = np.minimum(ss(.05, .30, a), 1 - w); o += v * t[..., None]; w += t
    return o / np.maximum(w, 1e-3)[..., None]


def build():
    c = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); key = np.median(c[:300].reshape(-1, 3), 0)
    # alpha: share of the key colour in each rim pixel
    m = np.minimum(c[..., 0], c[..., 2]) - c[..., 1]; al = 1 - np.clip((m - 6) / (key[0] - key[1] - 14), 0, 1); al = np.where(Y > 500, 1, al); solid = al > .97; lab, _ = ndi.label(solid); solid = lab == np.bincount(lab[lab > 0]).argmax(); al = np.where(ndi.binary_dilation(solid, iterations=3), al, 0); al[al < .03] = 0
    sea = X < 692; al = np.where(sea, np.clip(Y - 423.6, 0, 1), al); deep = np.where(sea, Y > 429, ndi.binary_erosion(solid, iterations=1) & (m < 8)); rim = (al > 0) & ~deep & (Y < 500); j = ndi.distance_transform_edt(~deep, return_distances=False, return_indices=True); c = np.where(rim[..., None], c[j[0], j[1]], c); haze = ndi.gaussian_filter1d(c[429:433].mean(0), 14, axis=0); k = (ss(431, 427, Y) * sea)[..., None]; c = c * (1 - k) + (haze[None] + 1.2 * noise((.6, 5), 9)[..., None]) * k
    spill = np.clip(np.minimum(c[..., 0], c[..., 2]) - c[..., 1], 0, None) * (Y < 432) * ((X > 1250) | (Y < 424)); c[..., 0] -= spill; c[..., 2] -= spill
    tip = np.clip((Y + 14 - np.interp(X[0], *zip(*CREST))[None]) * -1, 0, 1) * (X > 760) * ss(26, 14, Y - np.argmax(al > .5, 0)[None]); t = c @ L; odd = np.clip(ss(3, -3, c[..., 1] - np.maximum(c[..., 0], c[..., 2])) + ss(72, 100, t) + ss(26, 44, c[..., 1] - (c[..., 0] + c[..., 2]) / 2), 0, 1) * tip      # grey, lilac and acid specks in the crowns
    c = c * (1 - odd[..., None]) + (np.minimum(t, 40 + .22 * t)[..., None] * np.array([.98, 1.08, .66])) * odd[..., None]
    end = ss(790, 700, X) * (X >= 692) * (Y < 425.5); c = c * (1 - end[..., None]) + np.array([90, 114, 132]) * end[..., None]; al = np.where((X >= 692) & (Y < 423.6), al * ss(690, 735, X), al)      # the coast thins out into the horizon
    lu = c @ L
    # sea and wet film against the sand
    q = g(c[..., 2] - c[..., 0], (.8, 1.2)); water = (q > -13) & (Y > 423) & (X < 850) & (Y > 424 + .0 * X); lab, _ = ndi.label(water); water = ndi.binary_fill_holes(lab == lab[600, 60]); water = ndi.binary_opening(ndi.binary_closing(np.pad(water, 9, mode='edge'), np.ones((3, 5))), np.ones((2, 5)))[9:-9, 9:-9]; lab, _ = ndi.label(water); water = lab == lab[600, 60]; water &= al > .5
    # dunes against the forest: light warm sand and straw in front of dark wood, searched close to the traced line
    top = np.interp(X[0], *zip(*CREST)); sandy = ss(66, 104, g(lu, .5) + .9 * np.clip(g(c[..., 0] - c[..., 2], .7) - 22, 0, 40)); up = Y - top[None]; r = np.interp(X[0], [686, 900, 1100, 1300, 1672], [2, 3, 6, 9, 12])[None]
    near = np.where(up > r, 1, np.where(up < -r * 1.2, 0, sandy * ss(-1.2, -.5, up / r))); near = np.maximum(near, ss(.35, .9, up / r)); near = np.where(X < 692, 1, near); near = np.where((X >= 692) & (X < 800) & (Y > 424), 1, near); near = near * al; hole = g(near, (2.5, 1)); near = np.where((up > 0) & (hole > .85), al, near)
    # marram grass
    e = c[..., 1] - (c[..., 0] + c[..., 2]) / 2; ground = (near > .9) & ~water; sand0 = fill(c, ground & (g(e, 1) < 3.0), (5, 14, 40)); e0 = sand0[..., 1] - (sand0[..., 0] + sand0[..., 2]) / 2; drop = sand0 @ L - lu; warm = ((c[..., 0] + c[..., 1]) / 2 - c[..., 2]) / np.maximum(lu, 30) - ((sand0[..., 0] + sand0[..., 1]) / 2 - sand0[..., 2]) / np.maximum(sand0 @ L, 30)
    s = np.maximum(e - e0 - 1.5, 0) + 45 * np.maximum(warm - .03, 0) + .10 * np.clip(drop - 9, 0, 60); zone = (up > -14) & (X > 380) & (X + 1.35 * (Y - 424) > 890 + 0 * X); seed = g(s, 1.4) > 2.6; lab, n = ndi.label(ndi.binary_dilation(seed, iterations=2)); big = np.bincount(lab.ravel()) > 60; big[0] = False; core = big[lab] & zone & ground; 
    big_ = Y > 575; wide = ndi.binary_dilation(core & big_, iterations=8, structure=np.ones((3, 3))) & ndi.binary_dilation(core & big_, structure=np.ones((13, 1))); halo = g((core & big_) * 1., (17, 22)) > .012; thin = halo & zone & ground & (g(ndi.median_filter(lu, 13) - lu, .6) > 3.2) & (g(e - e0, 1.2) > .2); thin = np.bincount((lb := ndi.label(ndi.binary_dilation(thin))[0]).ravel())[lb] * (lb > 0) > 26
    core0, core = core, core | thin; reach = (ndi.binary_dilation(core, iterations=3) | wide) & zone & (near > .5); s = np.maximum(s, thin * 3.)
    clean = ground & ~ndi.binary_dilation(core, iterations=4) & ~(big_ & (g(core0 * 1., (9, 14)) > .03)); low = fill(c, clean, (4, 9, 22, 60)); hp = c - np.dstack([g(c[..., i], 5) for i in range(3)]); hp *= clean[..., None]; tex = np.zeros_like(c); got = np.zeros((H, W), bool)
    for dy, dx in ((0, 70), (14, -60), (26, 24), (0, -120), (34, -90), (46, 60), (10, 150), (60, 0), (60, 130), (-24, -30), (80, -60)):      # ripples of the nearest clean sand
        v, k = np.roll(hp, (-dy, -dx), (0, 1)), np.roll(clean, (-dy, -dx), (0, 1)); t = ~got & k & (Y + dy < H) & (Y + dy >= 0) & (X + dx >= 0) & (X + dx < W); tex[t] = v[t]; got |= t
    sand = low + tex * .9; w = np.clip(np.maximum(g(ndi.binary_dilation(core, iterations=3) * 1., 1.2) * 1.15, big_ * ss(.03, .12, g(core0 * 1., (9, 14)))), 0, 1)[..., None]; bare = c * (1 - w) + sand * w
    diff = np.abs(c - sand).max(2); ref = ndi.maximum_filter(g(diff, 1.) * reach, (9, 7)); a = np.clip((np.maximum(s * 3.2, diff * ss(1.5, 6, g(s, 1.1))) - 3) / np.clip(.62 * ref, 13, 48), 0, 1) * reach * w[..., 0]; a = np.where(a < .05, 0, a); lab, _ = ndi.label(a > .22, np.ones((3, 3))); n = np.bincount(lab.ravel()); n[0] = 0; a = a * np.clip(g(ndi.binary_dilation(n[lab] > np.interp(Y, [440, 560, 700], [6, 14, 34])) * 1., .5) * 1.3, 0, 1); a = np.where(a < .05, 0, a); blade = np.clip((c - (1 - a[..., None]) * bare) / np.maximum(a, .22)[..., None], 0, 235)
    edge = ss(2, -1, up) ; a = a * (1 - edge); bare = bare * (1 - edge[..., None]) + c * edge[..., None]      # fringe against the forest stays in BASE
    # tone: quartz sand, sea and forest unchanged
    dry = (g((ground | (up > r)) & ~water, 1.0) * np.maximum(ss(700, 790, X), Y > 431))[..., None] * (up > -3)[..., None]; t = bare @ L; pale = np.dstack([t * 1.085 + 6, t * 1.0 + 7, t * .885 + 8]); k = ss(30, 14, np.abs((bare[..., 0] - bare[..., 2]) - .24 * t))[..., None]; bare = bare * (1 - .75 * dry * k) + (pale * .6 + bare * .4) * .75 * dry * k
    # near dune
    ry = np.interp(X[0], *zip(*RIDGE)); ry[X[0] < 400] = 960; front = np.clip(Y - ry[None] + .5 + 1.2 * noise((1, 8), 5), 0, 1); front = g(front, (.7, .4)) * (al >= 1)
    # forest and shore continue a little under the dunes
    ok = (near < .05) & (al > .97); jj = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True); mir = np.clip(2 * jj[0] - Y - 1, 0, H - 1).astype(int); src = np.where(ok[mir, X.astype(int)][..., None], c[mir, X.astype(int)], c[jj[0], jj[1]]); far = np.where((near > 0)[..., None], src, c)
    rgba = lambda v, q: np.dstack([np.clip(v, 4, 246), q * 255]).round().clip(0, 255).astype(np.uint8); F = rgba(far, al * (up < 26) * (X >= 692)); part = (near > .04) & (near < .96); fg = np.where(part[..., None], np.clip((bare - (1 - near[..., None]) * far) / np.maximum(near, .3)[..., None], 0, 246), bare); N = rgba(fg, near)
    F[F[..., 3] == 0] = 0; N[N[..., 3] == 0] = 0; im = Image.fromarray(F); im.alpha_composite(Image.fromarray(N)); B = np.array(im); B[B[..., 3] == 0] = 0
    return dict(base=B, far=F, near=N, occ=dict(back=F[..., 3] / 255., main=near, front=front), water=water, grass=a, blade=blade, up=up, ridge=ry, top=top, raw=c, al=al)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); r = build(); a = r['base'][..., 3]; Image.fromarray(r['base']).save(q.out / 'master.png', optimize=True)
    print(json.dumps({'first_visible_row': int(np.where(a.max(1) > 0)[0][0]), 'transparent': int((a == 0).sum()), 'partial': int(((a > 0) & (a < 255)).sum()), 'water_px': int(r['water'].sum()), 'grass_px': int((r['grass'] > .3).sum())}))
