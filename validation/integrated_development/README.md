# New integrated-engine development checks

Run from repository root:

```sh
python -m unittest tests.test_integrated_cross_layer -v
python -m validation.integrated_development.run --output validation/integrated_development/results.json
```

The second command intentionally exits nonzero if any declared interaction witness is absent. Numerical/unit acceptance and interaction coverage are separate: a green unittest result does **not** override a `blocked` scenario.

## Fixed scope

- 15 development trajectories, all seed 0, 6–12 ticks; 30 novel founders (10 per site). Exact configs are in results and `scenarios.py`.
- Six focused cases, three ecological envelopes, six ablations. No historical study fixture, held-out seed, retained study runner, seed search or fabricated successful action.
- Initial state is constructed by the public new-engine constructor, not an imported historical world or `__class__` rewrite. Initial state/hash and final state/hash are retained in the compressed detail file. No scripted decisions or artificially incremented outcome counters.
- Reports retain all native event streams, actual adapter journal, phase order and per-tick independent audits. Native event co-occurrence alone does not establish a complete causal receipt decomposition.
- Report format: readable `results.json`; exact complete evidence in deterministic `results.full.json.gz`. Both include source SHA256 hashes. These are development artifacts, not datasets for empirical estimation or evolutionary-stability certification.

## Current verified results

All 15 fixed trajectories complete independent food/biomass, material, energy/heat, population/trait identity and labor exclusivity checks. The suite found two real integration defects that the core author corrected: migration's `destination` metadata collided with the journal account argument, and post-politics migration left live political-contact cache edges pointing across jurisdictions.

The current fixed matrix has 13 passing witness sets and two explicit blocked sets:

- `conflict_finite_labor`: with the original preference settings, the fiscal-feedback version chooses no raid, so combat displacement is absent. The additional deliberately pro-raid doctrine contract exercises actual authorized paid raids, theft and exclusive finite-industry labor without changing this original matrix.
- `resistance_turnover`: funded coalition victory/controller replacement occurs, but the original case does not buy repression. The additional high-rent extraction contract exercises actual privately funded security/repression.

`migration_claim_descendant` now witnesses successor-slot cash payments after fiscal-feedback integration. An additional accelerated-lifecycle contract independently verifies actual parent death, genealogical succession, original issuer/slot, and exactly one journaled payment, and positive dormant-slot deposits with independent per-escrow-account reconciliation. A positive dormant-escrow release is not claimed; with age-unrestricted living-descendant succession and no posthumous births, a truly extinct lineage cannot naturally create a later heir. Prior blocked results (including absent successor dividends before that core change) are retained as `original_matrix_results.json` and `original_matrix_results.full.json.gz`; they are historical engineering diagnostics, not independent studies.

The additional full-step authority test naturally produces a funded diversion, executive migration, a stale actor-bound audit at the next opening, and current-authority stipends. Its observer wraps settlement only to capture the real executive; it does not change decisions. Fiscal timing tests observe native grievance learning and verify opening costs enter the current political round, while closing tax/rebate enters the next round, once per signal.

The unittest contracts additionally verify actual paid/endowed births and parental sources across all trait families, bounded cash payouts, paid raids/theft alongside finite industry, actual funded political turnover, private-genotype non-leakage into a public-marker aid forecast, disabled-channel quietness, zero-energy atomic rejection, pure admission quotes and zero-fee liquidity requirements, invalid-action atomicity, no-birth control, and repeatability.

## Remaining detailed acceptance gaps

The much fuller design in `docs/research/integration_design/VALIDATION_PLAN.md` remains a design specification, not a claim that every branch is implemented here. In particular:

- Actor-bound political authority, stale audit and current stipend contracts are covered; physical private-equipment-owner turnover and stale equipment-consent branches remain distinct and need dedicated tests.
- Immediate hidden help/exploitation allele flips preserve affinity, verification probability/outcome/costs/RNG and public-marker aid forecasts. Bias-off relabeling preserves admission; separate affiliation and doctrine coefficient tests isolate their immediate decision terms, and a public-need policy-weight test isolates its own score contribution. This does not claim whole future trajectories remain unchanged after behavioral alleles or preferences change.
- The fixed manifest does not prove private production caused any particular tax or claim payment: this API explicitly taxes post-politics surplus holdings and distributes fungible treasury cash, not operating income.
- Admission proves current-funded buffers, not future production or survival; its observations are net stock changes with actual observed meals, not causal receipts.
- Abundance/constrained/scarce labels use constructor ecology stocks plus declared food settings; they are not calibrated ecological regimes or a one-factor energy/shift sweep.
- Complementary reproductive roles (including funded second-bond births) and mutation probability 1 for all four inherited trait ledgers now have actual full-step tests alongside cash claims and migration. The suite does not exhaust every malformed/stale authorization boundary or intermediate mutation-rate calibration.

No institutional ranking, claim of universal scarcity-induced conflict, genetic superiority, sustainability or human calibration follows from these checks.
