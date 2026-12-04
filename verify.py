"""Verify an evidence collection and build a provenance-linked file timeline."""
import argparse
from datetime import datetime
import hashlib
import hmac
import json
from pathlib import Path
import re


def timeline(manifest):
    if not isinstance(manifest, dict) or not isinstance(manifest.get('artifacts'), list):
        raise ValueError('manifest must contain an artifacts list')
    collection_time = datetime.fromisoformat(manifest['collected_utc'])
    if collection_time.tzinfo is None:
        raise ValueError('collection time needs a timezone')
    entries, names = [], set()
    for artifact in manifest['artifacts']:
        name = artifact['artifact']
        if not isinstance(name, str) or not re.fullmatch(r'[0-9]{4,8}\.bin', name) or name in names:
            raise ValueError('invalid or duplicate artifact name')
        names.add(name)
        if type(artifact['bytes']) is not int or artifact['bytes'] < 0:
            raise ValueError('invalid artifact size')
        if not isinstance(artifact['sha256'], str) or not re.fullmatch(r'[a-f0-9]{64}', artifact['sha256']):
            raise ValueError('invalid SHA-256')
        stamp = datetime.fromisoformat(artifact['source_mtime_utc'])
        if stamp.tzinfo is None:
            raise ValueError('source time needs a timezone')
        entries.append({'time': stamp.isoformat(), 'source_name': artifact['source_name'],
                        'artifact': name, 'event': 'observed source modification timestamp',
                        'sha256': artifact['sha256'], 'bytes': artifact['bytes']})
    return sorted(entries, key=lambda entry: datetime.fromisoformat(entry['time']))


def verify(directory, expected_manifest_hash=None):
    directory = Path(directory)
    manifest_path = directory / 'manifest.json'
    if manifest_path.is_symlink():
        raise ValueError('manifest symlink denied')
    body = manifest_path.read_bytes()
    manifest_digest = hashlib.sha256(body).hexdigest()
    if expected_manifest_hash and not hmac.compare_digest(manifest_digest, expected_manifest_hash):
        raise ValueError('manifest differs from trusted hash')
    manifest = json.loads(body)
    events = timeline(manifest)
    findings = []
    for artifact in manifest['artifacts']:
        path = directory / artifact['artifact']
        if path.is_symlink() or not path.is_file():
            findings.append({'artifact': artifact['artifact'], 'rule': 'missing_or_unsafe_artifact'})
            continue
        digest, size = hashlib.sha256(), 0
        with path.open('rb') as file:
            for block in iter(lambda: file.read(65536), b''):
                size += len(block)
                digest.update(block)
        if size != artifact['bytes'] or not hmac.compare_digest(digest.hexdigest(), artifact['sha256']):
            findings.append({'artifact': artifact['artifact'], 'rule': 'integrity_mismatch'})
    return {'passed': not findings, 'manifest_sha256': manifest_digest,
            'manifest_authenticated': bool(expected_manifest_hash),
            'findings': findings, 'timeline': events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--manifest-sha256')
    args = parser.parse_args()
    try:
        result = verify(args.directory, args.manifest_sha256)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f'{error}\n')
    print(json.dumps(result, indent=2))
    return int(not result['passed'])


if __name__ == '__main__':
    raise SystemExit(main())
