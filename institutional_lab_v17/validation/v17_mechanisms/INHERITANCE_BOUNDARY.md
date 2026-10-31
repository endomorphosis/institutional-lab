# Copy and execution provenance boundary

The v17 worktree was created on2026-10-30 at approximately12:07UTC from v16 while
the separate v16 holdout process was running. Original v16/v15 files were never
edited by this task.

The copy rule explicitly excluded `validation/v16_headroom/results/`, `freeze.json`,
all `.log`/plain `.jsonl` files, caches/build products and files over1MB. Inspection
confirmed **no held-out v16 case/partial result directory was copied**. Copied
`initial_shards/` and `development_seed0_pipeline_smoke/` are inherited setup and
already-completed seed0 development snapshots; they are neither a new v17 run nor
independent evidence. They were not refreshed from later v16 outcomes.

For v17 distribution, prefer excluding both inherited data directories above and
referencing the parent's final sealed v16 package. Keep source, tests, docs and
explicit source-baseline hashes. The v17 implementation source manifest is NOT a
holdout protocol freeze and must not be mistaken for the separate v16 manifest.

The scientific source comparison records35 inherited Python engine files with
identical bytes; only the package `__init__.py` version changes to0.17.0. New physics-
adjacent behavior resides in three added modules and the new neutral fixture.
`V16_SCIENTIFIC_SOURCE_BASELINE.json` records the original frozen-source digests.

## v17 attempts are separate and retained

- The initial integrated transfer attempt failed due to duplicate metadata keywords;
  it was corrected before successful complete neutral controls. No such attempt was
  a held-out/political run or silently promoted as completed evidence.
- `superseded_uncapped_development/` retains three12-tick seed0 replays and source
  hashes from the old cash-only settlement. Its first-tick64-unit dividends were
  startup asset liquidation, not recurring surplus; root required a prospective
  signed-allowance correction. These outputs are not pooled with later controls.
- `development_results_12tick/` and `development_control_12tick.py` preserve the
  corrected12-tick witnesses. The duplicate `development_results/` directory is
  the same earlier output, not another replicate.
- Root then explicitly authorized six120-tick seed0 NEUTRAL development controls:
  fertility1/.65 × closed ceiling72, open ceiling72, natural local26. The script
  fixes these cells, policy rebate0/honest everywhere and fee1 before execution;
  source hashes are captured at process start. Passive cohort tracking adds no RNG
  or decisions. This is development, not a prospectively frozen independent holdout.
  Full compressed reports, cohorts and receipts are under
  `development_results_120tick/`; no outcome-driven tuning or rescue is authorized.

No political branch runner, rollout search, external push/upload or paid compute
has been performed by this implementation task. A future neutral/mechanism freeze
must hash the complete current implementation and declared parameters, not any
partially copied historical result tree.

## Sealed v16 lineage clarification (pre-assay-freeze correction)

`INHERITED_V16_SOURCE_MANIFEST.json` is a **copy-time legacy worktree manifest**
carried by the v16 worktree, not an attestation of the final sealed v16 release and
not a complete inventory of what the v17 copy rule selected. Its exact original
818-entry bytes are preserved unchanged (SHA-256
`556c1c1d4184bd7c0ef48d6efb646fc711000391bc74aeeaaca144edb40c4231`).
Compared with the final sealed v16 manifest, eight shared paths have different
recorded hashes and 1,437 final entries are absent. Do not silently replace this
legacy copy or use it to claim the final v16 results were inherited.

The separate final v16 release manifest has 2,255 payload entries and SHA-256
`7484e2bf32378967418e15400567d194c36b89d265425cb6a703ee51a785ef39`.
It is available in the already-delivered v0.16 delivery index. This is a reference
to the closed, sealed release, not a request to copy its live/full result data into
v17 or pool old trials with new ones.

The true implementation-continuity statement comes from the separately verified
`V16_SCIENTIFIC_SOURCE_BASELINE.json`: all 36 recorded engine hashes match both the
final sealed v16 manifest and the actual v16 engine files. Of these, 35 are unchanged
in v17; only `institutional_lab/__init__.py` changes the package version. New v17
modules and mechanisms require their own validation and prospective freeze. The
machine-readable comparison and exact exception list are retained in
`../v17_release_documentation/LINEAGE_PROVENANCE.json`.
