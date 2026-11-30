#!/usr/bin/env python3
"""DriveDeck: native candidate intake via authenticated GitHub CLI.
No main changes, no force push, no automatic QA acceptance. Requires Pillow.
Readback via pinned Git blobs (Base64) instead of raw Contents responses.
Local data: $HOME/repos/DriveDeck/_lokalne/{inbox,staging,logs}. No local Git.
Use probe first; upload preserves the exact original bytes and opens a draft PR
only after independent SHA-256 readback from the candidate commit.
"""
import argparse
import base64
import hashlib
import io
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
from urllib.parse import quote

REPO = 'husk007/AA-launcher-'
API = 'repos/' + REPO
CANDIDATE_ROOT = 'assets/wallpapers/candidates/'
BACKLOG = 'docs/wallpapers/BACKLOG.json'
CANDIDATES = 'docs/wallpapers/CANDIDATES.json'
PROBE_PATH = CANDIDATE_ROOT + 'zyrardow_hiellego_architecture_v2.png'
PROJECT = Path(os.environ['HOME']).resolve() / 'repos' / 'DriveDeck'
LOCAL = PROJECT / '_lokalne'
INBOX = LOCAL / 'inbox'
STAGING = LOCAL / 'staging'
LOGS = LOCAL / 'logs'
MAX_FILE = 40 * 1024 * 1024
MAX_PIXELS = 40_000_000


def utc():
    return datetime.now(timezone.utc).isoformat()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fp(raw):
    return {'bytes': len(raw), 'sha256': sha(raw)}


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + '\n').encode('utf-8')


def gh_failure(method, path, result):
    err = result.stderr.decode('utf-8', 'replace')
    http = re.search(r'\bHTTP(?:/\d(?:\.\d)?)?\s+([1-5]\d{2})\b', err, re.I)
    lower = err.lower()
    reasons = [('rate limit', 'API rate limit'), ('resource not accessible', 'permission denied'),
               ('not found', 'not found'), ('could not resolve', 'DNS failure'),
               ('no such host', 'DNS failure'), ('certificate', 'TLS certificate error'),
               ('timeout', 'timeout'), ('connection reset', 'connection reset'),
               ('unauthorized', 'authentication failed'), ('forbidden', 'forbidden')]
    reason = next((label for key, label in reasons if key in lower), 'unclassified CLI error')
    status = ('; HTTP ' + http.group(1)) if http else ''
    return 'GitHub ' + method + ' ' + path + ': exit ' + str(result.returncode) + status + '; ' + reason


def api(path, method='GET', obj=None):
    args = ['gh', 'api', '--hostname', 'github.com', '--method', method,
            '-H', 'Accept: application/vnd.github+json']
    if obj is not None:
        args += ['--input', '-']
    args += [API + '/' + path.lstrip('/')]
    try:
        result = subprocess.run(args, input=encode(obj) if obj is not None else None,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    except subprocess.TimeoutExpired:
        raise RuntimeError('GitHub ' + method + ' ' + path + ': timeout') from None
    if result.returncode:
        raise RuntimeError(gh_failure(method, path, result))
    return json.loads(result.stdout)


read_json = api


def blob_bytes(blob_sha, expected_size=None):
    if not isinstance(blob_sha, str) or not re.fullmatch(r'[0-9a-f]{40}', blob_sha):
        raise ValueError('Invalid Git blob SHA')
    record = read_json('git/blobs/' + blob_sha)
    size = record.get('size')
    if (record.get('sha') != blob_sha or record.get('encoding') != 'base64'
            or type(size) is not int or not 0 <= size <= MAX_FILE
            or (expected_size is not None and size != expected_size)):
        raise ValueError('Unexpected Git blob metadata: ' + blob_sha)
    content = record.get('content')
    if not isinstance(content, str):
        raise ValueError('Missing Git blob content: ' + blob_sha)
    data = base64.b64decode(''.join(content.split()), validate=True)
    if len(data) != size or hashlib.sha1(b'blob ' + str(size).encode() + b'\0' + data).hexdigest() != blob_sha:
        raise ValueError('Git blob bytes/identity mismatch: ' + blob_sha)
    return data


def contents(path, commit):
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('File read requires an immutable commit SHA')
    parent, _, name = path.rpartition('/')
    listing = read_json('contents/' + quote(parent, safe='/') + '?ref=' + quote(commit, safe=''))
    if not isinstance(listing, list):
        raise ValueError('Expected directory metadata: ' + parent)
    matches = [item for item in listing if item.get('path') == path and item.get('name') == name]
    if len(matches) != 1 or matches[0].get('type') != 'file':
        raise ValueError('Regular file missing or ambiguous: ' + path)
    item = matches[0]
    size = item.get('size')
    if type(size) is not int or not 0 <= size <= MAX_FILE:
        raise ValueError('Invalid or oversized remote file: ' + path)
    return blob_bytes(item['sha'], size)

def head():
    return api('git/ref/heads/main')['object']['sha']


def exact_ref(branch):
    refs = api('git/matching-refs/heads/' + quote(branch, safe='/'))
    exact = [r for r in refs if r['ref'] == 'refs/heads/' + branch]
    if len(exact) > 1:
        raise ValueError('Ambiguous branch')
    return exact[0]['object']['sha'] if exact else None


LOCAL_QUEUE = 'docs/wallpapers/BACKLOG-LOCAL.json'


def with_local_queue(tasks, commit):
    """assets-v1 tasks plus the owner-approved extension queue (BACKLOG-LOCAL.json), if present."""
    listing = read_json('contents/docs/wallpapers?ref=' + quote(commit, safe=''))
    if not isinstance(listing, list) or not any(i.get('path') == LOCAL_QUEUE and i.get('type') == 'file' for i in listing):
        return tasks
    ext = json.loads(contents(LOCAL_QUEUE, commit))
    own = ext['tasks']
    ids = {t['id'] for t in own}
    if (ext.get('extends') != 'assets-v1' or len(own) != ext['counts']['tasks'] or len(ids) != len(own)
            or len(ext['scenes']) != ext['counts']['scenes'] or ids & set(tasks)
            or {t['scene_id'] for t in own} - {s['id'] for s in ext['scenes']}):
        raise ValueError('Unexpected extension queue; inspect current repository before continuing')
    merged = dict(tasks)
    merged.update({t['id']: t for t in own})
    if any(d not in merged for t in own for d in t['dependencies']):
        raise ValueError('Unexpected extension queue dependency')
    return merged


def backlog(commit):
    b = json.loads(contents(BACKLOG, commit))
    tasks = {t['id']: t for t in b['tasks']}
    if len(tasks) != 610 or len(b['tasks']) != 610 or len(b['scenes']) != 49:
        raise ValueError('Unexpected scope; inspect current repository before continuing')
    return b, with_local_queue(tasks, commit)


def login():
    if not shutil.which('gh'):
        raise RuntimeError('Missing gh: pkg install gh')
    # Auth status is not logged verbatim: never print or persist credentials.
    subprocess.run(['gh', 'auth', 'status', '--hostname', 'github.com'],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print('GitHub authentication OK', flush=True)


def probe():
    for host in ('github.com', 'api.github.com', 'raw.githubusercontent.com'):
        print('DNS', host, socket.getaddrinfo(host, 443)[0][4][0], flush=True)
    login()
    h = head()
    b, _ = backlog(h)
    print('main:', h, '| active_run:', b.get('active_run'), flush=True)
    c = json.loads(contents(CANDIDATES, h))
    entry = next((x for x in c['candidates'] if x.get('repo_path') == PROBE_PATH), None)
    if not entry or not entry.get('sha256'):
        raise ValueError('Current repository no longer records the known probe candidate')
    raw = contents(PROBE_PATH, h)
    if fp(raw) != {'bytes': entry['bytes'], 'sha256': entry['sha256']}:
        raise ValueError('Probe readback mismatch')
    print('FULL NATIVE READBACK PASS:', len(raw), sha(raw), flush=True)
    print('Existing historical fixture only; no new generation, write or approval.')
    print('Next: upload a real master. Write access is not proven by this read-only check.')


def inspect(raw):
    from PIL import Image, ImageOps
    if not raw or len(raw) > MAX_FILE:
        raise ValueError('Empty image or larger than 40 MiB; use a separate archive handoff')
    with Image.open(io.BytesIO(raw)) as im:
        if im.format not in ('PNG', 'JPEG', 'WEBP') or getattr(im, 'n_frames', 1) != 1:
            raise ValueError('Only a single native PNG/JPEG/WEBP image is supported')
        fmt = im.format
        if im.width * im.height > MAX_PIXELS or min(im.size) < 256:
            raise ValueError('Image pixel limit or too small for a master candidate')
        im.verify()
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        alpha = im.convert('RGBA').getchannel('A')
        lo, hi = alpha.getextrema()
        record = {**fp(raw), 'format': fmt, 'width': im.width, 'height': im.height,
                  'mode': im.mode, 'alpha_encoding_present': 'A' in im.getbands() or 'transparency' in im.info,
                  'alpha_min': lo, 'alpha_max': hi, 'icc_profile_present': bool(im.info.get('icc_profile')),
                  'orientation_exif': im.getexif().get(274, 1)}
        # Preview only: never replace, resize or re-encode the original master.
        preview = ImageOps.exif_transpose(im).convert('RGBA')
        preview.thumbnail((960, 960), Image.Resampling.LANCZOS)
        bg = Image.new('RGBA', preview.size, (126, 131, 135, 255))
        bg.alpha_composite(preview)
        preview = bg.convert('RGB')
        for quality in (82, 72, 60, 48):
            buf = io.BytesIO()
            preview.save(buf, 'JPEG', quality=quality, optimize=True)
            if buf.tell() <= 180_000:
                break
        if buf.tell() > 180_000:
            preview.thumbnail((640, 640))
            buf = io.BytesIO()
            preview.save(buf, 'JPEG', quality=52, optimize=True)
        return record, buf.getvalue(), {'PNG': '.png', 'JPEG': '.jpg', 'WEBP': '.webp'}[fmt]


def create_commit(parent, files, message):
    parent_tree = api('git/commits/' + parent)['tree']['sha']
    entries = []
    for path, raw in sorted(files.items()):
        remote = api('git/blobs', 'POST', {'encoding': 'base64', 'content': base64.b64encode(raw).decode('ascii')})
        git_sha = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        if remote['sha'] != git_sha:
            raise ValueError('Git blob identity mismatch: ' + path)
        entries.append({'path': path, 'mode': '100644', 'type': 'blob', 'sha': remote['sha']})
    tree = api('git/trees', 'POST', {'base_tree': parent_tree, 'tree': entries})['sha']
    commit = api('git/commits', 'POST', {'message': message, 'tree': tree, 'parents': [parent]})
    return commit['sha']


def readback(commit, files):
    observed = {}
    for path, local in sorted(files.items()):
        print('READBACK START', path, flush=True)
        remote = contents(path, commit)
        observed[path] = fp(remote)
        if remote != local or observed[path] != fp(local):
            raise ValueError('FULL READBACK FAILED: ' + path)
        print('READBACK PASS', path, sha(remote), flush=True)
    return observed


def existing_pr(branch):
    result = api('pulls?state=all&head=' + quote(REPO.split('/')[0] + ':' + branch, safe='') + '&base=main')
    return result[0] if result else None


def upload(args):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,80}', args.scene):
        raise ValueError('Invalid scene ID')
    if not args.origin.strip() or not args.note.strip():
        raise ValueError('Origin and note are required')
    source_arg = Path(args.file)
    if not source_arg.is_absolute():
        raise ValueError('Use an absolute input path inside the local DriveDeck project')
    source = source_arg.resolve(strict=True)
    if not source.is_relative_to(PROJECT.resolve()):
        raise ValueError('Copy the original image into the local DriveDeck project first')
    if not source.is_file() or source.stat().st_size > MAX_FILE:
        raise ValueError('File missing or too large')
    raw = source.read_bytes()
    meta, preview, ext = inspect(raw)
    print('LOCAL IMAGE:', json.dumps(meta, ensure_ascii=False), flush=True)
    if args.check_only:
        print('Local check only; no GitHub request and no QA acceptance.')
        return
    login()
    main = head()
    b, tasks = backlog(main)
    if b.get('active_run') or any(t['status'] == 'IN_PROGRESS' for t in tasks.values()):
        raise RuntimeError('Active production lease/work; retry only after the coordinator releases it')
    task_id = args.scene + ':BASE'
    task = tasks.get(task_id)
    if not task or task['status'] in ('DONE', 'N_A'):
        raise ValueError('Not an open BASE task in assets-v1 or the local extension queue')
    if any(tasks.get(k, {}).get('status') not in ('DONE', 'N_A') for k in task['dependencies']):
        raise ValueError('Task dependencies not ready')
    prefix = CANDIDATE_ROOT + args.scene + '-local-intake-' + meta['sha256'][:16]
    branch = 'intake/' + args.scene + '-' + meta['sha256'][:16]
    master_path, preview_path = prefix + '/master' + ext, prefix + '/review.jpg'
    manifest_path, receipt_path = prefix + '/intake.json', prefix + '/readback.json'
    branch_head = exact_ref(branch)
    if branch_head:
        # Resume without overwriting an existing candidate or regenerating its preview.
        old = json.loads(contents(manifest_path, branch_head))
        if old.get('task_id') != task_id or old.get('master', {}).get('path') != master_path or old['master']['sha256'] != sha(raw):
            raise ValueError('Existing branch does not match this candidate; no overwrite')
        if (old.get('source_reference', {}).get('path') != 'assets/wallpapers/scenes/' + args.scene + '/reference.json'
                or old.get('source_camera', {}).get('path') != 'assets/wallpapers/scenes/' + args.scene + '/camera.json'):
            raise ValueError('Existing candidate has invalid source paths')
        if any(fp(contents(old[k]['path'], main)) != {field: old[k][field] for field in ('bytes', 'sha256')}
               for k in ('source_reference', 'source_camera')):
            raise ValueError('Existing candidate reference/camera differs from current main; reassess')
        if old.get('origin') != args.origin or old.get('note') != args.note:
            raise ValueError('Existing candidate has different provenance; use original arguments or inspect branch')
        saved_preview = contents(preview_path, branch_head)
        if fp(saved_preview) != old['review_preview']['fingerprint']:
            raise ValueError('Existing review preview differs from intake record')
        files = {master_path: raw, preview_path: saved_preview, manifest_path: contents(manifest_path, branch_head)}
        commit = branch_head
        print('Resuming existing candidate branch:', branch)
    else:
        ref_path = 'assets/wallpapers/scenes/' + args.scene + '/reference.json'
        camera_path = 'assets/wallpapers/scenes/' + args.scene + '/camera.json'
        ref, camera = contents(ref_path, main), contents(camera_path, main)
        reference = json.loads(ref)
        json.loads(camera)
        manifest = {'schema_version': 1, 'created_at': utc(), 'task_id': task_id,
                    'source_commit': main, 'source_reference': {'path': ref_path, **fp(ref), 'source_photo': reference.get('source_photo')},
                    'source_camera': {'path': camera_path, **fp(camera)},
                    'origin': args.origin, 'note': args.note,
                    'candidate_only': True, 'production_ready': False, 'runtime_files': [],
                    'visual_review': 'PENDING', 'composite_verified': False, 'new_done': 0,
                    'master': {'path': master_path, 'original_filename': source.name, **meta},
                    'review_preview': {'path': preview_path, 'fingerprint': fp(preview), 'purpose': 'Reduced JPEG for visual intake only; neutral grey under alpha; not a layer or a composite'}}
        files = {master_path: raw, preview_path: preview, manifest_path: encode(manifest)}
        stage = STAGING / prefix
        if stage.resolve() != stage:
            raise ValueError('Staging path resolves through a symbolic link')
        for path, data in files.items():
            local = stage / Path(path).name
            if local.is_symlink():
                raise ValueError('Staging file is a symbolic link')
            local.parent.mkdir(parents=True, exist_ok=True)
            if local.exists() and local.read_bytes() != data:
                # Preserve prior staging on disk; timestamped manifests may differ on retries.
                local = stage / ('retry-' + sha(data)[:12] + '-' + Path(path).name)
            if local.is_symlink():
                raise ValueError('Staging destination is a symbolic link')
            if local.exists():
                if local.read_bytes() != data:
                    raise ValueError('Staging destination contains different bytes')
            else:
                with local.open('xb') as handle:
                    handle.write(data)
        print('Staging:', stage, flush=True)
        commit = create_commit(main, files, 'assets: intake candidate master for ' + args.scene)
        if head() != main or exact_ref(branch):
            raise RuntimeError('main or candidate branch changed before publication; no branch created; rerun')
        api('git/refs', 'POST', {'ref': 'refs/heads/' + branch, 'sha': commit})
        if exact_ref(branch) != commit:
            raise RuntimeError('Candidate branch publication not confirmed')
    observed = readback(commit, files)
    directory = api('contents/' + quote(prefix, safe='/') + '?ref=' + quote(commit, safe=''))
    if any(item.get('path') == receipt_path for item in directory):
        # Do not replace an already published receipt, including after a lost PR response.
        receipt = contents(receipt_path, commit)
        rec = json.loads(receipt)
        if (rec.get('task_id') != task_id or rec.get('production_ready') is not False
                or rec.get('files') != observed or not rec.get('verified_commit')):
            raise ValueError('Existing receipt does not match verified candidate')
        readback(rec['verified_commit'], files)
        final = commit
        print('Existing receipt verified; no replacement.')
    else:
        # The receipt refers to the immutable commit containing the verified files.
        receipt = encode({'schema_version': 1, 'verified_at': utc(), 'task_id': task_id,
                          'verified_commit': commit, 'method': 'Termux Git directory metadata + Git blob Base64; verified blob identity, hashlib.sha256 and exact byte comparison',
                          'candidate_only': True, 'production_ready': False, 'files': observed,
                          'visual_review': 'PENDING', 'new_done': 0})
        final = create_commit(commit, {receipt_path: receipt}, 'qa: record full candidate readback for ' + args.scene)
        if exact_ref(branch) != commit:
            raise RuntimeError('Concurrent candidate branch update; no force')
        api('git/refs/heads/' + quote(branch, safe='/'), 'PATCH', {'sha': final, 'force': False})
        if exact_ref(branch) != final:
            raise RuntimeError('Receipt branch update not confirmed')
    readback(final, {**files, receipt_path: receipt})
    body = ('Candidate intake for `' + task_id + '`. Full native byte readback verified. '
            'Original master unchanged; JPEG only for review. No production acceptance, no runtime files, '
            'no BACKLOG changes. Coordinator must verify visual reference, masks/composites and normal QA.\n\n'
            'Intake: `' + manifest_path + '`\nReceipt: `' + receipt_path + '`\n'
            'SHA-256 master: `' + sha(raw) + '`\n')
    prior = existing_pr(branch)
    if prior:
        print('Existing PR:', prior['html_url'])
    else:
        pr = api('pulls', 'POST', {'title': 'DriveDeck candidate: ' + args.scene, 'head': branch,
                                 'base': 'main', 'body': body, 'draft': True})
        print('DRAFT PR:', pr['html_url'], flush=True)
    print('Commit:', final, '| production DONE: 0 | main untouched', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('probe', help='Read actual historical fixture bytes; compare SHA-256; no write')
    init = sub.add_parser('init', help='Create local inbox for an existing scene')
    init.add_argument('scene', nargs='?', default='bydgoszcz-spichrze')
    up = sub.add_parser('upload', help='Send a candidate master via authenticated GitHub API')
    up.add_argument('scene')
    up.add_argument('file')
    up.add_argument('--origin', required=True, help='Actual source/tool and creation date')
    up.add_argument('--note', required=True, help='Actual provenance/crop/prompt or reference notes')
    up.add_argument('--check-only', action='store_true', help='Validate local image without networking')
    args = parser.parse_args()
    if args.command == 'probe':
        probe()
    elif args.command == 'init':
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,80}', args.scene):
            raise ValueError('Invalid scene ID')
        directory = INBOX / args.scene
        if directory.resolve() != directory:
            raise ValueError('Inbox scene directory is a symbolic link')
        directory.mkdir(parents=True, exist_ok=True)
        print(directory)
    else:
        upload(args)


class Tee:
    def __init__(self, terminal, logfile):
        self.terminal = terminal
        self.logfile = logfile

    def write(self, value):
        self.terminal.write(value)
        self.logfile.write(value)
        self.logfile.flush()
        return len(value)

    def flush(self):
        self.terminal.flush()
        self.logfile.flush()


def run_logged():
    # Avoid writing outside the project, even through existing symlinks.
    if PROJECT.resolve() != PROJECT or LOCAL.resolve() != LOCAL or LOGS.resolve() != LOGS:
        print('STOP: project or log directory points outside the prescribed path', file=sys.stderr)
        return 1
    LOGS.mkdir(parents=True, exist_ok=True)
    log_path = LOGS / ('DriveDeck-intake-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ') + '-' + str(os.getpid()) + '.log')
    original_stdout, original_stderr = sys.stdout, sys.stderr
    with log_path.open('x', encoding='utf-8') as logfile:
        sys.stdout, sys.stderr = Tee(original_stdout, logfile), Tee(original_stderr, logfile)
        try:
            print('Project:', PROJECT, flush=True)
            print('Log:', log_path, flush=True)
            if INBOX.resolve() != INBOX or STAGING.resolve() != STAGING:
                raise ValueError('Inbox or staging directory is a symbolic link; no write performed')
            main()
            return 0
        except (OSError, ValueError, KeyError, RuntimeError, StopIteration, subprocess.CalledProcessError) as error:
            # CalledProcessError may contain command arguments. Do not persist them.
            detail = ('GitHub CLI command failed, exit code ' + str(error.returncode)
                      if isinstance(error, subprocess.CalledProcessError) else str(error))
            print('STOP:', detail, file=sys.stderr)
            print('No automatic overwrite or main update. Keep existing candidate branches and retry with identical inputs.', file=sys.stderr)
            return 1
        finally:
            sys.stdout, sys.stderr = original_stdout, original_stderr


if __name__ == '__main__':
    sys.exit(run_logged())
