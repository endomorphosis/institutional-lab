# Who pays for one more cross-town loan under a fixed grant pool?

The [FY2026 audit](BORROWIT_CT_AWARD_AUDIT.md) reconstructs most of
Connecticut's expected borrowIT awards from gross and positive-net
loans. Use that ledger to ask a narrower counterfactual: if one extra
cross-town loan were recorded, how would the fixed grant budget
shift between the lending library, the patron's home library, and
other libraries? This distinguishes a provider's own incentive from
the financing borne by other providers. It does not model a patron's
decision or assume that the two libraries were observed trading.

## Book both sides

Add one gross loan at the lending library and one borrow at the
distinct home library. Gross pool weight increases by one. The
lender's signed net rises by one, and the home library's signed net
falls by one. Positive net weight, used in the bonus pool, applies
a floor of zero separately to each row. If the lender started with
zero or positive net and the home library started with strictly
positive net, their bonus weights move in opposite directions and
the total does not change. If only one qualifies to change, the
denominator can rise or fall. All other weights stay fixed, not
necessarily their payments.

For gross weight W and lender's own starting gross l, the lender's
base increment is P(W−l)/(W(W+1)), with pool size P. A row whose
own gross weight h does not change loses Ph/(W(W+1)). Lean checks
the integer boundary steps, the unchanged bonus denominator when
both net weights move, these two numerators, and the fixed-pool
accounting identity with denominators cleared. No rounding or
payout process is inferred from the proof.

## Reprice the FY2026 weights

Under the documented one-row sensitivity, 8,378 of the 35,910
ordered distinct-row scenarios shrink the positive-net denominator
by one, 8,567 increase it by one, and 18,965 leave it unchanged.
These are scenario counts, not loan frequencies. Of the unchanged
cases, 5,041 shift one net unit between the two endpoints; in the
remaining 13,924 neither net weight changes.

Examples below give unrounded grant changes shown to four decimal
places in **cents per extra loan**, not dollars. Totals sum to zero
before rounding.

| Lender | Patron's home library | Bonus weight change | Lender | Home | Other rows combined |
| --- | --- | ---: | ---: | ---: | ---: |
| Darien | Manchester | 0 | +45.5480 | −33.3076 | −12.2404 |
| Darien | Bethlehem | +1 | +42.5152 | −0.0002 | −42.5150 |
| Bethlehem | Manchester | −1 | +13.3689 | −30.7766 | +17.4077 |
| Bethlehem | Sterling | 0 | +13.3689 | −0.0003 | −13.3686 |

At the same lender, the destination of the bonus redistribution
depends on the patron's home library. In the third case the rest
of the system gains despite the fixed pool, because the home
library's loss more than pays for the lender's gain. In the fourth
case only the lender's base increases and the rest collectively pays
for almost all of it. This is fiscal incidence, not welfare or
direct billing between libraries.

## Data and calibration limits

The [official grant schedule](https://libguides.ctstatelibrary.org/ld.php?content_id=72702154)
is expected, not realized. The analysis retains the raw gross
projection plus net recomputed from it and separately tests the
5,333 gross-loan sensitivity for Waterbury. Both give the same
positive-net scenario counts. The added loan increments each reported total
by one and does not repair the original gap between total reported
lent and borrowed. No bilateral transaction table, verification
audit, or causal behavior estimate is inferred. This calculation
does not predict the effect of rounding, provider responses, or
regime performance. Estimating the voluntary-sharing response
would require marginal resource costs, observed partner-level
activity and evidence of responses to real financing changes.

[Exact report](../empirical/borrowit_ct/marginal_report.json):
`python -m empirical.borrowit_ct.marginal`. An independent test
recalculates the allocation of both pools for every row on selected
endpoint pairs, rather than imposing conservation by construction.

[The FY2027 budget sensitivity](BORROWIT_CT_BUDGET_SENSITIVITY.md)
applies an unadopted cut to the same fixed-weight loan counterfactual.
