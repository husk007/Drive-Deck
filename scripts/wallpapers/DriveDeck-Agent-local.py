#!/usr/bin/env python3
"""DriveDeck local handoff agent v3: pinned Git-blob readback and safe importer upgrade."""
from __future__ import annotations

import argparse
import base64
import fcntl
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import quote

REPO = 'husk007/AA-launcher-'
API = 'repos/' + REPO
IMPORTER_SHA = '322e78141e0b7f2deba349e39edad08eddaff54faada9087b27bf27d18530c43'
IMPORTER_BLOB = 'bd7706f74913f4b106d9bd4453f3f72cc0803550'
PREVIOUS_IMPORTER_SHA = 'cd285c8e27b2a9e9bfad2367a7a51f0c64c7d54e249b7e8f2338e8855e8d74b5'
ROOT = Path.home().resolve() / 'repos' / 'DriveDeck'
LOCAL = ROOT / '_lokalne'
DROP = Path('/storage/emulated/0/Download/DriveDeck')
IMPORTER = ROOT / 'scripts' / 'DriveDeck-Termux-intake.py'
MAX_FILE = 40 * 1024 * 1024
MAX_BUNDLE = 4 * MAX_FILE + 256 * 1024
MAX_JSON = 128 * 1024
SCENE = re.compile(r'[a-z0-9][a-z0-9-]{0,80}')
HID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,120}')
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,180}\.(?:png|jpe?g|webp)', re.I)
SHA = re.compile(r'[0-9a-f]{64}')
COMMIT = re.compile(r'[0-9a-f]{40}')
PR = re.compile(r'(?:DRAFT PR:|Existing PR:)\s+(https://github\.com/husk007/AA-launcher-/pull/\d+)')
EXT = {'.png', '.jpg', '.jpeg', '.webp'}


def utc():
    return datetime.now(timezone.utc).isoformat()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def jsonbytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode('utf-8')


def strict_json(raw):
    def pairs(xs):
        d = {}
        for k, v in xs:
            if k in d:
                raise ValueError('Duplicate JSON key')
            d[k] = v
        return d
    return json.loads(raw, object_pairs_hook=pairs)


def log(msg):
    line = utc() + ' ' + str(msg)
    print(line, flush=True)
    with (directory(LOCAL / 'logs') / 'DriveDeck-local-agent.log').open('a', encoding='utf-8') as f:
        f.write(line + '\n')


def directory(p):
    p = Path(p)
    if p.resolve() != p:
        raise ValueError('Unsafe project path: ' + str(p))
    p.mkdir(parents=True, exist_ok=True)
    return p


def once_write(p, raw):
    """Publish immutable local data without hard links (Android/Termux)."""
    if p.resolve() != p or p.is_symlink():
        raise ValueError('Unsafe file path')
    directory(p.parent)
    # Every agent writer holds agent-local.lock. Exclusive creation also
    # protects an existing destination from concurrent non-agent writers.
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0)
    try:
        fd = os.open(p, flags, 0o600)
    except FileExistsError:
        if p.is_symlink() or not p.is_file() or p.read_bytes() != raw:
            raise ValueError('Existing file differs; no overwrite: ' + p.name)
        return
    identity = os.fstat(fd)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
    except BaseException:
        # A normal failed write must not leave a partial immutable record.
        # Never delete a replacement created by another process.
        try:
            current = p.lstat()
            if (current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino):
                p.unlink()
        except FileNotFoundError:
            pass
        raise
    # Abrupt process termination (SIGKILL/power loss) may leave a partial
    # destination. The next run fails closed rather than overwriting it.
    if p.is_symlink() or p.read_bytes() != raw:
        raise ValueError('Local readback mismatch; inspect file: ' + p.name)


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


def gh_json(path):
    args = ['gh', 'api', '--hostname', 'github.com', '--method', 'GET', '-H',
            'Accept: application/vnd.github+json', API + '/' + path.lstrip('/')]
    try:
        result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    except subprocess.TimeoutExpired:
        raise RuntimeError('GitHub GET ' + path + ': timeout') from None
    if result.returncode:
        raise RuntimeError(gh_failure('GET', path, result))
    return strict_json(result.stdout)


read_json = gh_json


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

def main_head():
    head = gh_json('git/ref/heads/main')['object']['sha']
    if not COMMIT.fullmatch(head):
        raise ValueError('Invalid HEAD')
    return head


def dependencies():
    if not shutil.which('gh'):
        raise RuntimeError('Missing gh: pkg install gh')
    try:
        from PIL import Image  # noqa
    except ImportError:
        raise RuntimeError('Missing Pillow: pkg install python-pillow') from None
    subprocess.run(['gh', 'auth', 'status', '--hostname', 'github.com'],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=30)


def importer_ok():
    if IMPORTER.resolve() != IMPORTER or not IMPORTER.is_file() or digest(IMPORTER.read_bytes()) != IMPORTER_SHA:
        raise ValueError('Verified importer missing or different. Run install; never overwrite a different version.')


def setup():
    for p in (ROOT, ROOT / 'scripts', ROOT / 'apk', LOCAL, LOCAL / 'inbox', LOCAL / 'staging',
              LOCAL / 'logs', LOCAL / 'agent-local-state'):
        directory(p)
    # Android /storage may be an OS-managed mount/alias. Never follow a user symlink for inbox files.
    DROP.mkdir(parents=True, exist_ok=True)
    if DROP.is_symlink() or not DROP.is_dir():
        raise ValueError('Download/DriveDeck must be a real folder')


def install():
    dependencies()
    if IMPORTER.resolve() != IMPORTER or IMPORTER.is_symlink():
        raise ValueError('Unsafe importer path')
    old = IMPORTER.read_bytes() if IMPORTER.exists() else None
    if old is not None and digest(old) == IMPORTER_SHA:
        importer_ok()
    else:
        if old is not None and digest(old) != PREVIOUS_IMPORTER_SHA:
            raise ValueError('Unknown importer version; refusing replacement')
        raw = blob_bytes(IMPORTER_BLOB)
        if digest(raw) != IMPORTER_SHA:
            raise ValueError('Pinned importer SHA-256 mismatch; not installed')
        compile(raw, str(IMPORTER), 'exec')
        if old is None:
            once_write(IMPORTER, raw)
        else:
            backup = directory(LOCAL / 'backups') / ('DriveDeck-Termux-intake-' + PREVIOUS_IMPORTER_SHA[:16] + '.py')
            once_write(backup, old)
            fd, tmp_name = tempfile.mkstemp(prefix='.DriveDeck-intake-', suffix='.tmp', dir=IMPORTER.parent)
            tmp = Path(tmp_name)
            try:
                with os.fdopen(fd, 'wb') as f:
                    f.write(raw)
                    f.flush()
                    os.fsync(f.fileno())
                if IMPORTER.is_symlink() or IMPORTER.read_bytes() != old:
                    raise ValueError('Importer changed during upgrade; no replacement')
                os.replace(tmp, IMPORTER)
            finally:
                if tmp.exists():
                    tmp.unlink()
            log('Previous verified importer backed up: ' + str(backup))
        importer_ok()
    log('INSTALL OK: verified v3 importer; Git blob readback; Download/DriveDeck ready.')

LOCAL_QUEUE = 'docs/wallpapers/BACKLOG-LOCAL.json'


def with_local_queue(tasks, commit):
    """assets-v1 tasks plus the owner-approved extension queue (BACKLOG-LOCAL.json), if present."""
    listing = read_json('contents/docs/wallpapers?ref=' + quote(commit, safe=''))
    if not isinstance(listing, list) or not any(i.get('path') == LOCAL_QUEUE and i.get('type') == 'file' for i in listing):
        return tasks
    ext = strict_json(contents(LOCAL_QUEUE, commit))
    own = ext['tasks']
    ids = {t['id'] for t in own}
    if (ext.get('extends') != 'assets-v1' or len(own) != ext['counts']['tasks'] or len(ids) != len(own)
            or len(ext['scenes']) != ext['counts']['scenes'] or ids & set(tasks)
            or {t['scene_id'] for t in own} - {s['id'] for s in ext['scenes']}):
        raise ValueError('Unexpected extension queue; stop for coordinator review')
    merged = dict(tasks)
    merged.update({t['id']: t for t in own})
    if any(d not in merged for t in own for d in t['dependencies']):
        raise ValueError('Unexpected extension queue dependency')
    return merged


def snapshot():
    h = main_head()
    b = strict_json(contents('docs/wallpapers/BACKLOG.json', h))
    registry = strict_json(contents('docs/wallpapers/HANDOFF.json', h))
    tasks = {t['id']: t for t in b['tasks']}
    if len(b['tasks']) != 610 or len(tasks) != 610 or len(b['scenes']) != 49:
        raise ValueError('Scope changed; stop for coordinator review')
    tasks = with_local_queue(tasks, h)
    if registry.get('asset_version') != 'assets-v1' or registry.get('schema_version') != 1:
        raise ValueError('Unsupported HANDOFF registry')
    entries = registry['entries']
    ids = [e.get('handoff_id') for e in entries]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate handoff IDs in registry')
    return h, b, tasks, {e['handoff_id']: e for e in entries}


def require_str(v, pattern, label):
    if not isinstance(v, str) or not pattern.fullmatch(v):
        raise ValueError('Invalid ' + label)
    return v


def basename(name):
    return require_str(name, NAME, 'image name')


def regular_read(path, limit):
    # No symlink, no partial write, bounded read. Source files are never removed or renamed.
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0)
    fd = os.open(path, flags)
    with os.fdopen(fd, 'rb') as f:
        a = os.fstat(f.fileno())
        if not stat.S_ISREG(a.st_mode) or not 0 < a.st_size <= limit:
            raise ValueError('Invalid file size/type')
        raw = f.read(limit + 1)
        z = os.fstat(f.fileno())
        if len(raw) != a.st_size or (a.st_size, a.st_mtime_ns) != (z.st_size, z.st_mtime_ns):
            raise ValueError('File still being written; retry later')
        return raw


def parse_zip(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        infos = z.infolist()
        if len(infos) > 5 or len({i.filename for i in infos}) != len(infos):
            raise ValueError('Duplicate or extra ZIP entries')
        for i in infos:
            p = PurePosixPath(i.filename)
            if p.is_absolute() or '..' in p.parts or '\\' in i.filename or i.is_dir() or stat.S_ISLNK(i.external_attr >> 16) or i.flag_bits & 1:
                raise ValueError('Unsafe ZIP entry')
        by_name = {i.filename: i for i in infos}
        if 'manifest.json' not in by_name or not 0 < by_name['manifest.json'].file_size <= MAX_JSON:
            raise ValueError('Missing or oversized manifest.json')
        m = strict_json(z.read('manifest.json'))
        if not isinstance(m, dict) or set(m) != {'schema_version', 'items'} or m['schema_version'] != 1:
            raise ValueError('Unsupported ZIP manifest schema')
        items = m['items']
        if not isinstance(items, list) or not 1 <= len(items) <= 4:
            raise ValueError('ZIP must contain 1-4 masters')
        used = {'manifest.json'}
        seen = set()
        for item in items:
            if not isinstance(item, dict) or set(item) != {'handoff_id','scene_id','file','bytes','sha256'}:
                raise ValueError('Unexpected master manifest fields')
            hid = require_str(item['handoff_id'], HID, 'handoff ID')
            require_str(item['scene_id'], SCENE, 'scene ID')
            if hid in seen:
                raise ValueError('Duplicate handoff in ZIP')
            seen.add(hid)
            path = item['file']
            if not isinstance(path, str) or not path.startswith('masters/') or path != 'masters/' + basename(path[8:]):
                raise ValueError('Unexpected master path')
            if path in used or path not in by_name or type(item['bytes']) is not int or not 0 < item['bytes'] <= MAX_FILE or by_name[path].file_size != item['bytes']:
                raise ValueError('Invalid or duplicate master size/path')
            require_str(item['sha256'], SHA, 'SHA-256')
            used.add(path)
        if set(by_name) != used:
            raise ValueError('Unexpected archive contents')
        result = []
        for item in items:
            data = z.read(item['file'])  # CRC checked by zipfile; no extractall.
            if len(data) != item['bytes'] or digest(data) != item['sha256']:
                raise ValueError('Master SHA-256/size mismatch')
            result.append((item['handoff_id'], item['scene_id'], PurePosixPath(item['file']).name, data, item['sha256']))
        return result


def normalized_download_name(name):
    # Android/browser duplicate suffix: "name (1).png". No fuzzy matching.
    return re.sub(r' \([0-9]+\)(?=\.[^.]+$)', '', name)


def authorize(entry, scene, name, raw, expected_bundle_sha=None):
    if not entry or entry.get('state') != 'WAITING_UPLOAD' or entry.get('visual_accepted') is not True:
        raise ValueError('No visually accepted WAITING_UPLOAD handoff for this file')
    hid = require_str(entry['handoff_id'], HID, 'handoff ID')
    require_str(scene, SCENE, 'scene ID')
    if entry.get('task_id') != scene + ':BASE' or entry.get('scene_id', scene) != scene:
        raise ValueError('Wrong scene/task')
    if basename(entry.get('download_name')) != name:
        raise ValueError('File name does not match registered master')
    declared = entry.get('sha256')
    if declared is not None and (not isinstance(declared, str) or not SHA.fullmatch(declared) or declared != digest(raw)):
        raise ValueError('Registered SHA-256 mismatch')
    if entry.get('bytes') is not None and (type(entry['bytes']) is not int or entry['bytes'] != len(raw)):
        raise ValueError('Registered byte count mismatch')
    if expected_bundle_sha is not None and expected_bundle_sha != digest(raw):
        raise ValueError('Bundle hash mismatch')
    require_str(entry.get('source_commit'), COMMIT, 'source commit')
    for k in ('origin', 'note'):
        s = entry.get(k)
        if not isinstance(s, str) or not 0 < len(s.strip()) <= 4000 or '\x00' in s:
            raise ValueError('Missing/invalid provenance: ' + k)
    from PIL import Image
    with Image.open(io.BytesIO(raw)) as im:
        formats = {'.png': 'PNG', '.jpg': 'JPEG', '.jpeg': 'JPEG', '.webp': 'WEBP'}
        if im.format != formats[Path(name).suffix.lower()] or getattr(im, 'n_frames', 1) != 1 or min(im.size) < 256 or im.width * im.height > 40_000_000:
            raise ValueError('Invalid native image format or dimensions')
        if any(entry.get(k) is not None and entry[k] != v for k, v in [('width', im.width), ('height', im.height)]):
            raise ValueError('Registered image dimensions mismatch')
        im.verify()
    return hid, declared is not None, expected_bundle_sha is not None


def receipt_path(hid):
    return LOCAL / 'agent-local-state' / hid / 'receipt.json'


def check_previous(hid, raw):
    p = receipt_path(hid)
    if not p.exists():
        return False
    old = strict_json(p.read_bytes())
    if old.get('master_sha256') != digest(raw):
        raise ValueError('Handoff already processed with different bytes; no replacement')
    log(hid + ' already uploaded: ' + str(old.get('pr')))
    return True


def prepare_items(path, entries):
    if path.suffix.lower() == '.zip':
        items = parse_zip(regular_read(path, MAX_BUNDLE))
    else:
        name = normalized_download_name(path.name)
        matches = [e for e in entries.values() if e.get('download_name') == name and e.get('visual_accepted') is True and (e.get('state') == 'WAITING_UPLOAD' or (isinstance(e.get('handoff_id'), str) and HID.fullmatch(e['handoff_id']) and receipt_path(e['handoff_id']).is_file()))]
        if len(matches) != 1:
            raise ValueError('Unrecognized/ambiguous image; use exact registered download name')
        e = matches[0]
        items = [(e['handoff_id'], e['task_id'].rsplit(':',1)[0], name, regular_read(path, MAX_FILE), None)]
    result = []
    # Validate the entire packet before importing any new member.
    for hid, scene, name, data, bundle_sha in items:
        require_str(hid, HID, 'handoff ID')
        if check_previous(hid, data):
            continue
        e = entries.get(hid)
        _, preverified, bundled = authorize(e, scene, name, data, bundle_sha)
        result.append((e, scene, name, data, preverified, bundled))
    return result


def check_current_source(entry, scene, head):
    for fn in ('reference.json', 'camera.json'):
        path = 'assets/wallpapers/scenes/' + scene + '/' + fn
        if contents(path, entry['source_commit']) != contents(path, head):
            raise ValueError('Reference/camera changed after visual decision; coordinator must reassess')


def upload(entry, scene, name, data, preverified, bundled):
    hid = entry['handoff_id']
    if check_previous(hid, data):
        return
    # Refresh the registry and lease before each new write, not just at scan start.
    h, b, tasks, entries = snapshot()
    new = entries.get(hid)
    if not new or new != entry:
        raise RuntimeError('Handoff changed; refresh on next scan')
    if b.get('active_run') or any(t['status'] == 'IN_PROGRESS' for t in tasks.values()):
        raise RuntimeError('Active production lease; retry after release')
    t = tasks.get(scene + ':BASE')
    if not t or t['status'] in ('DONE', 'N_A') or any(tasks[d]['status'] not in ('DONE','N_A') for d in t['dependencies']):
        raise ValueError('BASE no longer open or dependencies not ready')
    check_current_source(entry, scene, h)
    importer_ok()
    original = directory(LOCAL / 'inbox' / scene / hid) / name
    once_write(original, data)
    state = directory(LOCAL / 'agent-local-state' / hid)
    once_write(state / 'input.json', jsonbytes({'handoff_id':hid,'scene_id':scene,'file':name,'sha256':digest(data),
              'bytes':len(data),'source_commit':entry['source_commit'],'origin':entry['origin'],'note':entry['note'],
              'generator_hash_matched':preverified,'bundle_hash_matched':bundled}))
    # No arbitrary remote commands. Only fixed verified importer and explicit parameters.
    cmd = [sys.executable, str(IMPORTER), 'upload', scene, str(original), '--origin', entry['origin'],
           '--note', 'handoff_id=' + hid + '; generator_sha256=' + (entry['sha256'] if preverified else 'unavailable; downloaded original identity not independently verified') + '; ' + entry['note']]
    try:
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    except subprocess.TimeoutExpired:
        raise RuntimeError('Importer timed out; safe retry of same candidate later') from None
    output = r.stdout.decode('utf-8','replace')
    # Importer logs its own detailed output; local agent logs only evidence and exit status.
    if r.returncode:
        detail = next((line[6:].strip() for line in reversed(output.splitlines()) if line.startswith('STOP: ')), '')
        raise RuntimeError('Importer failed (code %s); %s' % (r.returncode, detail or 'inspect newest DriveDeck-intake log'))
    prs = PR.findall(output)
    commits = re.findall(r'Commit:\s+([0-9a-f]{40})', output)
    if not prs or not commits or 'READBACK PASS' not in output:
        raise ValueError('Importer did not report complete PR/readback evidence')
    commit = commits[-1]
    pr_info = gh_json('pulls/' + prs[-1].rsplit('/', 1)[-1])
    expected_branch = 'intake/' + scene + '-' + digest(data)[:16]
    if (pr_info.get('state') != 'open' or pr_info.get('head', {}).get('ref') != expected_branch
        or pr_info.get('head', {}).get('sha') != commit or pr_info.get('head', {}).get('repo', {}).get('full_name') != REPO
        or pr_info.get('base', {}).get('ref') != 'main'):
        raise ValueError('PR is not the expected open candidate branch; coordinator must inspect')
    prefix = 'assets/wallpapers/candidates/' + scene + '-local-intake-' + digest(data)[:16] + '/'
    rec = strict_json(contents(prefix + 'readback.json', commit))
    manifest = strict_json(contents(prefix + 'intake.json', commit))
    master = manifest['master']['path']
    if (master not in [prefix + 'master' + ext for ext in ('.png','.jpg','.webp')]
        or manifest.get('task_id') != scene + ':BASE' or manifest.get('candidate_only') is not True
        or manifest.get('production_ready') is not False or rec.get('production_ready') is not False
        or rec.get('files', {}).get(master) != {'bytes':len(data),'sha256':digest(data)}
        or not COMMIT.fullmatch(rec.get('verified_commit',''))):
        raise ValueError('Remote intake/receipt does not match source')
    if contents(master, commit) != data or contents(master, rec['verified_commit']) != data:
        raise ValueError('Independent full remote master readback failed')
    # Never claim exact generator identity if only a local hash is known.
    receipt = {'schema_version':1,'handoff_id':hid,'scene_id':scene,'master_sha256':digest(data),'bytes':len(data),
               'pr':prs[-1],'commit':commit,'verified_commit':rec['verified_commit'],'receipt_path':prefix+'readback.json',
               'completed_at':utc(),'status':'CANDIDATE_UPLOADED','generator_hash_matched':preverified,
               'bundle_hash_matched':bundled,'production_ready':False,'new_done':0}
    once_write(receipt_path(hid), jsonbytes(receipt))
    log(hid + ' FULL READBACK PASS; ' + prs[-1] + ' commit ' + commit)


def candidates():
    result = []
    for p in DROP.iterdir():
        if p.is_symlink() or not p.is_file():
            continue
        if p.suffix.lower() in EXT or (p.suffix.lower() == '.zip' and p.name.startswith('DriveDeck-')):
            s = p.stat()
            if time.time() - s.st_mtime >= 10:
                result.append((p, (s.st_size, s.st_mtime_ns)))
    return sorted(result)


def cycle(cache):
    files = candidates()
    due = [(p, sig) for p,sig in files if cache.get(str(p), (None,0))[0] != sig or cache[str(p)][1] <= time.monotonic()]
    if not due:
        return 0
    _, _, _, entries = snapshot()
    errors = 0
    for p, sig in due:
        try:
            items = prepare_items(p, entries)
            failed = False
            for args in items:
                try:
                    upload(*args)
                except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError) as e:
                    failed = True
                    errors += 1
                    detail = str(e) if not isinstance(e, subprocess.SubprocessError) else 'Subprocess failed'
                    log(args[0]['handoff_id'] + ': ' + detail)
            cache[str(p)] = (sig, time.monotonic() + 300 if failed else float('inf'))
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, zipfile.BadZipFile, subprocess.SubprocessError) as e:
            # Unchanged errors are throttled, not repeated each scan; original stays in Download.
            errors += 1
            detail = str(e) if not isinstance(e, subprocess.SubprocessError) else 'Subprocess failed'
            log(p.name + ': ' + detail)
            cache[str(p)] = (sig, time.monotonic() + 300)
    return errors


def run():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['install','probe','once','watch','status'])
    p.add_argument('--interval', type=int, default=30, help='Local folder scan seconds; minimum 15')
    a = p.parse_args()
    if a.interval < 15:
        p.error('Minimum interval 15 seconds')
    setup()
    if a.mode == 'status':
        for f in sorted((LOCAL/'agent-local-state').glob('*/receipt.json')):
            r = strict_json(f.read_bytes())
            print(r['handoff_id'], r['status'], r['pr'])
        print('Download:', DROP, '| Logs:', LOCAL/'logs')
        return 0
    lockpath = LOCAL / 'agent-local.lock'
    if lockpath.is_symlink():
        raise ValueError('Unsafe lock path')
    with lockpath.open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError('Local agent already running') from None
        if a.mode == 'install':
            install()
            return 0
        dependencies()
        importer_ok()
        if a.mode == 'probe':
            h,b,_,entries = snapshot()
            log('main ' + h + '; lease=' + ('active' if b.get('active_run') else 'free') + '; handoff entries=' + str(len(entries)))
            subprocess.run([sys.executable,str(IMPORTER),'probe'],check=True,timeout=240)
            log('PROBE OK: read-only, real write still requires an accepted master')
            return 0
        cache = {}
        log(('Single scan of ' if a.mode == 'once' else 'Watching ') + str(DROP) + ' (no deletion; candidate branches only; v3 Git blob readback)')
        while True:
            try:
                errs = cycle(cache)
                if a.mode == 'once':
                    return int(bool(errs))
                time.sleep(a.interval)
            except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as e:
                log('Scan failed; check network/auth/registry. ' + (str(e) if not isinstance(e,subprocess.SubprocessError) else 'Subprocess error'))
                if a.mode == 'once':
                    return 1
                time.sleep(max(300,a.interval))


if __name__ == '__main__':
    try:
        sys.exit(run())
    except KeyboardInterrupt:
        print('\nStopped. Originals and receipts retained.')
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as e:
        print('STOP:', str(e) if not isinstance(e,subprocess.SubprocessError) else 'Subprocess failed; check auth/logs', file=sys.stderr)
        sys.exit(1)
