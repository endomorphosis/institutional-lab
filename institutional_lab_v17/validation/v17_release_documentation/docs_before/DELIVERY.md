# v0.17 separate local preparation

This tree contains the neutral institutional substrate and bounded development
controls only. No political branch run, held-out mechanism execution, external
push/upload or release package is performed by this implementation task. Read
`docs/NEUTRAL_INSTITUTIONAL_SUBSTRATE.md`. All v16/v15 source and frozen results
remain untouched. Earlier delivery sections below are historical.

# v0.16 local prospective worktree

This tree adds funded governance headroom implementation/tests and seed0 development
evidence. No v16 held-out experiment or political comparison has been executed.
Start with `docs/GOVERNANCE_HEADROOM_MODEL.md` and
`validation/v16_headroom/PROTOCOL_DRAFT.md`. No new package/upload/push is performed
by this implementation task. Historical delivery instructions below refer to their
named older releases. Large old raw outputs/caches/build products were not all
copied; their historical source remains in the untouched v14 tree.

# v0.14 delivery and reproducibility scope

This release contains the opt-in circular-resource implementation, population/resource
assessment, deterministic and actual-adapter controls, independent audits, exact
formal/runtime bridge and preserved engineering amendments. Start with
`docs/RESOURCE_POPULATION_DESIGN_ASSESSMENT.md`, not the historical v0.13 extinction
verdict alone. Renewable electricity is held constant at the delivered boundary;
no astronomical scenario is included.

This document describes the v0.14 tree. Packaging, archive names, publication and
upload verification are separate delivery actions; this documentation update does
not claim an archive was built or uploaded. Earlier historical archive references
below are retained as history, not instructions to substitute v0.13 for v0.14.

## Verify this tree

```sh
PYTHONDONTWRITEBYTECODE=1 make test
PYTHONDONTWRITEBYTECODE=1 python -O -m unittest discover -s tests -v
```

`make test` runs core, empirical and native Python tests, native compiled checks,
and the Lean build/audit/regressions. It requires a C toolchain and pinned Lean
4.19.0. No new paid service or external runtime dependency is introduced. The
final release verification logs are in `validation/v14_release_final/`: 814 Python
tests, 770 optimized core tests, native differential checks, 336 audited Lean
theorems and 97 regressions pass. See `VALIDATION.md` for exact scope.

## Evidence to retain

- `validation/v14_analysis/`: original 432-world audit, independent checks and
  preserved source/test/hash amendments, including reporting-only repair.
- `validation/v14_controls/`: reference/hunger controls, same-three coupled runs,
  prior attempted outputs and exact parity checks. Complete current reports are
  in `coupled_results_lineage_report/`; earlier outputs remain provenance.
- `docs/CIRCULAR_RESOURCE_MODEL.md`, `docs/CIRCULAR_FORMAL_BRIDGE.md` and
  `docs/RESOURCE_POPULATION_DESIGN_ASSESSMENT.md`: boundaries and interpretation.

The three accepted coupled cases are one-seed implementation controls, not a
multi-seed survival estimate. Energy rejection does not cause demographic collapse
in its twin; mandatory childcare and indefinite stationarity remain unresolved.
No main 128-world factorial or society ranking was performed in this release.
Do not treat historical full-stress reproduction commands as the new validation
study or rerun them to imply a corrected-engine comparison.

## Historical v0.13 delivery record (unchanged)

### v0.13 delivery

`institutional_lab_v0_13_update.zip` contains current code, proofs, tests, reports,
observed benchmarks, full new stress data/replays and exact analytical outputs.
Extract its `institutional_lab` folder. It is sufficient for this release's tests
and independent new-model audit. The integrated answer is in
`docs/INFINITE_GENERATION_VERDICT.md`.

Full historical restoration uses current base + update + data_v12, plus the
previously saved verification_original(v0.12), data_v11(v0.12), data_v10(v0.11)
and data_v09(v0.10) archives. All overlapping members are identical. Historical
v0.8 raw data remain in 11 unchanged Space parts outside this manifest. Earlier
source freezes can be recovered from previous saved versions.

```sh
python -m unittest discover -s tests
python -m unittest discover -s empirical/tests
python validation/check_infinite_limit_premises.py
python validation/check_independent_v13_audit.py
python -m institutional_lab.institutional_stationarity
python -m institutional_lab.full_stress_experiments --output-dir /tmp/full-stress-reproduction --freeze
python -m institutional_lab.full_stress_experiments --output-dir /tmp/full-stress-reproduction --workers 4
```

Use a fresh reproduction directory. Full `make test` additionally requires a C
toolchain and Lean 4.19.0. The full simulation executes at most 1000 ticks per world,
stopping at demographic extinction. The separate infinite-time proof is conditional
on ideal random draws; no program literally simulates infinitely many generations.

No new external runtime dependency, paid service, empirical fit or PufferLib
training is introduced. Complete new compact trajectories are retained; omitted
all-world legacy histories require source/config/seed replay.
