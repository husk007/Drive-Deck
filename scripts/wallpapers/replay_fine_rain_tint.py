#!/usr/bin/env python3
"""Export two diagnostic day-tint candidates from the recovered native art.
No new geometry, alpha gain, runtime installation or production promotion.
Run in a checkout: python scripts/wallpapers/replay_fine_rain_tint.py --root . --output /tmp/rain-tints
"""
from pathlib import Path
import argparse
import hashlib
import io
import sys
from PIL import Image

SOURCE = 'assets/wallpapers/candidates/recovered-qa-2026-11-27/rain/rain-fine-fixture.png'
SOURCE_SHA = 'd794deeed150ced091839a05ee5112e6842f3c8368732f3dfced77e75a0031ff'
TINTS = {'tint-mid': (125, 143, 159), 'tint-dark': (75, 94, 112)}


def export(source, output, optimize, check_file):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError('Pinned source SHA-256 mismatch')
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        if im.mode != 'RGBA' or im.size != (1672, 941):
            raise ValueError('Wrong source canvas or mode')
        original = im.copy()
    output.mkdir(parents=True, exist_ok=True)
    for name, rgb in TINTS.items():
        path = output / (name + '.png')
        if path.exists():
            raise FileExistsError(path)
        candidate = Image.new('RGBA', original.size)
        candidate.putdata([(*rgb, a) if a else (r, g, b, a)
                           for r, g, b, a in original.getdata()])
        assert candidate.getchannel('A').tobytes() == original.getchannel('A').tobytes()
        stream = io.BytesIO()
        candidate.save(stream, format='PNG', compress_level=6)
        final, _ = optimize(stream.getvalue())
        path.write_bytes(final)
        result = check_file(output.resolve(), path.name, None, original.size, False)
        if result['errors']:
            raise ValueError(result)
        print(name, len(final), hashlib.sha256(final).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root / 'scripts/wallpapers'))
    from audit_assets import check_file
    from optimize_png_idat import optimize
    export(root / SOURCE, args.output, optimize, check_file)


if __name__ == '__main__':
    main()
