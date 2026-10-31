# Institutional Lab — research archive

The latest completed study is **v0.18**. Start with its [results, limits and verification instructions](institutional_lab_v18/README.md). This is a finite synthetic institutional-incentive assay, not empirical proof for or against a political philosophy.

v18 reports 432 logical branches and 5,280 physical ticks, including 72 verified replay ticks, from two starting states. Its separate formal layer has 35 new results plus two reused results. Published empirical aggregates are not simulator calibration. No ESS verdict is established.

## Repository layout

- `institutional_lab_v18/`: exact compact v0.18 completed release, with recovery, audit and postrun sibling roots retained. Base/update release ZIPs are deliberate byte-identical aliases.
- `institutional_lab_v17/`: exact compact v0.17 release, including Python/C code, tests, Lean proofs, protocols, empirical source attribution and selected evidence.
- `institutional_lab_v14/`: the single frozen historical fixture required by v17 parity tests; **not** the full v14 release.
- `history/`: archive checksums, archive member inventories, full v17 evidence inventory and original release verification records.
- `tools/`: integrity verification for this prepared source snapshot.

The source layout is intentionally unchanged: flattening it would break historical fixture paths and invalidate provenance. Original historical versions are archived snapshots, not reconstructed Git commits. No historical commit dates or author identities have been fabricated.

## Run verification

Requires Python 3.10+, a C11 compiler, Bash and the pinned Lean **4.19.0** toolchain. See [requirements](institutional_lab_v17/REQUIREMENTS.md).

```sh
python3 tools/verify_snapshot.py
python3 tools/verify_v18_snapshot.py
cd institutional_lab_v18
make test
```

Do **not** rerun held-out scientific cells merely to verify delivered bytes. `make test` exercises software/proof checks; full scientific reproducibility requires the separately listed raw evidence and documented protocols.

## Complete history and large evidence

**Earlier versions are preserved, not generally deprecated.** Use the [version-by-version index](history/VERSION_INDEX.md) for v0.1–v0.18 filenames, purposes, dependencies and genuine recovery gaps. The code view contains compact current snapshots; historical full releases and large evidence are separate release assets.

[Release asset inventory](history/RELEASE_ASSETS.json) records the locally available generated project release archives and their SHA-256 hashes. [Coverage](history/COVERAGE.md) distinguishes available files from unverified historical completeness. Large raw evidence and generated release ZIPs are deliberately not committed to Git and no LFS billing is enabled. They must be uploaded separately as release assets before this repository can be described as containing **all** available work. Inventory entries marked `not_uploaded` are not download links or claims of publication.

V18 is now completed; v17 remains separately preserved. See [release status](history/DEVELOPMENT_STATUS.json).

## Attribution and licensing

Original empirical references, source manifests, third-party vendor notices and methodological limitations are preserved. No new software/data license has been selected; inclusion does not grant rights beyond those provided by the original rights holders. Review those terms before redistribution beyond the intended private repository.
