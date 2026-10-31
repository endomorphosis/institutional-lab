# Institutional Lab

One current development monorepo for auditable institutional, ecological, evolutionary and game-theoretic simulations.

**Software: 0.19.0. Latest completed historical scientific assay: v0.18.** The new opt-in [integrated society engine](docs/INTEGRATED_SOCIETY.md) combines social conflict, resistance, inherited traits, reproduction, resources and institutional adapters under an explicit shared execution contract. This is synthetic research integration, not empirical human calibration or an ESS verdict.

## Start here

```sh
# Python 3.10 or later; the simulation package has no third-party Python dependencies.
python3 -m pip install -e .
institutional-lab capabilities
institutional-lab capabilities --json
institutional-lab --help
institutional-lab integrated --config examples/integrated_config.json --ticks 8 --output run.json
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

## Verify the checkout

Python, Bash, a C11 compiler and **Lean 4.19.0** are required for the aggregate check. Put the pinned Lean tools on PATH, then run:

```sh
make check
```

The integrated 0.19.0 checkout passed **1,074 Python tests**, native sanitizer/differential checks, and both Lean layers, including **20 new conditional ledger theorems and 28 regression examples**. See [release verification](validation/integrated_development/RELEASE_VALIDATION.json) and [the integrated engine guide](docs/INTEGRATED_SOCIETY.md). The 15 development trajectories all pass numerical checks; two original positive-event coverage targets remain explicitly unmet and are covered by separate targeted contracts. Local checks are not empirical model validation.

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
