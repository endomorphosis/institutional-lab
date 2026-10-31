# Validation and delivery scope — 0.11.0

Validated 2026-10-30. This release adds viability diagnostics and clean controls,
not a newly calibrated human society or a demonstrated evolutionary-stable regime.

## Executed validation

- 711 Python tests: 667 core/model/CLI, 39 empirical and 5 historical native.
  All 667 core cases also pass under optimized Python.
  New coverage is 67 core cases and 13 empirical cases.
- Lean 4.19.0: 304 audited named theorems and 78 regressions, including 26 new
  theorems and 15 regressions. Full build, audit coverage, axiom allowlist and
  no-proof-escape checks pass.
- 59,990 exact semantic cases cover demographic replacement/budget/control models,
  the actual helper functions and a passing finite-screen population-decline
  counterexample. They are not whole-program refinement or an ABM ESS proof.
- Tests verify unchanged actual constitutions, hidden RNG-state pairing, tracing
  neutrality, same-rule identity, all four phenotype vectors and twelve directed
  challenges, ancestry/phenotype separation, fixed discovery-seed selection and
  escrow-inclusive stock checks. Existing physical engines remain unchanged.
- Observed CDC/NCHS benchmark: 16 age-specific fertility observations and 101
  period-life-table rows, source hashes, six-bin independent report cross-check,
  reproducible parsing and a retrospective age-profile benchmark. Parent rerun
  is byte-identical. No simulator parameter was fitted to these observations.

- Clean compact extraction passes full `make test` and the independent retained-
  study audit. Installed0.11 wheel public APIs pass. All archive overlaps and
  source-manifest member hashes match.

## Completed diagnostic analysis

- 384 distinct worlds, each 72 ticks: eight fixed profiles, three ecologies,
  four fertility-care resident vectors and four discovery seeds.
- Only one world passes the operational gate. No profile reaches the declared
  three-of-four seed criterion, so zero held-out invasion worlds are executed.
  Implemented/validated guarded tests are not evidence of unexecuted outcomes.
- Corrected freeze 2026-10-30T05:02:20.517040Z, 19 scientific source/protocol/test
  files. Bundle `d051cd0760ab566db4f7aec3967da7ffd8ddaf8d17d5626a012c2a1a2d19af65`.
- An original attempt completed before a stop took effect. Its no-profile result
  was accidentally exposed during status checking after accounting/burn-in
  corrections had been requested. Exact original sources and outputs are retained
  under `validation/v11_superseded_attempt_20261030T045513`.
- The corrected replay strengthens food accounting to include treaty escrow and
  aligns planned held-out burn-in with diagnostic age. It changes no diagnostic
  physical parameter, seed, profile or selection order. All 384 complete engine
  reports, complete state/RNG hashes and configs match the original attempt.
  This is a disclosed correction, not untouched preregistration or 768 independent
  observations. The planned 72-tick held-out burn-in was not exercised in a main
  invasion assay because the qualifying-profile set is empty.
- Independent audit verifies both 19-file freezes, artifacts and stage links,
  all 384 histories/gates/conservation ledgers and selection, 96 detailed streams
  (242,230 behavior and 14,603 trait events), and six direct-engine replays.
  Three prescribed full-record replays also pass. Independent audit passes under
  normal and optimized Python with explicit checks.

## Limits

The strict finite screen is an operational filter, not a proven necessary or
sufficient condition for persistence. It pools societies and permits some recent
population decline. Its sole passing world has site populations [0,23,5], so
pooled viability cannot mean all governments survive. No political winner or
individual/kin/societal ESS follows. Full four-vector invasion and clean unchanged
institution controls are implemented and unit-tested, but no qualifying baseline
was available for their held-out outcomes. See `docs/VIABLE_INVASION_RESULTS.md`,
`docs/VIABLE_INVASION_FAILURE_TABLES.md`, and the preserved correction record.
