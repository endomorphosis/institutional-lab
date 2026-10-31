#!/usr/bin/env python3
"""Verify staged release payload without executing any scientific trials."""
import hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
frozen=root/'history/frozen'
index=json.loads((root/'history/V17_EVIDENCE_INDEX.json').read_text())['files']
checked=0
for item in index:
 if not item['in_git_source']:continue
 path=frozen/item['path']
 assert path.is_file(),f"Missing: {item['path']}"
 assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256'],f"Changed: {item['path']}"
 checked+=1
fixture=frozen/'institutional_lab_v14/institutional_lab/circular_recruitment.py'
assert hashlib.sha256(fixture.read_bytes()).hexdigest()=='f42790ae5de5bf911960261375eb9e320f38c6a8882bf98ae488204ae4a5dad7'
print(f'PASS: {checked} v17 payload files and historical v14 fixture match staged provenance.')
