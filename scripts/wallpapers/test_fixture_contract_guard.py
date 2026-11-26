"""Regression on the two native, rejected BASE fixtures; no approval or runtime export."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from render_fixture_manifest import compose
from fixture_contract_guard import validate, validate_sky

SCENES = ('zyrardow-kosciol', 'warszawa-pkin')


def cases(manifest):
    def changed(label, edit):
        m = copy.deepcopy(manifest)
        edit(m)
        return label, m
    return [
        changed('unsupported_blend', lambda m: m['layers'][0].update(blend='multiply')),
        changed('missing_blend', lambda m: m['layers'][0].pop('blend')),
        changed('unsupported_color_space', lambda m: m['canvas'].update(color_space='linear-sRGB')),
        changed('runtime_files', lambda m: m.update(runtime_files=['unexpected.png'])),
        changed('runtime_package', lambda m: m.update(runtime_package=['unexpected.png'])),
        changed('missing_runtime_exclusion', lambda m: m.pop('runtime_files')),
        changed('duplicate_role', lambda m: m['layers'][1].update(role=m['layers'][0]['role'])),
        changed('unknown_role', lambda m: m['layers'][0].update(role='arbitrary')),
        changed('duplicate_source', lambda m: m['layers'][1].update({k:m['layers'][0][k] for k in ('path','sha256','bytes')})),
        changed('boolean_z', lambda m: m['layers'][0].update(z=False)),
    ]


def run(root, out):
    out.mkdir(parents=True, exist_ok=True)
    report = {'production_ready':False, 'runtime_files':[], 'scene_results':[], 'synthetic_sky_tests':[]}
    for scene in SCENES:
        m = json.loads((root / f'assets/wallpapers/fixtures/{scene}/render_manifest.json').read_text())
        with TemporaryDirectory() as temp:
            stage = Path(temp)
            direct = Image.new('RGBA', (m['canvas']['width'], m['canvas']['height']))
            for layer in sorted(m['layers'], key=lambda x:x['z']):
                raw = (root / layer['source_path']).read_bytes()
                assert len(raw)==layer['bytes'] and hashlib.sha256(raw).hexdigest()==layer['sha256']
                p = stage / layer['path']
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(raw)
                with Image.open(p) as image:
                    direct.alpha_composite(image.convert('RGBA'))
            rendered, metadata = compose(stage,m)
            assert rendered.tobytes()==direct.tobytes()
            rendered.save(out / f'{scene}-fixture.png', compress_level=9)
            rejected = []
            for name,bad in cases(m):
                try:
                    compose(stage,bad)
                except ValueError as exc:
                    rejected.append({'case':name,'error':str(exc)})
                else:
                    raise AssertionError(f'{scene}: accepted {name}')
            report['scene_results'].append({'scene':scene,'verified_sources':metadata['verified_sources'],'exact_direct_rgba':True,'rejected':rejected})
    for alpha in (255, 254, 0):
        try:
            validate_sky(Image.new('RGBA',(2,2),(1,2,3,alpha)))
            accepted=True
        except ValueError:
            accepted=False
        assert accepted==(alpha==255)
        report['synthetic_sky_tests'].append({'alpha':alpha,'accepted':accepted})
    return report


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    r=run(a.root,a.out)
    (a.out/'report.json').write_text(json.dumps(r,indent=2)+'\n')
