# Exact v0.18 restoration

Keep all listed ZIP parts together. `base` and `update` are byte-identical current compact snapshots; choose either one (or both, whose overlap is verified identical). For complete scientific evidence include every raw part. Preserve the external delivery index alongside the payload.

First extract the delivery index alongside all payload ZIPs. Run from that directory, using a NEW destination whose parent exists. `verify_release.py` verifies every listed archive SHA/size and the complete expected member union before restoring:

```sh
python verify_release.py --restore /absolute/path/to/new-v18-extraction
cd /absolute/path/to/new-v18-extraction/institutional_lab_v18
PATH=/path/to/lean-4.19.0/bin:$PATH PYTHONDONTWRITEBYTECODE=1 make test
```

Use Python on a symlink-capable filesystem. The extractor validates all archive hashes/member identities separately through the index workflow, rejects unsafe graph paths, restores every exact relative link text and checks file contents. Do not rely on GUI ZIP extraction. This is not permission to execute main/recovery experiments. Never remove consumed markers. Neither the compact snapshot nor minimal v17/v14 fixture roots claim full historical raw restoration.

SOURCE_MANIFEST.json covers regular v18 source/payload bytes only; the complete-union expected_members map in verification.json additionally binds link text and all sibling recovery/audit/provenance/support members. Final clean tests and invariant checks are in CLEAN_EXTRACTION_VERIFICATION.json, outside the scientific payload.

The verifier expects both compact identity archives listed in verification.json. Their overlap is exact and harmless. Advanced compact-only extraction can use closed_links.py directly with either compact ZIP, but does not restore full evidence or satisfy the complete-union verifier.
