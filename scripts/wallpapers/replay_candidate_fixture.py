#!/usr/bin/env python3
"""Replay explicitly rejected BASE candidates through the existing fixture compositor.
Never writes to the checkout or creates a runtime package. Requires Pillow.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from render_fixture_manifest import compose, inside
from audit_assets import check_file


def replay(root, manifest):
    if manifest.get('kind') != 'fixture' or manifest.get('production_ready') is not False or manifest.get('runtime_files') != []:
        raise ValueError('Not an explicitly non-runtime fixture')
    scene = manifest['scene_id']
    prefix = 'assets/wallpapers/candidates/field-batch-v1/' + scene + '/'
    roles = ['terrain_far', 'terrain_near', 'architecture']
    layers = sorted(manifest['layers'], key=lambda x: x['z'])
    if [x['role'] for x in layers] != roles:
        raise ValueError('Unexpected BASE layer roles/order')
    size = (manifest['canvas']['width'], manifest['canvas']['height'])
    with TemporaryDirectory() as tmp:
        staged = Path(tmp)
        checks = []
        for layer in layers:
            name = layer['role'] + '.png'
            if layer.get('source_path') != prefix + name or layer.get('path') != 'assets/wallpapers/fixtures/' + scene + '/inputs/' + name:
                raise ValueError('Unexpected source or staging path')
            if layer.get('transform') != 'identity' or layer.get('source_size') != list(size):
                raise ValueError('Only native identity layers allowed')
            source = inside(root, layer['source_path'])
            q = check_file(root, layer['source_path'], layer, size, False)
            if q['errors']:
                raise ValueError(str(q['errors']))
            checks.append(q)
            target = inside(staged, layer['path'])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
        preview, report = compose(staged, manifest)
        report['candidate_sources'] = checks
        report['runtime_files'] = []
        return preview, report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    root = args.root.resolve(strict=True)
    out = args.out.resolve()
    if out.is_relative_to(root):
        raise ValueError('QA output must be outside source checkout')
    preview, report = replay(root, json.loads(args.manifest.read_text()))
    out.mkdir(parents=True, exist_ok=False)
    preview.save(out / 'native.png')
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
