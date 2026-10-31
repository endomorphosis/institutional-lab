# v0.17 delivery and exact-byte, version-separated restoration

## Start with the working package

Extract `institutional_lab_v0_17_update.zip` into an **empty destination**. Keep both
extracted top-level directories:

- `institutional_lab_v17/`: current project source, docs, tests, summary evidence and
  the complete two-state initialization shard.
- `institutional_lab_v14/`: one declared historical test-support module, **not** a
  full v14 release. Run `make test` from the v17 directory, not this sibling.

The support member is
`institutional_lab_v14/institutional_lab/circular_recruitment.py` (21,463 bytes),
SHA-256 `f42790ae5de5bf911960261375eb9e320f38c6a8882bf98ae488204ae4a5dad7`.
Its identical internal source and map are under
`validation/v17_release_documentation/`. No archive member uses `../`.

The separate delivery index contains the actual clean-extraction test result/log,
restoration map, complete source manifest and archive hashes. The compact update
alone is the verified working subset, **not the full retained raw evidence**.

## Restore the complete declared v17 release

Extract every archive listed under `archives` in the delivery index's
`verification.json` into one empty destination: base, compact update and **all** raw
parts. All use the version-specific `institutional_lab_v17/` root apart from the
explicit support member. Overlaps must be byte-identical; reject differing overlaps.
Do not mix changed v16/older source, docs or manifests into this tree.

`SOURCE_MANIFEST.json` covers every retained current v17 payload except itself and
generated caches/build products. Verify each SHA-256 after full restoration. Package
verification additionally covers the manifest bytes and the separately mapped
support member. `member_partition.json` maps exact ZIP paths; union/overlap checks
prove completeness for this declared release. No JSON whitespace, gzip stream,
state, report or earlier retained attempt is normalized, re-encoded or dropped.

This is **not** a claim to restore all historical project data. Legacy datasets
absent from the copy-time v17 tree remain in their prior versioned releases and are
listed in `validation/v17_release_documentation/legacy_prior_release_inventory.json`.
No whole prior archive is reused or silently merged. V16 was separately sealed and
delivered; its final manifest attestation differs from the preserved stale copy-time
manifest, as the frozen lineage record explains.

## Evidence map and reproducibility boundary

- `validation/v17_assay/freeze.json`: approved 157-source freeze and complete matrix.
- `validation/v17_assay/initial_states.json.gz`: both complete typed tick-zero states.
- `validation/v17_assay/results/`: all warmups, planning, commitment, evaluation and
  joint receipts, endpoints, payoffs and original aggregate/summary.
- `validation/v17_assay/audit_sources/`: unchanged frozen audit-source snapshots.
- `validation/v17_final_independent_audit/`: exact final external audit/provenance
  copies, including full retained-results and economic conclusions.
- `docs/ASSAY_RESULTS.md`, `docs/ASSAY_SUMMARY.png`, and
  `docs/THEORY_ALIGNMENT_AUDIT.md`: results, static plot and primary-source framing.
- `validation/v17_release_documentation/`: provenance, reversible interpretation
  link adaptation, plotting source/exact data, historical fixture and release
  reductions. Existing `LINEAGE_PROVENANCE.json` remains a frozen artifact.

Already-frozen verification uses internal evidence, not mutable external siblings.
The freeze constructor's original external audit/plan locations were creation
inputs, not active dependencies for delivered-state verification. Historical
abandoned audit scripts are provenance; use documented explicit project/output
arguments for active audits. Do not rerun the held-out assay to check its archive.

Fresh full tests use Lean 4.19.0; their logs and release index remain outside the
sealed source tree to avoid circular manifests. Local hash verification is not
Library upload. Publication and delivered Library identities are recorded by the
parent delivery, separately from these files.
