# Neutral120 source reconciliation

The source snapshot is a literal copy, **not a reconstructed previous revision**. All four source hashes embedded in each of the six original120-tick outputs match this snapshot and the live project. The core hash is `5035e5091f9a65a6e86435e86deac63cc229dd9cb7b3825fe13f7f0ef1b6fdf1`; this exact file already contains `financing_contribution`. No post-control source amendment was found. `amendment.diff` is empty for that reason. Original outputs were read and hashed, not modified.

The original controls contain zero financing-contribution events. This does not establish missing instrumentation: the code emits these receipts only for actual private opening finance, and the controls may have none. This condition is being independently checked. Any replay will be labeled a paired deterministic verification of the same six seed0 controls, not additional independent cases.

## Resolved

Each original control has zero positive private-opening funding debits and zero `financing_contribution` events; event absence is therefore consistent with this exact source. The independent auditor confirmed that the mismatch concern was an inference rather than a failed hash check, and re-audited all six original controls against current source: PASS6/720 ticks, byte-identical audit output. Root canceled the unnecessary replay request. **No replay was performed and no source amendment is claimed.**

`SOURCE_RECONCILIATION.json` lists all six original raw-file SHA256 values, each run's four captured source hashes, the matching exact snapshot, and the zero-private-financing checks. The independent audit remains under `v17_independent_audit/`; its owner maintains the corrected verification note.
