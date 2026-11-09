# Calibration windows propagated into actual relocation and fiscal path risk

This separate sweep carries retained pre-origin CPS calibration choices through
the complete evolving-resident, irreversible-exit and fiscal-moment process.
It is not a scalar owner-PV sensitivity calculation or another chosen random path.

The three exact pooled fits use 12/18/24 months ending December 2023, beginning
January 2023 / July 2022 / January 2022 respectively. The prior bounded exact
source parser, chronological schema and fit provenance are reused. Every fit
supplies both the physical labor transition matrix and a consistently recomputed
12-period owner-valuation table. No 2024 outcome selects fits or parameters.

A separately labeled **identity benchmark** uses identity for BOTH labor evolution
and valuation beliefs. This is different from earlier diagnostics that froze
physical states while retaining fitted valuation beliefs. Identity is excluded
from every pooled-window extremum, not treated as a fourth calibrated fit.

## Held fixed and retained exactly

Same initial synthetic U/E residents, ownership, affordability, nested demand,
priorities, independent survivor transitions, net rewards 6/1/2, discount 19/20,
gain 40 per current resident, noise 1/10, initial HH, rolling valuation horizon 12,
three opportunities and capacities 0/1/2. Net rewards exclude extraction; finite
fiscal totals exclude terminal continuation PV. Capacity 0 models blocked exit
with endogenous owner-policy responses, not observed matched counterfactuals.

Each of twelve fit/benchmark × capacity cases retains exact moved probabilities,
occupancy distribution, expected remaining counts, discounted gains, receipts,
totals, covariance and aggregate-total variance. Full exact assay and input hashes
permit reconstruction without duplicating long state laws. Window provenance,
matrices and valuation tables are retained. The 24-month assay hashes match the
previous rolling fiscal-moment report exactly.

Cross-window minima/maxima and every tied fit ID use exact Fraction comparisons.
These are descriptive sensitivity envelopes, not confidence/credible bounds,
probabilistic model averages or optimized choices. Entrywise extrema need not
represent one coherent covariance matrix or joint scenario; do not feed envelopes
back into simulation. Within-fit fiscal variance is conditional path randomness,
not the same concept as between-fit variation or empirical parameter uncertainty.

## Illustrative findings without a selected winner

Expected discounted owner 0/owner 1 totals with two slots:

| Fit / benchmark | Owner 0 | Owner 1 |
|---|---:|---:|
|Pooled 12|32.501839|18.886851|
|Pooled 18|32.466572|18.894671|
|Pooled 24|32.449058|18.898974|
|Identity, separate|34.074096|18.257320|

Across the pooled windows, aggregate-total variance ranges from
1379.434202–1379.552625 with blocked exit, 1367.311674–1369.532163 with one slot,
and 212.597409–213.039883 with two slots (stipulated currency squared).
These narrow ranges do **not** validate the institutional model. The report links
the retained, previously inspected December-2023 single-origin forecasting
assessment by file hash: tested pooled/adaptive windows lost to persistence at
six- and twelve-month **endpoints**. These are not annual-average scores or a new
holdout. That evidence is linked, not recomputed or used to retune this sweep.

Only the CPS marginal transition inputs have empirical provenance. Fiscal rewards,
behavior, ownership and the joint resident fixture remain stipulated; SHED is not
used. Revised/seasonally adjusted source data are not historical real-time inputs.
No observed revenue, causal regime ranking, resident welfare or calendar-frequency
calibration is inferred. Continuation values are myopic no-further-exit proxies,
not Bellman-optimal planning values or realized fiscal cash.

## Reproduction and safeguards

```
python -m empirical.v24.fiscal_calibration_sensitivity --output /tmp/sensitivity.json
python -m unittest discover -s tests -p test_fiscal_calibration_sensitivity.py
```

Retained report: `validation/fiscal_calibration_sensitivity/stress_assessment.json`.
Source verification, no-overwrite and input-tree protections remain. Tests verify
all exact extrema/ties, identity geometric-sum valuations, 24-month full assay
parity, window provenance, no influence from perturbed future 2024 stocks/flows,
malicious training-token rejection, source-evidence hash, deterministic report/CLI
reproduction and prior artifact preservation. No old defaults, reports, sources
or Lean results are changed.
