#!/usr/bin/env python3
"""Candidate-only water gate. Never promotes stages or substitutes for visual QA."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def visible_alpha(footprint, occluder):
    """Quantized straight alpha of water after an opaque/soft foreground mask."""
    f = np.asarray(footprint, dtype=np.uint32)
    o = np.asarray(occluder, dtype=np.uint32)
    if f.shape != o.shape or np.any(f > 255) or np.any(o > 255):
        raise ValueError('alpha shape or range mismatch')
    return ((f * (255 - o) + 127) // 255).astype(np.uint8)


def inspect_metadata(inventory, manifest):
    state = inventory['water']['state']
    if state not in ('present', 'absent', 'unverified') or not inventory['water'].get('evidence'):
        raise ValueError('water inventory must have a valid state and evidence')
    files = {Path(f.get('path', f.get('file', ''))).name for f in manifest.get('files', [])}
    findings = []
    if state == 'unverified':
        findings.append('SELECTED_FRAME_WATER_UNVERIFIED')
    elif state == 'absent':
        if {'water.png', 'water_mask.png'} & files:
            findings.append('WATER_ART_CONTRADICTS_INVENTORY')
        return findings
    if state == 'present':
        if 'water.png' not in files:
            findings.append('INDEPENDENT_WATER_ART_MISSING')
        if 'water_mask.png' not in files:
            findings.append('WATER_MASK_MISSING')
        elif manifest.get('water_mask_semantics') != 'complete_footprint':
            findings.append('COMPLETE_FOOTPRINT_NOT_ESTABLISHED')
        if not manifest.get('water_occlusion_evidence'):
            findings.append('LOCAL_WATER_OCCLUSION_NOT_ESTABLISHED')
    return findings


def verify_rgba(path, expected_sha256, size, white_mask=False):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_sha256:
        raise ValueError(f'SHA-256 mismatch: {path}')
    with Image.open(path) as im:
        if im.format != 'PNG' or im.mode != 'RGBA' or im.size != tuple(size):
            raise ValueError(f'wrong PNG mode or native size: {path}')
        im.load()
        pixels = np.array(im)
    if white_mask and np.any(pixels[..., :3][pixels[..., 3] > 0] != 255):
        raise ValueError(f'nonwhite active mask pixels: {path}')
    return pixels


def inspect_pixels(water, footprint, occluder, visible):
    """Inputs are already checked registered RGBA arrays. Occluder is water-local."""
    if len({a.shape for a in (water, footprint, occluder, visible)}) != 1:
        raise ValueError('native registration mismatch')
    f, o, v = (a[..., 3] for a in (footprint, occluder, visible))
    expected = visible_alpha(f, o)
    return {
        'footprint_pixels': int(np.count_nonzero(f)),
        'hidden_water_pixels': int(np.count_nonzero((f > 0) & (o == 255))),
        'water_alpha_mismatches': int(np.count_nonzero(water[..., 3] != f)),
        'visible_alpha_mismatches': int(np.count_nonzero(np.abs(v.astype(int) - expected.astype(int)) > 1)),
        'opaque_occluder_leaks': int(np.count_nonzero((o == 255) & (v != 0))),
        'empty_footprint': not bool(np.any(f)),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('inventory', type=Path)
    p.add_argument('manifest', type=Path)
    p.add_argument('--pixel-inputs', type=Path, help='JSON: native size and four path/SHA-256 pairs')
    args = p.parse_args()
    inv = json.loads(args.inventory.read_text())
    man = json.loads(args.manifest.read_text())
    result = {'scene_id': man['scene_id'], 'metadata_findings': inspect_metadata(inv, man),
              'pixel_checks': None, 'production_approved': False}
    if args.pixel_inputs:
        spec = json.loads(args.pixel_inputs.read_text())
        arrays = []
        for role in ('water', 'footprint', 'occluder', 'visible'):
            entry = spec[role]
            arrays.append(verify_rgba(entry['path'], entry['sha256'], spec['size'], role != 'water'))
        result['pixel_checks'] = inspect_pixels(*arrays)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
