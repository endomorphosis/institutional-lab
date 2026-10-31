# Exact-byte v0.16 restoration and verification

## Small working package

Extract institutional_lab_v0_16_update.zip into an empty destination. It supplies
portable current code/docs/tests, summary evidence and all six complete initial-state
shards. It is sufficient for the verified clean make test and all 36 tick-zero checks,
but is deliberately not all raw/historical evidence. See CLEAN_EXTRACTION_VERIFICATION.json.
Keep both extracted top-level directories: institutional_lab/ is the project and
institutional_lab_v14/ contains one exact historical test fixture, not the full
v14 release. Run make test from institutional_lab/. The fixture's safe path is
institutional_lab_v14/institutional_lab/circular_recruitment.py; no ../ member is used.
Its hash and internal source copy are declared in SUPPORT_MEMBERS.json.

## Full source/data restoration

Extract every archive listed under archives and prior_required_archives in
verification.json into one empty destination. The main root is institutional_lab/;
the compact update also supplies the declared sibling test-support member above.
Use all listed raw parts, not a selected subset. Overlaps were independently hashed
and are byte-identical. Refuse any differing overlap. Do not extract this delivery
index as though it were a simulation payload or add it to SOURCE_MANIFEST.json.

SOURCE_MANIFEST.json is the exact complete SHA-256 map for every retained payload
file in the final source tree (excluding itself and generated caches/build products).
Verify every manifest entry after restoration. The full union also includes the
manifest itself and the separately mapped support member; their hashes are checked
in package verification. member_partition.json gives full ZIP paths for new archives;
required prior archive contents retain
their original layouts and bytes. No JSON, gzip, state, report or historical attempt
was rebuilt through data reencoding. Seven historical payloads omitted by the initial worktree copy were restored
verbatim from unchanged prior ZIPs; another 42 inherited payloads were restored
verbatim from v0.14 and verified against its retained manifest. See the
rehydration provenance under institutional_lab/validation/v16_release_documentation/.

V0.15 remains a separately sealed release, not a dependency or a pooled panel.
Historical v0.8 Space raw parts remain outside the inherited source manifest under
their original retention contract; they are not claimed to be in this union.

## Test scope

clean_make_test.log is the fresh complete test log from v16_release_check, outside
the sealed release tree. The clean verification records current tests and all 53
frozen hashes, loads all 36 retained initial states and constructs all 36 worlds at
tick 0 with state/RNG parity. It executes zero held-out trajectory steps. Archived
scientific result checks are not new independent simulations. The freeze is
72b573979acf800e1bc9cf38cf455054c4a01c1e71b64ee925c9dc4e66b64e9e.

The first compact candidate ran 824 model tests with one missing-fixture error and
did not reach empirical/native/Lean stages. That failed log/status and the declared
packaging-only correction are included in this index. No frozen test, model,
criterion or scientific outcome was changed to fix portability. The corrected
clean extraction is fresh, and no held-out simulation is repeated.

Package hashes prove local construction and verification, not Library upload.
