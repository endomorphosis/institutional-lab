# Propagating labor calibration choices into conditional institutional outcomes

This opt-in sweep carries three pre-origin CPS calibration windows through the
entire existing bridge: exact labor transition matrix → discounted state owner PV
→ actual finite-support exit loss bounds → owner-strategy revision. It is not
another stand-alone labor fit comparison or outcome-based model-selection test.

## What varies and what stays fixed

All fits are pooled exact core-flow estimators ending December 2023:

| Fit | First training month | Months |
|---|---|---:|
|pooled_12|January 2023|12|
|pooled_18|July 2022|18|
|pooled_24|January 2022|24|

Published rounded decimal flow masses are summed exactly and normalized by
origin exposure. This is not an exact estimate of population transition
probabilities. The runner records ordered training months, pooled cells,
exposures, exact matrices and canonical hashes of the used core rows. All
retained source rows are schema-validated, but no post-origin row affects any
fit or downstream calculation. No 2024 outcomes choose a window. Adaptive fits
are intentionally excluded rather than introducing approximate rationalization.

The following remain fixed: initial E/U/N shares (3/5,1/20,7/20), nonnegative net
rewards (6,1,2), discount 19/20, horizon 12, nested demand (2/5,4/5), mass 1000,
relocation cost 500, extraction gain PV 1000, and the same blocked/limited/ample
exit environments. Institutional revision uses N=4, mutation=1/100, L=10, B=1,
S=0 and affine fitness offset=20. Both signed loss and gain are normalized by
the same mass. Already-discounted values are not discounted twice.

N counts strategy owners, not residents or source sample size. Strategy updates
are not calendar months. Decision-date PV payoffs are not repeatedly realized
fiscal cash flows. Baseline and offset affect selection substantively. External
capacity stays fixed rather than jointly clearing across owners. All prior
CPS-to-synthetic-cohort and SHED-emergency-to-relocation transport assumptions,
unknown joint associations and divisible-mass witness restrictions remain.

## Results without a selected winner

All eighteen lower/upper endpoint stresses are retained. Across these three
windows, one-shot payoff classifications agree:

- Blocked: strict extraction.
- Limited slots: indeterminate.
- Ample slots: strict restraint.

“Strict restraint” describes a conditional one-shot owner payoff inequality,
not observed restraint, stationary all-H, or a causal institutional ranking.
Classification agreement is limited to these tested windows and assumptions.

For ample slots, lower-loss stress mean honor-strategy fraction ranges from
.5233934612 to .5235259347; upper-loss stress from .8150631653 to .8155650959
(about .0502 percentage points wide). All minima/maxima and ties are selected
using exact fractions, not rounded display values. These are descriptive
sensitivity ranges, not confidence/credible bounds or probabilistic model
averaging. Endpoint stresses do not bound stationary uncertainty.

## Reproduction and safeguards

```
python -m empirical.v24.calibration_sensitivity --output /tmp/sensitivity.json
python -m unittest discover -s tests -p test_calibration_institutional_sensitivity.py
```

Retained report:
`validation/calibration_institutional_sensitivity/stress_assessment.json`.
The CLI verifies retained CPS/SHED sources and refuses overwrite or input-tree
outputs. The exact plain-decimal parser bounds token size before Fraction
construction; downstream existing arithmetic budgets remain enforced. Exact PVs,
losses and mean honor fractions are retained; compact stationary distributions
are binary64 displays linked to canonical exact revision hashes. Fit provenance,
fixed inputs, profile and witness hashes permit reconstruction.

Tests independently sum source cells, solve a hand-constructed equal-exposure
matrix, perturb every 2024 row without changing results, check malformed windows
and malicious exponents, retain all tied extrema, and reproduce the report.
The 24-month matrix, finite-support assays and revision hashes match the previous
bridge exactly. Tests verify historical artifacts remain unchanged. There are
no new sources, defaults, prospective holdout claims, empirical reward estimates,
causal regime rankings or Lean theorems.
