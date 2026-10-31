#!/usr/bin/env python3
"""Verify restored v15 source bytes and matrix, never execute historical study jobs."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'history/frozen/institutional_lab_v15'


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    inventory = json.loads((REFERENCE / 'SOURCE_INVENTORY.json').read_text())
    entries = inventory['files']
    require(len(entries) == 51, 'expected 51 restored original files')
    require(len({entry['path'] for entry in entries}) == len(entries), 'duplicate inventory paths')
    for entry in entries:
        path = REFERENCE / entry['path']
        require(path.resolve().is_relative_to(REFERENCE.resolve()), 'reference path escapes workspace')
        require(path.is_file(), 'missing restored source: ' + entry['path'])
        require(path.stat().st_size == entry['bytes'], 'restored size differs: ' + entry['path'])
        require(hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256'],
                'restored hash differs: ' + entry['path'])
    env = dict(os.environ, PYTHONPATH=str(REFERENCE), PYTHONDONTWRITEBYTECODE='1')
    script = """from pathlib import Path
import institutional_lab
from validation.v15_execution import dispatch
if Path(institutional_lab.__file__).resolve() != Path('institutional_lab/__init__.py').resolve():
    raise RuntimeError('historical import escaped reference workspace')
manifest = dispatch.verified_science('validation/v15_resource_holdout/freeze.json')
if len(manifest['sources']) != 47 or len(manifest['cells']) != 160:
    raise RuntimeError('historical source or matrix count differs')
print('PASS: v15 freeze digest, 47 source hashes and 160 descriptors; no study execution')
"""
    subprocess.run([sys.executable, '-B', '-c', script], cwd=REFERENCE, env=env, check=True)
    print('PASS: 51 exact restored v15 archive members; raw evidence remains separate')


if __name__ == '__main__':
    main()
