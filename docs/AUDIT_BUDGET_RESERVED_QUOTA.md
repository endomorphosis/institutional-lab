# A preflight quota fixes one source of audit selection bias

The [matched stop-on-cost experiment](AUDIT_BUDGET_CENSORING.md) showed that a
common hard cap and common randomized order can reverse a synthetic profile
ranking. This follow-up tests a different measurement design, not a new
institutional outcome. It reuses the same 4,096 planned samples of 100 case
keys, the same charges, caps, synthetic A/B outcomes, and ordered random draws.
No simulator defaults change.

Assume exact modeled costs are known for the 100 planned cases before any are
reviewed. Reserve the largest quota *k* whose *k* most expensive cases fit the
cap. Review the first *k* cases in the original uniform order, regardless of
their individual costs or outcomes. This is the largest quota that can be
promised for **every** ordering of that draw under those known costs. It is
not the longest affordable prefix for the particular realized order: it can
leave capacity unused. The assay fails closed if any draw has *k*=0, because
that draw then has no outcome inclusion. The tested quota was always positive.

Conditional on a fixed unordered draw, *k* is fixed and each case has inclusion
probability *k*/100. The mean of the reserved cases is therefore unbiased over
random orders for that draw's full mean, for any fixed case outcomes. To
estimate the full planned-occurrence mean with 100 planned per draw, average
those draw means equally. Pooling reviewed cases instead weights runs in
proportion to *k* and need not estimate the same target. The exact conditional
design variance of a draw's binary A mean, with *n* planned cases and *h* flags,
is `(n-k)h(n-h)/(k n²(n-1))` for *n*>1. B is a constant expectation here;
averaging independent within-draw orders divides the sum of these variances
by the square of the draw count. The report uses *oracle* full outcomes to
compute this diagnostic, not a feasible variance estimator from reviews alone.

| Work cap per draw | Reserved quota range | Reserved reviews per draw (mean) | Prior prefix reviews per draw (mean) | Reserved equal-draw A−B (pp) | Prior prefix pooled A−B (pp) | Reserved oracle design SD (pp) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 250 | 4–4 | 4.00 | 5.16 | +0.744 | −0.897 | 0.295 |
| 1,000 | 17–18 | 17.43 | 22.02 | +1.107 | +0.513 | 0.131 |
| 4,400 | 84–100 | 95.18 | 98.00 | +0.785 | +0.728 | 0.013 |
| 4,450 | 86–100 | 96.88 | 98.70 | +0.797 | +0.746 | 0.010 |
| 4,700 | 91–100 | 99.95 | 99.98 | +0.797 | +0.793 | 0.001 |

The full replay oracle was **+0.796 pp**. At the tightest cap the reserved
design avoids the sign reversal on this seed, buying an unbiased design at
the cost of fewer reviews. It does not guarantee a positive estimate across
random orders: at cap 1,000 this seed overshoots the oracle. At cap 4,400,
pooling reserved completions would instead report +0.626 pp, illustrating
why the denominator matters. These are paired model results at the same caps,
not at identical expenditure; the report records actual work in each arm.
Unbiasedness over randomized orders does not narrow the prior adversarial
bounds for any one realized sample.

**Lean 4:** `AuditQuotaPreflight` proves the budget certificate and its
converse for bounded selections from a sorted list of known nonnegative costs,
including a witness when the cap cannot support the quota for all orders.
The randomization argument, variance formula and replay are not Lean proofs.
Small-state Python tests enumerate permutations and subsets separately.

**Empirical input:** The Colorado export supplies workload multiplicities
only. Exact costs before review, random ordering, identical scheduling across
profiles, modeled charges and flag outcomes are assumptions. This is neither
measured audit accuracy or expense nor evidence about regime performance.
For a fair regime comparison, investigate whether costs can actually be
bounded in advance in both regimes; underestimates would invalidate the hard
cap guarantee, and conservative upper bounds reduce guaranteed sample size.

Replay: `python3 -m validation.audit_budget_reserved_quota.assay`.
