# Mobility scoring-population sensitivity

Run from repository root:

```sh
python3 -m empirical.residential_mobility.composition_audit
python3 -m unittest empirical.tests.test_residential_mobility_composition -v
```

The retained report is
`validation/residential_mobility_composition/report.json`. All seven existing
shrinkage baselines are retained unchanged, including unfavorable baselines.
The coefficient is still fitted on 2022→2023, and predictions still use 2023
profiles. This audit changes **only the scoring population** for the same 2024
conditional state-age outcomes:

- Prior-population weights: 2023 estimated state-age masses normalized across
  all 51 states/DC and 15 age bins.
- Target-population weights: the original 2024 estimated state-age masses.

No row is dropped, no coefficient is refitted, and no population mass is forecast.
Source hashes and all 765 exact rational weight pairs are retained. All calculations
of scores, weight changes and bounds are rational; only displayed aggregates are
converted to binary64. This is not a census of independent survey respondents.

## Result

The total variation between the two population-weight vectors is
0.009352797700499016. Calibrated blend minus local state-age persistence:

| Metric | 2023 weights | 2024 weights |
|---|---:|---:|
| Total variation | -0.000179099882731 | -0.000177898138658 |
| Excess Brier | -0.0000188067764332 | -0.0000187522868011 |

Negative means the blend has lower aggregate loss. The favorable aggregate
ordering therefore survives fixing weights to the prior-year population in
this retained comparison. It does not establish an advantage in every state,
different populations, future years, institutional outcomes or other metrics.

Expected categorical Brier is also retained. Its cross-weight difference includes
the changed weighting of outcome heterogeneity. Within either weighting scheme,
the blend-minus-local difference agrees exactly with excess Brier because the
observed-distribution term is common to both predictions.

## Arithmetic decomposition, not causal identification

For fixed cell loss `L(c)`, the reported score shift is exactly

`target score - prior score = sum_c (w2024(c)-w2023(c))*L(c)`.

Its absolute value is bounded by

`TV(w2024,w2023) * (max_c L(c)-min_c L(c))`.

The program checks these identities/bounds with exact rational arithmetic and
retains every method's shifts and bounds. These are deterministic arithmetic
bounds, **not confidence intervals**, uncertainty estimates or Lean proofs.
They isolate reweighting while holding conditional outcomes fixed, not the
causal effect of demographic change.

The audit was chosen after 2024 inspection. Availability of 2023 weights before
2024 does not make this a prospectively issued forecast or untouched validation.
Survey dependence, estimation error, geographic structural zeros (including DC),
and ACS endpoint-composition versus departure-hazard limitations remain.
No institutional ranking, society-model validation, simulator default change
or new formal theorem is claimed.
