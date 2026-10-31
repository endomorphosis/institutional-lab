# v0.13 integrated finite stress results

Completed the frozen 432-world design without changing parameters, seeds or engine source after outcomes. All 432 worlds reached global demographic extinction; none reached the 1000-tick cap alive. **8,383 actual world-ticks were executed**, not 432,000. The first absorbing demographic state ends each trajectory; no later resource-state evolution is claimed.

| Ecology | Worlds | Extinction tick min / median / max | Births | Born individuals ever reaching maturity |
|---|---:|---:|---:|---:|
| Abundant | 144 | 18 / 37 / 63 | 2,897 | 2,783 |
| Constrained | 144 | 9 / 12 / 20 | 939 | 780 |
| Scarce | 144 | 6 / 8 / 10 | 432 | 88 |
| Total | 432 | 6 / — / 63 | 4,268 | 3,651 |

All final viability screens failed (or had insufficient actual history). This is an endpoint diagnostic: extinct endpoints necessarily fail. It is **not a claim that no transient prefix ever met the screen**. Ticks are not biological generations; overlapping generations and histories are retained in cohort replays.

## Enabled mechanisms actually exercised

Retained activation totals include 2,299 raids, 869 combat deaths, 4,207 successful internal migrations, 70 institutional adoptions, 2,201 resistance coalition attempts, 630 coalition wins, 301 treaties, 16,662 credit issues, 7,983 state capital builds, 2,416 private capital builds and 23 state reserve authorizations. Reproduction had 39,449 opportunities, 18,577 fertility-gate successes/attempts, 14,309 subsequent unaffordability failures and 4,268 births. Bond maintenance consumed 85,776 food units. There were 1,093 second-bond births. These aggregate counters are descriptions, not independent samples or estimates of causal effect.

Every implemented layer remained enabled, but not every pathway activated. `resistance_metrics.concession_food` and `conflict_metrics.harvest_intervention_displacement` remained zero across all worlds. The latter concerns a separate intervention path not introduced by this protocol. Other zero-by-world outcomes are retained. Failed exit attempts and distinct attempted/failed executive removals are not instrumented in the inherited engine; they are recorded as measurement gaps, not zero events. Controller turnovers mix succession/replacement and cannot stand in for successful accountability. Profit and owner market-value paths are not implemented.

## Interpretation

The inherited approximation does not solve Yarvin-style residual-claim valuation or maximize an owner cash-flow Bellman objective. It therefore cannot determine whether his proposed package is ESS. Regime adoption, biological descendants and allele inheritance remain different outcomes. Common eventual demographic extinction is not an institutional ranking or ideological refutation. This run is consistent with, but does not prove, the separate ideal fresh-randomness absorption argument; finite seeded PRNG observations cannot establish an infinite-generation theorem.

This is also **not a causal comparison against v0.12 recruitment results**. In addition to enabling interacting layers, it retains the full defaults `defection_temptation=2` and `bond_maintenance_cost=1`, whereas the prior controlled low-friction recruitment assay used temptation5/free bonds. Traits are seeded heterogeneous rather than its homogeneous resident overrides; complementary roles and other design factors differ. No settings were retuned after seeing extinction.

## Reproducibility and verification

- Frozen protocol/effective configs and source archive: `validation/v13_full_stress/design.json`, `sources.tar.gz`.
- All 432 compact raw worlds: `raw_part*.jsonl.gz`; exact actual tick histories, parent outcomes, allele ledgers, institution histories and measurement gaps retained.
- Summary and artifact SHA256 manifest: `summary.json`, `manifest.json`.
- Three preregistered ecology replays match complete retained row hashes exactly, including full report, complete instance/RNG state hash and cohort hash. Full replay artifacts retain those states.
- Read-only post-run aggregate activation totals: `validation/v13_full_activation.json` (descriptive aggregation, no new simulations).
- Focused runner/analytical tests passed; full discovery passed 703 tests. Independent audit passed all 432 row endpoints, contiguous unpadded histories, population/resource balances and source/artifact hashes; see `INDEPENDENT_V13_AUDIT.md`.

The exact incentive examples and fixed-population institutional revision chain are separate analytical models, not retroactive empirical payoffs extracted from these extinct worlds.
