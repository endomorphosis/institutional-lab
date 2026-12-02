# Can missing answers reverse the observed hardship association?

The [HTOPS joint-hardship benchmark](HTOPS_JOINT_HARDSHIP.md) found
that food insufficiency and unsafe or unhealthy home temperature were
reported together more often than the product of their marginal rates
among households answering both questions. The prior missing-item
bounds addressed joint prevalence only. Here both marginal rates
change with a completion: does the positive excess survive?

Use the same frozen September 2026 Census HTOPS release and its nine
aggregate answer patterns (yes, no, or missing on each item). Retain
all 14,044 released respondent records and the supplied HWEIGHT on each,
of which 12,778 have paired answers. Hold recorded answers fixed;
complete only missing items. No new microdata, estimate of missing
answers, sample weights, or synthetic worlds are added.

## Exact aggregate bounds and feasible examples

For completed cells `a = no/no`, `b = no/yes`, `c = yes/no`,
and `d = yes/yes`, the excess joint rate over the product is
`(a*d − b*c) / total_weight²`. With the total weight fixed, moving
mass from a discordant cell (one yes) to an adjacent concordant cell
(two identical answers) cannot decrease the numerator. The reverse
cannot increase it. Thus the upper bound completes each singly
missing pattern concordantly and needs only concordant assignments
for the doubly missing mass. For the lower bound make both
discordant. Among the two eligible cells, the sum is fixed; maximizing
their product chooses the closest achievable balance. Clamp the
equalizing split to the available mass. This gives exact endpoints
if aggregate mass can be split arbitrarily.

| Scenario | Joint minus product (percentage points) |
| --- | ---: |
| Observed complete-case gap | +0.927 |
| All released records, fractional-mass outer bounds | −0.109 to +7.251 |
| Attainable whole-pattern examples | −0.059 and +7.251 |

The upper endpoint is attained by assigning all doubly missing
records yes/yes and filling the singly missing ones concordantly.
The fractional lower endpoint may require splitting a household's
weight, so it need not be the minimum over actual households.
But the negative example is an assignment of **whole records**:
fill every singly missing pattern discordantly and assign every
doubly missing record food yes / temperature no. Therefore the sign
is not identified across all released respondents without assumptions
about the missing items. This does not detract from the positive
association among observed pairs or imply that either extreme is plausible.

[Lean 4](../lean/HouseholdHardshipCompletion.lean) proves the
nonnegative adjacent-transfer inequalities and the fixed-sum
product identity on a common integer scale. The exact Python report
computes rational bound endpoints and compatible whole-pattern
examples. Neither verifies survey inference, reporting accuracy, or
a household-level assignment attaining the fractional lower endpoint.

These are fixed-weight item-completion bounds, **not** confidence
intervals or corrections for survey unit nonresponse, low response
rate, or coverage. The items have different recall windows. The
benchmark informs how a model should handle observation and missing
data; it does not calibrate the model's adjacent zero-meal indicator,
identify causal dependence, or rank institutions.

Reproduce: `python3 -m empirical.htops_joint_hardship.completion`.
[Exact report](../empirical/htops_joint_hardship/completion_report.json).
