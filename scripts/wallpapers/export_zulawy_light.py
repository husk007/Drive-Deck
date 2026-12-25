#!/usr/bin/env python3
"""Zulawy LIGHT: three panes of the brick farm building glow in the evening; faint light on the wall and turf beside them. The mill and the barn stay dark. No lamp can be seen, so there is no lamps_mask."""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
import repair_zulawy_base_v2 as R
from repair_zulawy_base_v2 import H, L, W, Y, g, poly

PANES = {'farm_1': (.95, [(279, 696), (284, 693), (298, 692), (303, 695), (303, 719), (279, 721)]), 'farm_2': (.85, [(376, 686), (381, 683), (395, 682), (400, 685), (400, 709), (376, 711)]), 'farm_gable': (.75, [(143, 697), (147, 694), (158, 694), (162, 697), (162, 717), (143, 718)]),
         'barn_1': (0, [(531, 649), (550, 648), (550, 668), (531, 669)]), 'barn_2': (0, [(603, 649), (623, 648), (623, 668), (603, 669)]), 'mill_low': (0, [(1003, 643), (1030, 643), (1030, 664), (1003, 664)]), 'mill_1': (0, [(1003, 533), (1026, 533), (1026, 568), (1003, 568)]), 'mill_2': (0, [(913, 443), (932, 443), (932, 478), (913, 478)]), 'mill_3': (0, [(1079, 361), (1092, 361), (1095, 394), (1082, 394)])}


def build():
    r = R.build(); c = r['base'][..., :3].astype(float); al = r['base'][..., 3] / 255.; lu = c @ L; ar = r['arch'][..., 3] / 255.; w, lit, per = np.zeros((H, W)), np.zeros((H, W)), {}
    for n, (v, p) in PANES.items():
        m = poly(p) * ar; q = m > .5; hi = np.percentile(lu[q], 86) if q.any() else 0; frame = np.clip((g(lu, .5) - hi) / 14, 0, 1) if n.startswith(('mill', 'barn')) else np.clip((lu - np.percentile(lu[q], 88)) / 16, 0, .8); leaves = np.clip((c[..., 1] - c[..., 2] - 24) / 10, 0, 1); m = m * (1 - frame) * (1 - leaves); m[m < .04] = 0; w = np.maximum(w, m); lit = np.maximum(lit, m * v); y, x = np.nonzero(m); per[n] = dict(level=v, bbox_xyxy=[int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1], mask_pixels=int((m > .3).sum()))
    ground = al * (1 - ar); fall = np.zeros((H, W))
    for x, y, v in ((291, 752, .95), (388, 738, .85), (152, 742, .7)): Yy = (Y - y) / 26.; Xx = (R.X - x) / 34.; fall += v * np.exp(-(Xx ** 2 + np.where(Yy < 0, 9, 1) * Yy ** 2))
    e = np.clip(1.1 * g(lit, 4.5) * ar + .30 * g(lit, 12) * ar + .30 * fall * ground, 0, .5) * (1 - np.minimum(w * 2, 1)); e[e < .012] = 0; gl = .34 * g(lit, 2.2) + .30 * g(lit, 10); gl[gl < .006] = 0
    return w, per, np.dstack([(c * [1.20, 1.0, .70] + [12, 7, 0]).clip(0, 245), e * al * 255]), np.dstack([np.broadcast_to([255., 206., 142.], (H, W, 3)), gl * 255])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--out', type=Path, default=Path('assets/wallpapers/scenes/region-zulawy')); ap.add_argument('--report', type=Path); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True); w, per, sf, gl = build()
    for n, v in dict(windows_mask=np.dstack([np.full((H, W, 3), 255.), w * 255]), light_on_surfaces=sf, light_glow=gl).items(): v = v.round().clip(0, 255).astype(np.uint8); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(a.out / f'{n}.png', optimize=True)
    print(json.dumps(per))
    if a.report: a.report.write_text(json.dumps({'windows': per, 'lamps': {}, 'surface_alpha_max': int(sf[..., 3].max())}))
