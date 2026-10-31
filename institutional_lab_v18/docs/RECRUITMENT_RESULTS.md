# v0.12 controlled recruitment results

## Scope and provenance

The fixed study completed **384 new worlds × 120 ticks**: three ecologies, four fertility/investment vectors, reserve2/0, maturity2/4 and eight seeds12000–12007. No world was selected or dropped. No political or ESS invasion was run.

Frozen UTC: `2026-10-30T05:28:22.483170+00:00`. Source bundle: `3ce660312edcfc9c4353efabd8d94ae6ec34bb97b3062e8fe3c5c649c5927ca3`.

The initial v0.12 attempt completed384 worlds but failed a verifier-only canonical serialization check: JSON roundtripping converted integer dictionary keys to strings. The original archive and data are retained. The sole checker correction uses deepcopy; all384 same seeded worlds were replayed, not counted as independent evidence. See RECRUITMENT_VERIFICATION_AMENDMENT.md and retained all-row identity audit. This is distinct from the v0.11 escrow-accounting correction.

The prior384-world v0.11 screen and12 overlapping observational replays generated hypotheses; they are not pooled with this sample. All new worlds use renewable-only, low-friction, free-bond, maximum-age24 settings. Maturity changes founder ages, dependent duration and adult reproductive exposure. Investment bundles newborn endowment and ongoing care. Thus neither factor is an isolated estimate of ongoing-care efficacy.

## Overall outcomes

| Ecology | Worlds | Old operational gate at120 passes | Extinct at120 | Mean final population |
| --- | ---: | ---: | ---: | ---: |
| abundant | 128 | 4 | 84 | 6.578 |
| constrained | 128 | 0 | 128 | 0.000 |
| scarce | 128 | 0 | 128 | 0.000 |

### Mechanism interpretation

- No condition passed more than1/8 gate replicates. The four individual passes do not establish a robust validated baseline.
- Higher-investment worlds have exactly zero ongoing-care transfers at maturity2, but positive care transfers in every maturity4 condition. Longer dependence exposes an ongoing-care interval; it does not identify care separately from endowment or the other lifecycle changes.
- All1506 scarce offspring have complete birth+maturity+3 follow-up: none survived that endpoint, none reproduced, and none accumulated an adequately-fed adult person-tick. In constrained worlds246/2643 survived that endpoint, but only13 offspring ever reproduced across128 worlds.
- In abundance, removing the residual-food reserve increases the prespecified average first-reproducing offspring count by10.516 per world and adequately-fed adult exposure by210.125 person-ticks, while final population rises only0.531 on average. This is a finite matched-model contrast, not proof of persistent replacement or a universal benefit.
- These findings separate ongoing care activation and short-run reproductive throughput from long-run persistence. No political or ESS ranking follows.

The unchanged conjunctive gate is evaluated at120 rather than the historical72-tick screen. It is a finite operational diagnostic, not baseline validation, stationarity or ESS. A pass can coexist with loss of individual sites. Raw maturation is not functional recruitment.

## Every condition (eight worlds per row)

Births and first reproduction below are mean offspring counts per world. Age+3 survival is pooled alive / horizon-complete births at birth+maturity+3, **including pre-maturity deaths**; it is descriptive, not a pooled-child significance test. First reproduction counts exclude founders, but late alive offspring remain censored and dead nonreproducers are competing events. No undefined denominator is imputed zero.

| Ecology | Vector | Reserve | Maturity | Gate passes | Mean births | Age+3 alive / exposed | Mean offspring reproducing | Mean care food | Mean fed adult person-ticks (offspring) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| abundant | 00 | 2 | 2 | 0/8 | 268.62 | 1813/2129 | 182.00 | 512.88 | 3698.12 |
| abundant | 00 | 2 | 4 | 0/8 | 255.38 | 1740/2021 | 174.75 | 806.75 | 3309.25 |
| abundant | 00 | 0 | 2 | 0/8 | 287.75 | 1986/2275 | 201.12 | 555.50 | 4070.75 |
| abundant | 00 | 0 | 4 | 1/8 | 269.00 | 1826/2116 | 189.25 | 704.12 | 3530.25 |
| abundant | 01 | 2 | 2 | 1/8 | 237.88 | 1741/1898 | 165.00 | 0.00 | 3523.00 |
| abundant | 01 | 2 | 4 | 0/8 | 229.00 | 1623/1782 | 162.00 | 276.62 | 3113.12 |
| abundant | 01 | 0 | 2 | 1/8 | 248.88 | 1823/1983 | 171.50 | 0.00 | 3655.38 |
| abundant | 01 | 0 | 4 | 0/8 | 250.88 | 1787/1980 | 181.25 | 345.75 | 3519.38 |
| abundant | 10 | 2 | 2 | 0/8 | 307.38 | 1383/2450 | 138.12 | 721.75 | 2366.62 |
| abundant | 10 | 2 | 4 | 0/8 | 511.62 | 1726/4047 | 190.25 | 1807.00 | 3181.50 |
| abundant | 10 | 0 | 2 | 0/8 | 303.00 | 1450/2424 | 143.50 | 701.50 | 2436.38 |
| abundant | 10 | 0 | 4 | 1/8 | 479.88 | 1791/3775 | 193.25 | 1631.12 | 3244.75 |
| abundant | 11 | 2 | 2 | 0/8 | 247.75 | 1493/1980 | 130.50 | 0.00 | 2401.12 |
| abundant | 11 | 2 | 4 | 0/8 | 275.88 | 1599/2207 | 148.88 | 528.75 | 2775.50 |
| abundant | 11 | 0 | 2 | 0/8 | 259.75 | 1645/2070 | 136.25 | 0.00 | 2634.62 |
| abundant | 11 | 0 | 4 | 0/8 | 288.25 | 1699/2306 | 159.50 | 533.62 | 2957.75 |
| constrained | 00 | 2 | 2 | 0/8 | 16.50 | 12/132 | 0.12 | 38.75 | 3.00 |
| constrained | 00 | 2 | 4 | 0/8 | 14.62 | 0/117 | 0.00 | 58.50 | 0.00 |
| constrained | 00 | 0 | 2 | 0/8 | 16.00 | 9/128 | 0.00 | 36.88 | 2.12 |
| constrained | 00 | 0 | 4 | 0/8 | 15.75 | 0/126 | 0.00 | 57.25 | 0.00 |
| constrained | 01 | 2 | 2 | 0/8 | 13.62 | 26/109 | 0.00 | 0.00 | 5.50 |
| constrained | 01 | 2 | 4 | 0/8 | 12.50 | 3/100 | 0.00 | 24.25 | 1.62 |
| constrained | 01 | 0 | 2 | 0/8 | 12.50 | 33/100 | 0.12 | 0.00 | 6.88 |
| constrained | 01 | 0 | 4 | 0/8 | 12.50 | 1/100 | 0.00 | 22.00 | 0.12 |
| constrained | 10 | 2 | 2 | 0/8 | 31.25 | 20/250 | 0.62 | 59.00 | 9.50 |
| constrained | 10 | 2 | 4 | 0/8 | 32.38 | 1/259 | 0.00 | 71.75 | 0.25 |
| constrained | 10 | 0 | 2 | 0/8 | 31.00 | 14/248 | 0.25 | 56.50 | 4.25 |
| constrained | 10 | 0 | 4 | 0/8 | 30.75 | 0/246 | 0.00 | 71.25 | 0.00 |
| constrained | 11 | 2 | 2 | 0/8 | 22.88 | 58/183 | 0.38 | 0.00 | 12.62 |
| constrained | 11 | 2 | 4 | 0/8 | 22.50 | 5/180 | 0.00 | 29.88 | 1.75 |
| constrained | 11 | 0 | 2 | 0/8 | 22.88 | 60/183 | 0.12 | 0.00 | 11.50 |
| constrained | 11 | 0 | 4 | 0/8 | 22.75 | 4/182 | 0.00 | 32.75 | 1.12 |
| scarce | 00 | 2 | 2 | 0/8 | 10.25 | 0/82 | 0.00 | 17.12 | 0.00 |
| scarce | 00 | 2 | 4 | 0/8 | 9.88 | 0/79 | 0.00 | 18.88 | 0.00 |
| scarce | 00 | 0 | 2 | 0/8 | 10.38 | 0/83 | 0.00 | 17.50 | 0.00 |
| scarce | 00 | 0 | 4 | 0/8 | 10.00 | 0/80 | 0.00 | 18.62 | 0.00 |
| scarce | 01 | 2 | 2 | 0/8 | 7.12 | 0/57 | 0.00 | 0.00 | 0.00 |
| scarce | 01 | 2 | 4 | 0/8 | 7.12 | 0/57 | 0.00 | 1.50 | 0.00 |
| scarce | 01 | 0 | 2 | 0/8 | 7.12 | 0/57 | 0.00 | 0.00 | 0.00 |
| scarce | 01 | 0 | 4 | 0/8 | 6.88 | 0/55 | 0.00 | 1.75 | 0.00 |
| scarce | 10 | 2 | 2 | 0/8 | 17.00 | 0/136 | 0.00 | 26.75 | 0.00 |
| scarce | 10 | 2 | 4 | 0/8 | 17.38 | 0/139 | 0.00 | 28.88 | 0.00 |
| scarce | 10 | 0 | 2 | 0/8 | 17.38 | 0/139 | 0.00 | 27.25 | 0.00 |
| scarce | 10 | 0 | 4 | 0/8 | 17.38 | 0/139 | 0.00 | 29.62 | 0.00 |
| scarce | 11 | 2 | 2 | 0/8 | 12.50 | 0/100 | 0.00 | 0.00 | 0.00 |
| scarce | 11 | 2 | 4 | 0/8 | 12.38 | 0/99 | 0.00 | 3.62 | 0.00 |
| scarce | 11 | 0 | 2 | 0/8 | 12.62 | 0/101 | 0.00 | 0.00 | 0.00 |
| scarce | 11 | 0 | 4 | 0/8 | 12.88 | 0/103 | 0.00 | 3.38 | 0.00 |

## Matched factor contrasts

Each entry is the mean of the prespecified same-seed contrasts, averaged across all four strategy vectors (and the other factor level for main effects). Interaction is (reserve0−2 at maturity4)−(reserve0−2 at maturity2). These averages do not replace condition-level seed differences retained in JSON; they do not rank governments or certify a rescue.

| Ecology | Contrast | Final population | Offspring first reproduction | Offspring adequately-fed adult person-ticks | Care food |
| --- | --- | ---: | ---: | ---: | ---: |
| abundant | reserve0_minus2 | 0.531 | 10.516 | 210.125 | -22.766 |
| abundant | maturity4_minus2 | 3.906 | 16.391 | 105.688 | 517.766 |
| abundant | reserve_by_maturity_interaction | -0.562 | 2.656 | 16.125 | -56.719 |
| constrained | reserve0_minus2 | 0.000 | -0.078 | -1.031 | -0.688 |
| constrained | maturity4_minus2 | 0.000 | -0.203 | -6.312 | 22.062 |
| constrained | reserve_by_maturity_interaction | 0.000 | 0.156 | 0.875 | 0.812 |
| scarce | reserve0_minus2 | 0.000 | 0.000 | 0.000 | 0.172 |
| scarce | maturity4_minus2 | 0.000 | 0.000 | 0.000 | 2.203 |
| scarce | reserve_by_maturity_interaction | 0.000 | 0.000 | 0.000 | -0.094 |

## Verification and retained evidence

All 384 physical/mineral/genetic ledgers and phenotype censuses passed runner validation. The three prescribed exact compact-row/full-report replays passed. Three legacy boundary checks passed complete report and instance/RNG identity after removing only the new config field. The source bundle remained unchanged through finalization.

Compact shards retain configurations, initial founder ages, snapshots, per-person/cohort records, trait-copy transmissions and complete state/report hashes. Three full replays retain complete engine reports and states. The artifact manifest hashes each retained file. Source archive and pre-outcome passing test evidence are retained.

The controlled fixtures, rather than stochastic outcome selection, establish bookkeeping and timing: reserve0 does not waive birth funding; endowment/care transfer food without creating it; maturation can precede productive adulthood; first reproduction can occur at the maturity tick. Generalizing these synthetic mechanisms to humans requires empirical calibration and validation.

No parameters, seeds, gates or stopping conditions were altered after the freeze. Any future baseline validation or invasion assay needs a separately frozen design; this experiment does not authorize it.
