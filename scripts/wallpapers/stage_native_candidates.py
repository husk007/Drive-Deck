#!/usr/bin/env python3
"""Validate exact candidate bundle; stage only new files or verify a Git revision.
No automatic commit, push, status promotion, recompression, or runtime writes.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import zipfile

PREFIX = 'assets/wallpapers/candidates/shared-native-transport-v1/'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load(bundle, manifest):
    m = json.loads(manifest.read_text(encoding='utf-8'))
    if m['candidate_only'] is not True or m['production_ready'] is not False:
        raise ValueError('Not a candidate-only manifest')
    if digest(bundle.read_bytes()) != m['bundle_sha256']:
        raise ValueError('Bundle SHA-256 mismatch')
    data = {}
    with zipfile.ZipFile(bundle) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != {r['path'] for r in m['files']}:
            raise ValueError('Unexpected or duplicate archive entries')
        for r in m['files']:
            p = r['path']
            if not p.startswith(PREFIX) or '..' in PurePosixPath(p).parts or '\\' in p or not p.endswith('.png'):
                raise ValueError('Invalid candidate destination: ' + p)
            raw = z.read(p)
            if len(raw) != r['bytes'] or digest(raw) != r['sha256']:
                raise ValueError('File integrity failure: ' + p)
            data[p] = raw
    return data


def stage(root, data):
    root = root.resolve()
    for p, raw in data.items():
        dest = root / p
        if not dest.resolve().is_relative_to(root) or any(x.is_symlink() for x in [dest, *dest.parents] if x != root):
            raise ValueError('Unsafe destination: ' + p)
        if dest.exists() and dest.read_bytes() != raw:
            raise FileExistsError('Refusing to overwrite different bytes: ' + p)
    for p, raw in data.items():
        dest = root / p
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            with dest.open('xb') as f:
                f.write(raw)
        if dest.read_bytes() != raw:
            raise IOError('Filesystem readback failed: ' + p)


def verify(root, commit, data):
    sha = subprocess.check_output(['git', '-C', str(root), 'rev-parse', '--verify', commit + '^{commit}']).decode().strip()
    for p, raw in data.items():
        actual = subprocess.check_output(['git', '-C', str(root), 'show', sha + ':' + p])
        if actual != raw or digest(actual) != digest(raw):
            raise IOError('Git revision readback failed: ' + p)
    return sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('bundle', type=Path)
    p.add_argument('manifest', type=Path)
    p.add_argument('--root', type=Path, required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--stage', action='store_true')
    g.add_argument('--verify-commit')
    a = p.parse_args()
    data = load(a.bundle, a.manifest)
    sha = None
    if a.stage:
        stage(a.root, data)
    else:
        sha = verify(a.root, a.verify_commit, data)
    print(json.dumps({'files': len(data), 'bytes': sum(map(len, data.values())), 'candidate_only': True, 'commit': sha, 'result': 'PASS'}))


if __name__ == '__main__':
    main()
