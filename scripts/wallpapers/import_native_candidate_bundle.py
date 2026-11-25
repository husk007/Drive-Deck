#!/usr/bin/env python3
"""Stage exact candidate bytes from the native handoff; never commit or push."""
import argparse, hashlib, json, subprocess, zipfile
from pathlib import Path, PurePosixPath

PREFIX = 'assets/wallpapers/candidates/shared-native-handoff-v1/'
MANIFEST = PREFIX + 'manifest.json'

def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args])

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('bundle', type=Path)
    p.add_argument('--root', type=Path, default=Path('.'))
    p.add_argument('--verify-ref', help='Check exact bytes at a fetched commit/ref instead of staging')
    a = p.parse_args(); root = a.root.resolve()
    with zipfile.ZipFile(a.bundle) as z:
        if len(z.namelist()) != len(set(z.namelist())):
            raise SystemExit('Duplicate archive entry')
        mb = z.read(MANIFEST); m = json.loads(mb)
        if m.get('candidate_only') is not True or m.get('production_ready') is not False:
            raise SystemExit('Not a candidate-only bundle')
        files = {MANIFEST: mb}
        for e in m['assets']:
            path = e['path']; q = PurePosixPath(path)
            if not path.startswith(PREFIX) or q.is_absolute() or '..' in q.parts or str(q) != path or path in files or '\\' in path or e.get('production_ready') is not False or e.get('candidate') is not True:
                raise SystemExit('Invalid candidate path or status: ' + path)
            data = z.read(path)
            if len(data) != e['bytes'] or digest(data) != e['sha256']:
                raise SystemExit('Hash mismatch: ' + path)
            files[path] = data
    if a.verify_ref:
        for path, data in files.items():
            remote = git(root, 'show', a.verify_ref + ':' + path)
            if remote != data or digest(remote) != digest(data):
                raise SystemExit('Readback mismatch: ' + path)
        print(f'PASS: {len(files)} exact files at {a.verify_ref}'); return
    if git(root, 'branch', '--show-current').strip() != b'main' or git(root, 'status', '--porcelain'):
        raise SystemExit('Require clean main checkout')
    if git(root, 'rev-parse', 'HEAD') != git(root, 'rev-parse', 'origin/main'):
        raise SystemExit('Fetch origin/main and synchronize first')
    b = json.loads(git(root, 'show', 'HEAD:docs/wallpapers/BACKLOG.json'))
    if b.get('active_run') or any(t.get('status') == 'IN_PROGRESS' for t in b['tasks']):
        raise SystemExit('Active production lease; do not import')
    for path, data in files.items():
        dest = root / path
        if not dest.resolve().is_relative_to(root) or any(x.is_symlink() for x in [dest, *dest.parents] if x != root.parent):
            raise SystemExit('Unsafe path: ' + path)
        if dest.exists() and dest.read_bytes() != data:
            raise SystemExit('Refuse overwrite: ' + path)
    for path, data in files.items():
        dest = root / path; dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists(): dest.write_bytes(data)
        if dest.read_bytes() != data: raise SystemExit('Local readback mismatch: ' + path)
    git(root, 'add', '--', *files)
    for path, data in files.items():
        if git(root, 'show', ':' + path) != data: raise SystemExit('Index readback mismatch: ' + path)
    print(f'PASS: {len(files)} exact files staged; review, commit and push normally.')

if __name__ == '__main__': main()
