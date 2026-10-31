# Institutional Lab

One current development monorepo for auditable institutional, ecological, evolutionary and game-theoretic simulations.

**Software: 0.20.0. Latest completed historical scientific assay: v0.18.** The [integrated society engine](docs/INTEGRATED_SOCIETY.md) remains synthetic research integration, not empirical human calibration or an ESS verdict. The new, **separate** [empirically anchored demographic component](docs/EMPIRICAL_DEMOGRAPHY.md) projects expected cohorts using sourced population, mortality and birth-rate inputs. It does not calibrate or replace the society engine's mechanisms.

## Start here

```sh
# Python 3.10 or later; the simulation package has no third-party Python dependencies.
python3 -m pip install -e .
institutional-lab capabilities
institutional-lab capabilities --json
institutional-lab --help
institutional-lab integrated --config examples/integrated_config.json --ticks 8 --output run.json
# Separate demographic component; source directory required (not bundled in wheel).
institutional-lab empirical-demography --profile empirical/v20 --months 12 --output runs/demography.json
```

Without installation, use `python3 -m institutional_lab.cli` in place of `institutional-lab` from this checkout. Editable installation is the supported full-monorepo development workflow. The Python wheel contains the simulation package, not a bundled Lean compiler, native toolchain, empirical workspaces or historical datasets.

## Current code, directly browsable

- [`institutional_lab/`](institutional_lab/): the single supported Python package and CLI, including the retained historical model capabilities.
- [`tests/`](tests/): current regression, invariant, integration and parity tests.
- [`native/`](native/): bounded native kernel and training checks. Native coverage is not equivalent to every Python model feature.
- [`lean/`](lean/) and [`formal_boundaries/`](formal_boundaries/): pinned Lean proofs, exact arithmetic checks and explicit limits on interpretation.
- [`empirical/`](empirical/): separate observed-data and published-aggregate checks. These do not calibrate every simulation parameter.
- [`validation/`](validation/): current experiment/audit tooling and required input fixtures; executing a new study requires a new protocol and output location.
- [`examples/`](examples/) and [`docs/`](docs/): examples, model documentation and usage.
- [`history/frozen/`](history/frozen/): immutable reference code and evidence needed to reproduce historical comparisons. These are not competing active package versions.

See the [capability catalog](docs/FEATURES.md), [migration guide](docs/MONOREPO_MIGRATION.md), and [historical version index](history/VERSION_INDEX.md).

## Empirical demographic scope

The v0.20 starter target is **provisional U.S. national**, not a universal human model. Default empirical table forcing initializes July 2024 population estimates and holds 2024 period rates fixed, with no migration. Projection counts are calculated expected masses, **not observed calendar-year totals or official forecasts**. A three-coefficient fertility curve is available only through an explicitly selected fitted profile. In already-inspected 2025 retrospective assessment, it **fails to beat 2024 age-profile persistence** (weighted RMSE 4.055 versus 2.414 births per 1,000 female-years). Table forcing remains default.

See the [CLI/profile guide](docs/EMPIRICAL_DEMOGRAPHY.md), [source manifest](empirical/v20/source_manifest.json), [calibration scope](empirical/v20/CALIBRATION_SCOPE.md), [parameter registry](empirical/v20/PARAMETER_REGISTRY.json), and [bounded numerical acceptance report](validation/empirical_demography/acceptance.json). Economic, political, mating, cultural and inherited behavioral mechanisms remain empirically unidentified. Numerical convergence is not empirical uncertainty or whole-society validation.

## Verify the checkout

Python, Bash, a C11 compiler and **Lean 4.19.0** are required for the aggregate check. Put the pinned Lean tools on PATH, then run:

```sh
make check
```

The earlier integrated 0.19.0 checkout passed **1,074 Python tests**, native sanitizer/differential checks, and both Lean layers, including **20 new conditional ledger theorems and 28 regression examples**. See its [release verification](validation/integrated_development/RELEASE_VALIDATION.json) and [integrated engine guide](docs/INTEGRATED_SOCIETY.md); this is a historical verification record, not a claim about the current checkout. Its 15 development trajectories all pass numerical checks; two original positive-event coverage targets remain explicitly unmet and are covered by separate targeted contracts. Local checks are not empirical model validation.

The check verifies retained historical bytes and runs current Python, native and formal tests. It does **not** rerun consumed scientific trials, recoveries or held-out experiments. Component commands are `make python-test`, `make native-test`, `make lean-test`, `make verify-history`, and `make historical-tools-test`. The last runs bounded v15 development/preflight tests, not its held-out study.

## Features versus supported combinations

The package retains resource accounting, renewable/nonrenewable resources, governance, mobility, fairness/tag cooperation, conflict, strategic commitments, gene–culture abstractions, resistance, reproductive ecology, recruitment, circular resources, household exit and institutional incentives.

The preserved v17/v18 InstitutionalMechanismWorld still enforces its bounded-assay exclusions. The new IntegratedSocietyWorld composes the rich layers with different, explicit treasury-cash, authority, fiscal-feedback and admission contracts. Do not transplant old assay conclusions into the new engine or assume every historical optimizer/technology has become interchangeable. See the integrated guide and capability catalog for exact boundaries.

Inherited dispositions and signals are hypothetical model variables, not identified human ethnic genes. Formal proofs establish the stated mathematical/software properties under their assumptions, not empirical truth of the full human-society model.

## Historical evidence and large data

You do not need to extract release ZIPs to browse or develop the current software. Current source and required regression fixtures are ordinary files in this repository. Legacy fixed-seed experiment launchers are replay/exploration tools, not fresh-study attestations; see the migration guide. Frozen historical source maps and audit seals remain separately verified under `history/frozen/`.

Large generated trajectories and raw research datasets are not duplicated into Git. The [artifact inventory](history/RELEASE_ASSETS.json) and [coverage record](history/COVERAGE.md) describe available evidence and genuine recovery limits. Prior archive uploads are incomplete; do not infer remote availability from an inventory filename. Historical failed/superseded attempts remain documented and are not pooled as independent observations.

The latest v0.18 assay and its limits are preserved in the [frozen release documentation](history/frozen/institutional_lab_v18/docs/v18_release/). The standalone Self-Enforcing Exit project is a separate repository, not an implicit dependency of this simulator.

## Licensing and publication

No new open-source license has been selected. Preserve third-party notices and empirical source attribution. The intended repository remains private. There is no automatically executing CI workflow in this consolidation; `make check` is the local verification entry point.
