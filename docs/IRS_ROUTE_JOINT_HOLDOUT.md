# IRS joint migration count and income holdout

Does the improvement from route-specific income survive when the forecast is
**not** given the future number of filers moving along each route? This is a
measurement benchmark for simulations of jurisdictional exit. It does not
estimate why anyone moved or compare forms of government.

## Design and data

Use the IRS Statistics of Income [2022–23](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023)
and [2023–24](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024)
state files, pinned by SHA-256. Published named domestic bilateral cells must
agree in the inflow and outflow release. Returns are tax filing units, not
people; AGI is year-two adjusted gross income published in nominal thousands of
dollars, not tax revenue, household wealth, or a fiscal transfer.

Freeze each training route's prior-year return count and AGI per return, the
latter rounded to the nearest cent with ties to even. Also freeze a single
return-weighted pooled training rate using all named training routes. Only
then score on the intersection of published named routes: 2,543 routes,
3,966,922 training returns and 3,810,042 holdout returns. The intersection is
**retrospective evaluation support**, not a known deployment roster. One
training-only and four holdout-only routes are excluded. The latter cover 53
returns. Neither suppressed nor unmatched cells are treated as zeros.
No grand-total scaling, fitting on holdout outcomes, inflation adjustment, or
model selection is performed here.

Multiply count by AGI per return. Only the two frozen rows are forecasts on
this scored support. The other rows substitute one or both realized inputs to
diagnose errors; the observed ratio uses exact arithmetic on published totals
without cent rounding. For each row take route absolute AGI errors and divide
their sum by the holdout return count (an aggregate normalization, not an
individual-level prediction error). State net is gross named inflow minus
outflow on this same support; take absolute net errors and average equally
over 50 states and DC. A sign match requires exact agreement, including zeros.

| Count input | AGI/return input | Route error / holdout return | State net MAE | Net signs |
|---|---|---:|---:|---:|
| Frozen route | Frozen pooled | $17,174 | $834.1m | 45/51 |
| Frozen route | Frozen directed route | $6,857 | $412.8m | 47/51 |
| Observed (diagnostic) | Frozen directed route | $5,880 | $186.6m | 49/51 |
| Frozen route | Observed (diagnostic) | $5,375 | $333.5m | 47/51 |
| Observed | Observed (reference) | $0 | $0 | 51/51 |

Route rates beat pooled rates even with the same frozen counts, but the
conditional comparison understated joint prediction error. Restoring the
observed count helps more for state net error; restoring the observed rate
helps more for gross route error. Averaging both substitution orders allocates
about $14.27bn of the joint summed state-net L1 loss to the count substitution
and $6.78bn to the rate substitution; for gross route L1 the corresponding
allocations are $12.10bn and $14.02bn. These are arithmetic allocations of
predictive loss, not causal effects or signed effects on AGI. Substituting a
realized input can remove a compensating error, so these allocations need not
always be positive. Washington state is negative in both the observed ledger
(−$184.7m) and the joint route forecast (−$265.1m); the frozen pooled forecast
is positive (+$831.5m).

## Verification and scope

`lean/JointRouteLoss.lean` verifies conservation, an unchanged-count zero
contribution, and factor-swap symmetry for the doubled allocations over
integer losses (the rational case can be scaled to a common denominator).
It does not verify the data pipeline or any forecast. The runnable Python
report retains exact rational values as strings when needed, uses the shared
two-endpoint ledger, and reproduces the previous
[observed-count benchmark](IRS_ROUTE_INCOME_HOLDOUT.md). Replay with:

```sh
python3 -m empirical.irs_route_joint_holdout.assay /path/to/four/pinned/csvs
```

This is one rolling transition in a selected filing population, not evidence
for or against neomonarchy, not a structural calibration of migration
elasticities, and not a forecast for suppressed/new routes. A simulator that
generates both counts and filing-unit income should beat both frozen baselines
on independent later data before any structural interpretation. It should
also test support changes explicitly.

See the [endpoint holdout](IRS_ENDPOINT_HOLDOUT.md) for the state net test
against all published domestic totals, without selecting common routes.
