# Security coalition component 0.26

Current release: **0.26.0**. `security-coalition-enforcement` adds independently funded participation by two or three existing actors, competing lawful/capture blocs and explicit equilibrium multiplicity. The optional integrated selection rule is not endogenous coordination. Joint-deviation diagnostics do not establish coalition-proofness, full societal stability or ESS. See the [model and scenarios](COALITION_ENFORCEMENT.md).

# Credible executive enforcement 0.25

That release: **0.25.0**. `credible-executive-enforcement` separates formal authorization from physical control and executor incentives. The optional integrated bridge uses existing actors and paid operations; the exact standalone game separately computes pure Nash/SPE. Refusal, lawful successor installation and self-capture are distinct choices. No full-society equilibrium, ESS or empirical coercion calibration is claimed. Remaining automatic technologies are disclosed in the enforcement report.

# Ruler preference component 0.24

That release: **0.24.0**. `ruler-preference-frontier` adds conditional exact utility comparisons and Lean incentive limits. Private, kin, favored-group and competitive terms are hypothetical behavioral parameters, not empirically estimated biological traits. Owner/executive exposure and removal costs are separate. Exit can reverse the expected incentive under explicitly exit-dependent preferences. See the [model](RULER_PREFERENCE_FRONTIER.md), [formal scope](BIASED_RULER_FORMAL_SCOPE.md), and [primary evidence](RULER_BIAS_EVIDENCE.md).

# Empirical exit-discipline component 0.23

That release: **0.23.0**. The `empirical-exit-discipline` capability combines measured adult emergency-savings bounds with explicitly hypothetical relocation/response assumptions, an exact three-jurisdiction incentive assay and conditional Lean bounds. It is not measured household mobility, whole-society calibration, a political PufferLib agent or proof of Yarvin's overall thesis. See the [protocol](v23/EXIT_DISCIPLINE_PROTOCOL.md) and [formal scope](EXIT_DISCIPLINE_FORMAL_SCOPE.md).

# Empirical components 0.21–0.22 update

That release was **0.22.0**. The restored synthetic integrated world and
legacy CLI coexist with separately sourced empirical components; restoration
is not empirical coupling or a full-check pass. The [v21 baseline guide](EMPIRICAL_SOCIETY.md)
describes signed migration in demographic projection, ACS household/income
marginals, the measured PUMS household-weighted joint, and optional static closure.
The [v22 CPS guide](../empirical/v22/README.md) describes independent monthly E/U/N
transitions. CPS is not joined to ACS households or demographic age states.
Causal whole-society validity remains false. All unfavorable income, population
and labor comparisons are retained.

Source commands (not new legacy-CLI subcommands):

```sh
python -m institutional_lab.empirical_society --output runs/empirical-baseline.json
python -m institutional_lab.empirical_society --retrospective --output runs/society-retrospective.json
python -m empirical.v22.evaluate --output runs/labor-retrospective.json
```

# Empirical component 0.20 update

The `empirical-demography` capability is a **separate expected-cohort demographic component**, not an empirical calibration switch for the integrated world. It consumes sourced tables or an explicitly supplied serialized profile; table forcing is default. The optional fitted age curve loses to persistence in already-inspected 2025 retrospective assessment. The [profile and CLI guide](EMPIRICAL_DEMOGRAPHY.md) and [calibration scope](../empirical/v20/CALIBRATION_SCOPE.md) define its provisional U.S. target and unsupported causal/coupling claims.

# Integrated release 0.19 update

The new `integrated-society` capability composes previously separated rich dynamics through an explicit new contract. [Integrated engine documentation](INTEGRATED_SOCIETY.md) describes the implementation, tests and limits. The bounded v17/v18 world keeps its old exclusions. The historical audit below remains a source-retention record, not a claim that integration never occurred.

# Features, supported bundles and compatibility

This is a **single current source monorepo**, not a claim that all historical
models can execute together. The current Python implementation retains the
historical feature families while frozen research releases remain provenance.
“Present”, “tested independently”, “compatible in a configuration”, and “validated
scientifically” are different statements.

## Discover without running a study

From the repository root, or after installing the Python package:

```sh
python -m institutional_lab.cli capabilities
python -m institutional_lab.cli capabilities --json
institutional-lab capabilities --json --output capabilities.json
```

These commands only return metadata. They do not run simulations, training,
heldout cells, recovery, or empirical downloads. The JSON schema is
`institutional-lab/capabilities/v1`; it separates feature availability, bundles,
compatibility rules and standalone source components. Metadata lives in
`institutional_lab/capabilities.py` and is checked by `tests/test_capabilities.py`.
It is a curated registry, not automatic proof of behavioral equivalence.

## Feature families

| Introduced | Retained capability | Current source |
|---|---|---|
| v0.1 | Integer-resource kernel, coupled demography, institutional genomes, certificates | `institutional_lab/{kernel,coupled,evolution,institutions,experiments}.py` |
| v0.2 | Society/governance/mobility and paired experiments | `institutional_lab/{societies,governance,mobility}.py` |
| v0.3 | Separate tag cooperation, reciprocity and accountability | `institutional_lab/{tag_baseline,fairness,accountability}.py` |
| v0.4 | Environmental and multilevel resource stress | `institutional_lab/{multilevel,stress_experiments}.py` |
| v0.5 | Costly aid/theft/defense, conflict and spoofable signals | `institutional_lab/conflict*.py` |
| v0.6 | Strategic decisions, commitments, treaties and credit | `institutional_lab/strategic*.py` |
| v0.7 | Gene–culture competition | `institutional_lab/coevolution*.py` |
| v0.8 | Funded internal resistance and replacement | `institutional_lab/resistance*.py` |
| v0.9 | Hypothetical inherited social dispositions | `institutional_lab/social_genetics*.py` |
| v0.10 | Reproductive strategies and finite-resource ecology | `institutional_lab/reproductive_ecology*.py` |
| v0.11 | Viability screening and conditional invasion harnesses | `institutional_lab/{viability_baselines,viable_invasion_experiments}.py` |
| v0.12 | Functional recruitment and explicit liquidity | `institutional_lab/recruitment*.py` |
| v0.13 | Full stress and separate owner/exit/stationarity mathematics | `institutional_lab/{full_stress_experiments,owner_incentives,institutional_stationarity}.py` |
| v0.14 | Circular material/energy and whole-worker resource accounting | `institutional_lab/circular_*.py` |
| v0.15 | Historical resource-envelope holdout, compact-state tooling and audits | `history/frozen/institutional_lab_v15/` — historical reference, not an active port |
| v0.16 | Resource-funded governance and headroom | Circular adapter plus `validation/v16_headroom/` |
| v0.17 | Claims/finance, executable managers, household admission and exit | `institutional_lab/{claims_finance,institutional_mechanisms,household_migration}.py` |
| v0.18 | Original-person action identity, funded exit restriction, actual financial receipts | Current mechanism/finance/migration modules; `validation/v18_assay/` |
| v0.19 | Opt-in rich integrated world with explicit authority and fiscal contracts | `institutional_lab/integrated_*.py` |
| v0.20 | Separate sourced expected-cohort demography and optional descriptive fertility fit | `institutional_lab/{empirical_demography,demographic_calibration}.py`; `empirical/v20/` |
| v0.21 | Separate migration, household/income marginals and measured household-weighted joint | `institutional_lab/{empirical_society,empirical_households,empirical_household_joint,empirical_economics}.py`; `empirical/v21/` |
| v0.22 | Independent sourced CPS E/U/N monthly transition operator and retrospective comparisons | `institutional_lab/empirical_labor.py`; `empirical/v22/` |

The pre-existing CLI experiment commands remain available. Later models also
have Python/module and guarded source-workflow entry points; the new discovery
command is **not** an unrestricted generic study launcher.

## Supported bundles — not a universal composition switch

- **Reference:** kernel/certificates and independent analytical, tag and fairness
  models. Their retention does not make them one shared transition system.
- **Evolving worlds:** historical stress → conflict → strategic → coevolution →
  resistance/social-genetic/reproductive/recruitment families. Each configuration
  retains its own checks, experiment design and tests.
- **Circular worlds:** explicit resource/recruitment coupling, with optional
  funded governance. Physical commitments consume actual food and worker shifts.
- **Bounded mechanisms:** latest claims/control/exit implementation, under the
  restrictions below. This is the current v18 mechanism world, not a replacement
  for every earlier family.
- **Research harnesses:** individually designed, frozen or guarded studies. A
  later assay does not erase or answer the earlier study's scientific question.
- **Empirical components:** separate expected-cohort demography with explicit
  population/rate inputs, signed migration, household/income baseline and independent
  CPS labor transitions; CPS is not joined to ACS/demographic age states. No coupling
  to legacy mating, resources, starvation,
  inherited traits or institutional mechanisms. Those parameters remain unidentified.

### Hard boundaries in the latest mechanism world

`InstitutionalMechanismWorld._initialize_mechanisms` enforces:

1. **No enabled conflict, resistance or social-genetic layers.** Their source is
   retained, but these combinations raise `ValueError`.
2. **Fixed cooperation:** no genetic strength, cultural learning/mutation or
   non-`C` cultures. Private-defection revenue attribution is not implemented.
3. **No legacy copying/exit/monitoring:** `exit_probability`, institutional
   learning/mutation and legacy monitoring cost must be zero. This does **not**
   remove the separately implemented new household-exit mechanism.
4. **Restricted topology and birth accounting:** three one-site jurisdictions,
   funded governance, reproduction cost four, zero investment endowment and
   bond maintenance/reserve, and one pair per parent.

These are substantive accounting assumptions, not obsolete safety switches.
Combining excluded layers requires a new design for phase ordering, revenue and
cost attribution, admission/authority, demographic obligations and integration
tests. Merely removing guards would not implement those semantics.

## Separate native, empirical and formal components

| Component | What is supported | What is **not** claimed |
|---|---|---|
| `native/` PufferLib API | Pinned native **mine-only two-jurisdiction** core with differential/smoke checks | Native harvesting/construction/demographics or the full Python/v18 simulator |
| `native/train_tabular.py` | Centralized joint-action tabular Q-learning through native callbacks | PPO/PuffeRL, decentralized learning, or a learned government |
| `empirical/analyze.py`, `empirical/v07/`, `empirical/v11/`, `empirical/v18_exit_validation/` | Separate observed-data arithmetic and benchmarks | Calibration or empirical validation of the entire simulator |
| `empirical/v20/`, `institutional_lab/empirical_demography.py` | Sourced demographic schedules, deterministic cohort projection and optional three-coefficient age-rate fit | Whole-society calibration, causal demographic mechanisms, independent 2025 holdout, or official forecasts |
| `lean/`, `formal_boundaries/` | Conditional accounting/incentive and boundary theorems; separate proof checks | Whole-program refinement, expected institutional fitness or a political ESS verdict |

Native smoke/differential/training tests and the optional complete upstream CPU
backend check have different dependency and coverage scopes. The latter needs
external raylib; passing the former does not prove that optional backend check
was run. CI labels must keep those scopes distinct.

## Install and evidence boundaries

A Python install (including `pip install -e .`) exposes the `institutional_lab`
package and `institutional-lab` command. An editable install points at the source
checkout, but **does not turn the wheel into the complete research workspace**.
Native, empirical, Lean, validation and historical workflows use the full source
monorepo and their documented toolchains, fixtures and evidence dependencies.
Run source workflows from the repository root as documented in the root README.

Frozen releases and consumed-run markers must not be edited to make current
checks pass. The restored v15 source reference does not include all large raw
runs/initial shards and must not be described as a freshly executed study.
Refer to its restoration inventory and original release manifests for exact
contents and dependencies. No capability listing authorizes a heldout rerun.

## Audit and repaired omissions

See [feature audit](FEATURE_COVERAGE.md), its [machine matrix](FEATURE_COVERAGE.json), and the compact [source inventory](research/source_inventory.json). Native configuration and third-party notices missing from canonical v18 were restored unchanged from v17; [restoration hashes](NATIVE_RESTORATION.json) record the five assets and successful vendor hash verification. These repairs do not broaden the native simulation scope.
