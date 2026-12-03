# A household-day benchmark for food deprivation, not a founder death weight

USDA Table S-9 in the [2023 supplement][2023] and [2024 supplement][2024]
reports whether a condition occurred in the prior 30 days and, for some
items, how many days it occurred. This receipt pins the two official
PDFs and preserves their four adult-related rows with numeric frequency
distributions. It does not pool items, include child-denominator rows,
or turn a suppression into zero. The [single-adult adjacency audit](CPS_FSS_ADJACENCY.md) uses underlying data from the same surveys for a
different estimand. These publications are not independent replications
of that audit.

Whole-day non-eating is tied to insufficient money for food. It is
reported by households about an adult or adults, not measured meal
intake of named people. In both years the survey was in December.
The frequency distribution is conditional on reporting the condition;
the table does not provide a joint household response file or the
frequency follow-up's separate weighted coverage count.

| Whole-day adult item | 2023 | 2024 |
|---|---:|---:|
| Printed household 30-day prevalence | 1.09% | 1.16% |
| Printed 1–7 / 8–14 / 15–30 day shares | 70.0 / 14.0 / 16.0% | 70 / 13 / 17% |
| Printed midpoint-coded mean days | 7.3 | 6.9 |
| Mean days compatible with rounded coarse bins | 4.150–11.775 | 4.220–11.935 |
| Printed estimated daily prevalence | 0.26% | 0.27% |
| Daily-equivalent prevalence compatible with coarse bins | 0.150–0.430% | 0.162–0.463% |

The receipt rounds no intermediate arithmetic. Under the stated
sensitivity, each unrounded bin share can be within half a percentage
point of the printed value, clipped to 0–100%, and the three must
sum to 100%. This is an assumption for a sensitivity check, not a
claim about the publisher's rounding procedure. In particular, the
2023 cut/skip and ate-less rows show trailing '.0' but sum to 99% and
101%, respectively. Reading the display as nearest tenth of a
percentage point cannot reconcile those two rows. Do not fix them by
proportionally rescaling the printed values.

For lower and upper mean day bounds, use the bottom and top of each
day bin respectively, then allocate feasible bin share to the lowest
or highest day values first. This is a bound from the three published
bins, not a confidence interval or a reconstruction of the finer
public-use codes. USDA applies midpoint coding to public-use
categories and describes the daily estimate as monthly prevalence
times mean duration divided by 30. Its estimate need not be the
product of the rounded printed columns or use the midpoints of these
three broader display bins. All eight daily entries are compatible with
the scalar product after
allowing rounding of the three displayed statistics. Conversely, taking
4, 11, and 22.5 as the only within-bin day values cannot reproduce the
published means for any of the eight rows. These are different checks.
The daily-equivalent bounds assume that the
prevalence and duration refer to the same household scope and a
comparable measure of reported days. This does not establish matching
response coverage in the two columns or recover missing frequency
responses.

The printed 30-day prevalence rises by 0.07 percentage points; ordinary
hundredth-point rounding alone does not erase that direction
(the closure is +0.06 to +0.08 points). But the coarse bins admit a
2024 minus 2023 daily-equivalent difference
from about −0.267 to +0.313 percentage points. That range intentionally
does not use the midpoint-coded estimate as an observed exact day
count. Neither comparison is a design-based trend test or a causal
effect. All four adult rows admit both signs of daily-equivalent change
under the coarse-bin sensitivity.

## Model and proof boundary

A candidate model-to-survey observer should first establish a 30-calendar-day
window, household membership, adult eligibility, complete daily intake
coverage, and resource limitation distinguished from other reasons for
not eating. Then it can count distinct household-days with at least
one affected adult, report which households had any event, and compare
the conditional count bins separately from the monthly prevalence.
This is a proposed operational comparison, not proof that all survey
respondents count multiple adults' days by the same rule. It should not
turn missing days into days without hardship, extrapolate an eight-tick
founder panel to a calendar month, or treat a zero modeled meal as a
whole day without food. There is no model-to-survey score until an
observer can justify those correspondences.

[Lean 4](../lean/HouseholdDayEnvelope.lean) proves the ordered cumulative
share comparison and the day-bin endpoint inequality; an integer-scaled
example checks the 2024 whole-day bounds. It does not verify source
extraction, censoring, the Python implementation, or the simulation.
No new worlds were run, no parameters fitted, and neither these household
counts nor publication midpoints identify same-person adjacent deprivation,
deprivation-attributable mortality, a welfare weight, or a regime effect.

Reproduce: `python3 -m empirical.cps_fss_daily.assay`. With official
PDFs saved as `ap124.pdf` and `ap126.pdf`, add
`--verify-source-dir /path/to/pdfs` to check their byte identities.
[Exact report](../empirical/cps_fss_daily/report.json).

[2023]: https://ers.usda.gov/media/9108/ap-124.pdf#page=21
[2024]: https://ers.usda.gov/media/9160/ap-126.pdf#page=21
