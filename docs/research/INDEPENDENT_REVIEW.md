# Independent release review — 2026-10-31

Scope: read-only review of the current monorepo consolidation, plus an isolated temporary wheel build. No scientific runs, network, authentication, publication or full-suite rerun. The parallel layout agent owns aggregate-test evidence.

## Findings identified and subsequently resolved

1. **High — consumed v18 RNG continuations can be presented as fresh again.** `validation/v18_assay/runner.py:30–56,138–143` uses fixed historical design seeds and the fixed `v18-owner-exit-fresh-v1` RNG domain. `freeze()` does not inspect frozen exposure evidence. A different manifest path with the updated current sources creates a new hash and therefore a new `consumed_<hash>` marker; the historical marker cannot prevent this. The emitted scope still says “fresh RNG continuations.” Refuse creation/execution of this retired design, or require a genuinely new reviewed protocol/RNG domain with exposure checks. Do not change immutable historical code to fix this.
2. **Medium — v16 freshness scan does not cover relocated/omitted evidence.** `validation/v16_headroom/runner.py:345–350,368` scans only active `validation/**/attempt.json` for fixed historical case IDs. Historical content is now under `history/frozen`, and the compact repository omits many raw attempts. Consequently an empty scan cannot establish unexposed historical seeds. Include explicit historical provenance/exposure metadata, or mark/block the retired design rather than treating absent raw files as non-exposure. No historical matching v16 attempt files were present in this compact tree; this is a guard-coverage defect, not a claim that a specific included attempt was overlooked.

## Verified passes

- Setuptools namespace discovery with the root configuration returns only `institutional_lab`. Frozen v17/v18 pyprojects do not become installed package candidates.
- Temporary isolated wheel build succeeds: `institutional_lab-0.18.1-py3-none-any.whl`, 45 members, only `institutional_lab/` and its dist-info. Console script targets `institutional_lab.cli:main`. Build used copies of package/config outside the repository, and no network. Full research workspaces are correctly documented as checkout-only, not wheel payload.
- Current Python module bytes differ from frozen v18 only in `__init__.py`, `cli.py`, and new `capabilities.py`; no physical-model module change detected.
- All five native restoration entries byte-match the named v17 originals and recorded hashes.
- Historical verifiers explicitly resolve `history/frozen` and passed: 1,880 v17 files plus v14 fixture; 1,817 compact v18 members; 74/14/10 source graphs; 81-file audit seal; 51 restored v15 members with 47-source/160-cell freeze verification. These verifiers do not silently certify modified active source.
- Root README, FEATURES, MONOREPO_MIGRATION and PUBLISHING clearly separate software 0.18.1 from scientific v0.18; explicitly disclose unsupported model combinations, native/formal scope, omitted large evidence, partial archive uploads and private publication intent.
- v17 active freeze now requires explicit audit/plan inputs and includes frozen history in its seed scan. Current v18 baseline decisions resolve explicit frozen reference paths. No hard-coded `/workspace`, `/home` or `/tmp` dependency found in scanned active Python/shell/C files.
- Tree scan excluding `.git`: 4,537 files, largest 3,196,701 bytes, no symlinks or GitHub workflow files. No common GitHub token, AWS access-key or private-key signatures found. This is a targeted scan, not a guarantee that every possible credential format is absent.

## Limits / release condition

Do not interpret package build or historical byte checks as a new scientific validation. Full Python/native/Lean results and remote publication identity are not independently established by this review. The two identified migration-specific freshness defects are resolved as recorded below. Preserve the reviewed frozen bytes and require the parallel final aggregate check before publication.

## Older-runner follow-up

No moved-history exposure scanner was found in active v11–v14 validation tooling. Preserved package launchers use fixed historical seeds with destination-local overwrite checks: `viable_invasion_experiments.py:364+`, `recruitment_experiments.py:199+`, and `full_stress_experiments.py:74+`. The v11 generated design also repeats a historical correction chronology as `correction_note`. This predates consolidation and is not a new path regression. Current README and migration documentation now explicitly warn that these launchers provide historical replay/exploration and do not establish fresh held-out evidence or new chronology attestations. No broad scientific-module change was needed.

## Final guard re-review — PASS (bounded scope)

- The v16 active freeze now rejects all retired fixed-design seeds 16001–16008 before source snapshots, output writes or world construction. Its original consumed design cannot become a new holdout merely by relocation.
- The v18 active freeze requires an explicit nonlegacy RNG domain before output/world work; rejects the historical domain; scans declared domains and actual nested RNG maps in included active/frozen/run/evidence JSON records; and labels reused historical contexts and starting states honestly.
- The v18 reader requires schema v2 and nonlegacy domain, checks the freeze digest/source graph and derived actual RNG maps. Copying an original schema-v1 historical manifest to another path therefore does not permit active execution. Execution consistently derives continuation streams from the bound manifest domain.
- Independently reran all eight metadata-only exposure-guard tests: PASS (0.004 s); no worlds or scientific runs. Re-ran v18 graph verification: 74/14/10 source graphs, 81-file audit seal and 1,817 compact members still PASS.
- This is not a global freshness registry: the scan is limited to included uncompressed JSON records, and current schema manifests retain per-path consumed markers rather than global anti-copy enforcement. Compressed/external/omitted evidence must be reviewed separately under a new protocol. Documentation does not claim unseen states or independent replications.

**Independent release-review decision:** no remaining blocker within this consolidation audit's scope. Final aggregate Python/native/Lean test evidence and exact remote tree verification remain the owning agents' release gates.
