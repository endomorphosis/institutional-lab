#!/usr/bin/env python3
"""Check compact v18 bytes and frozen source maps. Does not construct study worlds."""
from pathlib import Path
import hashlib,json
repository=Path(__file__).resolve().parents[1]
root=repository/'history/frozen'
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
idx=json.loads((repository/'history/V18_COMPACT_INDEX.json').read_text())
for e in idx['files']:
    p=root/e['path'];require(p.is_file() and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'],'Payload changed: '+e['path'])
for name,key,expected,count,base in [
('institutional_lab_v18/validation/v18_assay/freeze.json','freeze_hash','1ba3e21e14b6cc7c1afe276e92ad60254ce19c317e73598fb7a1207fb4180946',74,root/'institutional_lab_v18'),
('v18_recovery/recovery_freeze_portable.json','recovery_hash','119b2bc0835a07dedccace4a83a280700558f9689cef7919ff54bb6b51f4c154',14,root),
('v18_recovery2/recovery2_freeze.json','recovery_hash','7152a8af9b853130a1243ec0a52c422a05bbafeb87f1404a12f38977118a0dd5',10,root)]:
    d=json.loads((root/name).read_text());given=d.pop(key)
    require(given==expected==hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'Freeze identity: '+name)
    require(len(d['sources'])==count,'Freeze count')
    for rel,h in d['sources'].items():
        p=base/rel;require(p.resolve().is_relative_to(root.resolve()),'Source escapes repository');require(sha(p)==h,'Frozen source changed: '+rel)
    print(f'PASS: {count} frozen source hashes, {name}')
seal=root/'v18_audit/FINAL_AUDIT_SEAL.json'
require(sha(seal)=='186d1a9c066e94c90cf9b1a39cdc0a32e5d7b95a2b02c85bee9d3baa9bd94f08','Independent audit seal identity')
entries=json.loads(seal.read_text())['files'];require(len(entries)==81,'Audit file count')
for name,e in entries.items():
    p=seal.parent/name;require(p.resolve().is_relative_to(root.resolve()),'Audit path escapes repository')
    require(p.stat().st_size==e['bytes'] and sha(p)==e['sha256'],'Audit sealed file: '+name)
print('PASS: independent 81-file audit seal')
print(f"PASS: {len(idx['files'])} compact members; no study worlds or scientific runs executed. Full raw logical graphs require release companions.")
