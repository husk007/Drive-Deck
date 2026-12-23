#!/usr/bin/env python3
"""Lodz Manufaktura SPRING, SUMMER, AUTUMN: foliage of the shrubs in the four planters, the only plants in the frame. WINTER keeps the bare twigs of TRUNKS.

Leaves: photographed lime foliage (ImreKiss, "Tilia cordata, Lipa2009.jpg", Wikimedia Commons, CC BY 3.0), cut into small clumps as in export_hiellego_seasons.py.
Order: BASE main, trunks_front, crowns_<season>_front, BASE front.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from export_hiellego_seasons import ball, down
from export_lodz_trunks import SHRUBS
from export_mszczonow_trunks import H, W, over, save, ss
from export_town_seasons import crown, noise, season

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--photo', type=Path, required=True); ap.add_argument('--out', type=Path); a = ap.parse_args(); o = a.out or a.scene; o.mkdir(parents=True, exist_ok=True)
    sp = crown(Image.open(a.photo)); y, x = np.mgrid[0:H, 0:W] + .5; front = np.asarray(Image.open(a.scene / 'occlusion_front.png'))[..., 3] / 255.; full = np.zeros((H, W, 4)); shade = np.ones((H, W))
    for n, (cx, rim, w, h, flip, _) in enumerate(SHRUBS.values()):
        for dx, dy, k in ((-.21, .41, .60), (.22, .43, .58), (.01, .56, .72)):       # three overlapping tufts, the middle one in front and higher
            b, z = ball(sp, w * k, h * k * 1.12, .10 + .0009 * w, 1100 + 7 * n + int(100 * dx)); full = over(full, down(b[:, ::-1] if flip else b, z, cx + dx * w, rim - h * dy))
        near = abs(x - cx) < w; shade = np.where(near, 1 - .34 * ss(rim - .42 * h, rim, y), shade); full[..., 3] *= np.where(near, 1 - ss(rim - .30 * h, rim - .06 * h, y + .10 * h * noise((H, W), (1.5, 2.5), 1190 + n)), 1)       # stems stay open at the foot
    full[..., :3] *= shade[..., None]; full[..., 3] *= 1 - front; air = noise((H, W), 1.4, 1121) + .5 * noise((H, W), 3.5, 1122); box = {}
    for i, s in enumerate(('spring', 'summer', 'autumn')):
        v = season(full, s, 1130 + i, (.1, .1, .25)[i]); v[..., :3] *= dict(spring=1.02, summer=1.02, autumn=.98)[s]; v[..., 3] *= ss(*dict(spring=(-.8, .2), summer=(-2.2, -1.2), autumn=(-1.1, -.1))[s], air); save(v, o / f'crowns_{s}_front.png'); box[s] = Image.open(o / f'crowns_{s}_front.png').getbbox()
    print(json.dumps(box))
