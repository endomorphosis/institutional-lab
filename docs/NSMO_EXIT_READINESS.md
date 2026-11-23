# Willing to move is not the same as able to move

The [National Survey of Mortgage Originations, 2026 release, Table 48](https://www.fhfa.gov/document/d/nsmo/nsmo-appendix-d-v70.pdf#page=51)
provides an independent check on a distinction the simulation makes:
a person can be open to leaving the current residence without being
able to do so. The question classifies willingness and ability, not a
completed move, a search, or a desire to change governments.

In the table's **2024 mortgage origination** cohort, the weighted
percentage saying willing but unable was **3% for purchase loans and
7% for refinance/other loans**. Other explicit responses were 30% and
28% willing and able, 43% and 41% unwilling, and 23% and 24% unsure.
The [codebook](https://www.fhfa.gov/document/d/nsmo/nsmo-appendix-c-v70.pdf#page=102)
makes X6701 applicable to the primary-residence item; it was first
asked in wave 31. The [survey form](https://www.fhfa.gov/document/d/nsmo/nsmo-questionnaire-wave-41-to-44.pdf)
offers these four distinct responses. “Refinance” in the report
includes other non-purchase loan purposes as well.

| 2024 metric | Purchase | Refinance/other |
|---|---:|---:|
| Unable among **explicitly willing**, computed from the displayed cells | 9.09% | 20.00% |
| Feasible interval after allowing published rounding | [7.58%, 10.61%] | [18.57%, 21.43%] |
| Scenario range if unsure can instead turn out willing and able, willing and unable, or remain outside the willing denominator | [4.42%, 47.79%] | [10.92%, 53.78%] |

The conditional refinance/other share is higher in 2022–2024 even
after rounding; the 2021 intervals overlap. The last row is an
assumption stress test, not a claim about what unsure respondents
would report later. It makes the refinance/purchase ordering
indeterminate in every year. Comparing groups does not identify a
refinancing effect, a mortgage-rate effect, or a constraint that
prevented an actual attempt to move.

## Method and model use

The printed percentages are rounded to whole points. Some columns
sum to 99% or 101%. Instead of renormalizing them or treating them as
counts, admit values within half a point of each display that jointly
sum to 100%. The extrema of the ratios over this set occur at vertices:
on any segment a positive-denominator ratio is a weighted average of
the endpoint ratios, using the denominators in the weights. The
[report](../empirical/nsmo_exit_readiness/report.json) keeps exact
fractional bounds and compatible half-point witness vectors. For
the unsure scenario the minimum assigns all unsure weight to able
and the maximum all to blocked, without changing the other groups.
Closed rounding endpoints are conservative if a tie rule excludes an
endpoint. The ranges do **not** cover sampling error, response or
imputation error, or selection into the published mortgage cohorts.

Keep willingness, feasibility, and realized exit as separate
observables. This can be used as an external check on a mock survey
of willing-and-able versus willing-but-unable states for comparable
mortgage cohorts. It cannot set a general population exit rate or be
multiplied by the [CPS completed-mover shares](CPS_MOVE_REASON_MICRODATA.md):
the populations, units, and questions differ. No simulator behavior
or parameters changed.

Replay: `python -m empirical.nsmo_exit_readiness.assay`. The
[small input](../empirical/nsmo_exit_readiness/appendix_d_table48.csv)
transcribes the public weighted appendix, not loan-level data.
