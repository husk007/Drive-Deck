#!/usr/bin/env python3
"""Bialystok, Branicki Palace BASE V3: V2 with the roofs in dark grey sheet metal and clean cupola edges. No generation, no photo pixels.

Compared with the city trail photo of the garden front (looked at only): the main roofs are graphite, only the two cupolas are green.
Alpha, geometry and layer ownership stay exactly as in V2.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from repair_bialystok_base_v2 import H, W, X, Y, build as v2, lum, mix, poly

ROOF = [(560, 345), (566, 338), (594, 325), (640, 325), (700, 329), (722, 318), (860, 318), (978, 317), (1000, 329), (1052, 336), (1070, 326), (1095, 326), (1135, 342), (1146, 348), (1146, 361), (560, 361)]
# cupolas with their drums stand behind the roofs of the wings: they keep the green patina
DRUMS = [[(606, 230), (684, 230), (684, 329), (678, 344), (656, 344), (640, 335), (620, 327.6), (606, 327.6)], [(1012, 230), (1092, 230), (1092, 330), (1073, 330.5), (1060, 337), (1047, 344), (1028, 344), (1028, 332), (1012, 332)]]


def build():
    m, own, wm = v2(); o = m[..., :3].astype(np.float32); a = m[..., 3]; pal = (own == 2).astype(np.float32); g = np.clip((o[..., 1] - o[..., 0] - 6) / 12, 0, 1)
    drum = np.maximum(poly(DRUMS[0], .4), poly(DRUMS[1], .4)); roof = poly(ROOF, .4) * (1 - drum) * g * pal; l = lum(o); lo = cv2.GaussianBlur(l[..., 0], (0, 0), 6)[..., None]
    o = mix(o, np.clip(78 + (lo - 96) * .45 + (l - lo) * .95, 18, 170) * np.array([.985, 1.02, 1.0], np.float32), roof)
    top = pal * (Y < 362); blue = np.clip(o[..., 2] - np.maximum(o[..., 1] * .96, o[..., 0]), 0, None) * top; o[..., 2] -= blue                     # violet rim left by the key
    out = m.copy(); out[..., :3] = o.round().clip(0, 255); out[a == 0] = 0; return out, own, wm


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, required=True); q = ap.parse_args(); q.out.mkdir(parents=True, exist_ok=True); m, own, _ = build(); old, _, _ = v2()
    Image.fromarray(m).save(q.out / 'master.png', optimize=True); print(json.dumps({'alpha_changed': int((m[..., 3] != old[..., 3]).sum()), 'rgb_changed_pixels': int((m != old).any(-1).sum())}))
