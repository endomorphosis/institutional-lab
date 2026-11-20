# Exact synthetic check of the annual Swedish outflow design

[The pinned target](WEALTH_TAX_TARGET.md) is an annual outflow response to
the Swedish wealth-tax repeal. This runnable design checks the endpoint
and 2SLS arithmetic needed for a like-for-like comparison. It does not
fit the restricted Swedish data or validate an institutional simulation.

## Outcome and risk set

A cell is one synthetic group and calendar year. Each trajectory bin is
an explicit, disjoint person count with three recorded locations:
start, an interior snapshot, and end of year, coded domestic or abroad.
The denominator is people **starting domestically** in that group-year;
overseas starters are excluded whether or not they arrive during the year.
The numerator is those same starters whose end location is abroad.
Interior travel followed by a same-year return to the origin country does
not count. Ending abroad is not a count of every crossing, nor does it
require an interior snapshot abroad. Repeated people across years are not
linked in this synthetic count design; the contract assumes disjoint
bins within each cell. No actual registry coverage or sample inclusion is
claimed.

The alternative history holds all endpoints and risk sets fixed but
puts more resident starters abroad at the interior snapshot and back home
by year end. It has exactly the same annual 2SLS coefficient and different
within-year mobility. The example does not identify time to first crossing
from a single interior location, or estimate a prompt-exit hazard.

## Exact design

Jakobsen et al.'s [January 2026 version, Eq. 4 in §5.2](https://www.nber.org/system/files/working_papers/w32153/w32153.pdf)
uses group-year annual outflow rates, log net-of-tax, treated-group and
post indicators, and their interaction as the excluded instrument. The
study's predicted-wealth specification spans 2001–2013. The synthetic
design uses two groups and two years on either side of the 2007 reform
and **equal group-year cell weights**. The equation and figure notes do not
specify equal cell weights; we make no claim to reproduce the original
weights, group construction, data preparation, standard errors, or
published regression. The synthetic values of log(1−tax) are supplied
directly as exact rational regressor inputs, not computed by replacing a
log difference with a raw percentage-point tax change.

For each of outcome y, policy regressor x, and instrument z, subtract
the group mean and post-status mean and add back the grand mean. This
residualizes on intercept, treated-group, and post dummies because
the equal-weight design contains both groups in every year. It is not
a full set of year fixed effects. The estimator in this just-identified
toy is `Σ(z* y*) / Σ(z* x*)`, where stars denote residuals. Reject a
zero instrument-policy cross product rather than turning it into a
zero estimate. Each cell's counts, flags and exact residuals are retained.

| Exact diagnostic | Synthetic result |
|---|---:|
| Instrument squared cross product | 1/2 |
| Instrument-policy cross product | 1/400 |
| Instrument-outflow cross product | −21/50,000 |
| First stage | 1/200 |
| Reduced form | −21/25,000 |
| 2SLS slope | −21/125 = −0.168 |

The toy was **constructed** to return the printed slope; that numerical
match is an arithmetic test, not independent empirical corroboration.
The sign is oriented to **log net-of-tax**, not the level of the statutory
tax rate. The checker refuses other declared outcomes or policy units,
including end-of-year stocks and within-year mobility. Any real comparison
needs the complete typed and substantive mapping in the pinned target.
Neither the study's slope nor this computation determines feasible
institutional exit, fiscal losses, ruler payoffs or discipline.

Run `python3 -m empirical.policy_exit.wealth_tax_design` to reproduce the
receipt. The pinned target receipt is hash-checked; no registry records
are used. The tests cover risk sets, orientation, rank, residuals, typed
refusals, and invariance to within-year returns and to the size of an
individual cell at fixed rate under equal cell weights.

[The matched admission assay](WEALTH_TAX_ADMISSION_ASSAY.md) feeds this
arithmetic with actual synthetic paths from the serial admission engine.
