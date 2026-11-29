# Does route-level migrant income generalize one wave forward?

The [IRS state measurement benchmark](IRS_STATE_INCOME_MIX.md) showed that
net filing-unit flows and net reported AGI can have opposite signs. This
follow-up tests whether location-specific AGI per return improves prediction
on the same IRS interstate series. It does not fit a migration count model
or use state tax receipts as an outcome.

Fit four benchmarks using all 2,544 named routes published in 2022–23.
Pool the training counts and year-two AGI by the indicated unit, divide
AGI by returns, then round to cents per return (ties to even):

- One pooled income per matched return for the whole network.
- One per origin state code.
- One per destination state code.
- One per directed origin-to-destination route.

Freeze these values. Evaluate all four on the same 2,543 named directed
routes present in both years. For each rule, multiply the frozen income
rate by the **observed** 2023–24 return count. This holds mobility volumes
fixed and isolates the income-composition prediction. The score uses
3,810,042 returns of the 3,810,095 in published domestic margins. Four
holdout-only named routes account for the difference. The measurements are
for the common routes only; no unlisted route or missing income is
zero-imputed. Age, inflation and repeated households are not modeled.

| Frozen income rule | Return-weighted route MAE, dollars per return | State net AGI MAE, millions of dollars | State net sign matches (of 51) |
| --- | ---: | ---: | ---: |
| Network pooled | 17,310 | 935.0 | 41 |
| Origin | 12,538 | 708.0 | 39 |
| Destination | 13,504 | 904.1 | 37 |
| Directed route | 5,880 | 186.6 | 49 |

Return-weighted route MAE sums absolute route income-flow errors and divides
by the common return count. The state score gives each state code and DC
equal weight, subtracts outgoing income from incoming income, and compares
that predicted common-support net to its observed value. Better route MAE
does not guarantee better state sign accuracy (see origin vs pooled).
Positive pooled income per return forces the predicted state net sign to
match the filing-unit net sign on common support.

For Washington, observed common-route net AGI is −$184.7m. The pooled
prediction is +$699.9m; the directed-route prediction is −$335.6m. The
latter gets the sign right and still misses the magnitude. Route-level
information adds value here without changing a single observed move count.

**Formal boundary.** Adding a signed route error debits its source and
credits its destination by the same value. Lean's RouteNetError checks
this accounting and proves that a single route can increase the sum of
endpoint absolute errors by at most twice its absolute route error (sharp
for one route). Applying that bound edge by edge bounds the total endpoint
absolute error; cancellation prevents equality in general. This is not
a proof that any fitted rule predicts best.

**Empirical boundary.** Year-two reported AGI of matched filers is not
wealth, tax revenue, or a causal effect. This is a retrospective one-wave
out-of-time comparison conditional on observed mobility, not a forecast
of count, income or institutional effects together. Nominal income is
not inflation adjusted; no sampling intervals or robustness over future
waves are claimed. No society-model parameters or default policies change.

Use the four IRS CSVs linked in [the state benchmark](IRS_STATE_INCOME_MIX.md)
and replay the source-verified report:

    python3 -m empirical.irs_route_income_holdout.assay /path/to/csvs

For a forecast that does not use observed holdout counts, see the
[joint count and income benchmark](IRS_ROUTE_JOINT_HOLDOUT.md).
