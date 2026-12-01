# Food and temperature hardship on the same survey records

The [frozen joint-harm audit](REGIME_JOINT_HARM.md) showed that multiplying
two marginal event rates can change a simulation comparison. Here the
outcomes are different and actually observed as survey reports: food
insufficiency and keeping a home at a temperature the respondent considered
unsafe or unhealthy. This is a national calibration benchmark for **joint
reporting**, not empirical evidence for the simulation's death or repeated
zero-intake outcomes.

## Cohort and measurement

Use the [September 2026 Census HTOPS release](https://www.census.gov/data/tables/2026/demo/hhp/2609.html),
collected September 9 through October 12. Pin the
[public-use CSV ZIP](https://www2.census.gov/programs-surveys/demo/datasets/hhp/2026/topical/HTOPS_HPS_2609_CSV.zip)
and use the packaged dictionary to align the [questionnaire](https://www2.census.gov/programs-surveys/demo/technical-documentation/hhp/HTOPS_2609_Questionnaire_ENGLISH.pdf)
with the released fields:

- `FD_SUFF` (FD1): sometimes or often not enough to eat in the last
  seven days (3 or 4). Enough food of undesired kinds (2) is not counted.
- `HSE_TEMP` (HSE15): yes (1) to keeping the home at a temperature the
  household considered unsafe or unhealthy in the last two months. The
  item does not require attributing the temperature to cost, despite
  shorthand in the dictionary.

Both items are in universe for all respondents. Use `HWEIGHT`, which
weights occupied households rather than people, and join the 80 household
replicate weights by exact `SCRAMID` after reconciling `HWEIGHT0` with
the full-sample weight. Keep `-99` missing, not negative. Of 14,044
public-use respondent records, 12,778 answered both items, accounting for
89.72% of their total household weight. There were 122 yes/yes records.

## Paired estimates

All five statistics use the same paired denominator within each weight
set. The comparator is the product of the two observed margins, not a
forecast fitted to another cohort. For every replicate, recompute the
joint, both margins, the product, and the difference. Compute each
successive-difference replication standard error from the sum of squared
replicate deviations about the full-sample estimate times 4/80. Report
normal intervals using the [Census convention](https://www2.census.gov/programs-surveys/demo/technical-documentation/hhp/HTOPS_2609_Source_and_Accuracy.pdf)
of 1.645 standard errors.

| Statistic | Estimate | 90% design interval |
| --- | ---: | ---: |
| Food insufficiency | 6.017% | 5.033–7.001% |
| Unsafe/unhealthy temperature | 9.305% | 7.875–10.736% |
| Both reports | 1.487% | 0.905–2.069% |
| Product of paired margins | 0.560% | 0.415–0.705% |
| Joint minus product | +0.927 pp | +0.410 to +1.444 pp |

The paired joint estimate is about 2.66 times the product. The different
recall windows do not establish that these hardships took place at the
same time or that one caused the other. Pooling across households also
does not separate shared exposures from dependence conditional on those
exposures. The Census reports a national unit response rate of 10.32%
unweighted and 11.66% weighted. Design intervals do not resolve bias
from item nonresponse, coverage, or who answered the survey.

## Missing-response sensitivity

On the full weight base of all **released respondent records**, the
yes/yes rate could be 1.334–9.488% under unrestricted item completion.
For the lower bound count confirmed joint yes only. For the upper bound
also count missing/yes, yes/missing and missing/missing; any recorded
no rules out a jointly positive completion. These are sharp bookkeeping
bounds on the joint rate at fixed supplied weights, not a confidence
interval, not a bound on the paired excess, and not a correction for
survey unit nonresponse.

[Lean 4](../lean/HouseholdHardship.lean) proves the denominator-cleared
2×2 gap identity and the aggregate completion bounds and endpoint
witnesses. It does not verify data collection, survey weights or
sampling inference. A future model-to-data comparison should reproduce
both observation windows and household-level coding, and evaluate
co-occurrence rather than assume it from calibrated margins. This
analysis changes no model defaults, runs no worlds, and does not rank
real governance regimes.

Reproduce with `python3 -m empirical.htops_joint_hardship.assay HTOPS_HPS_2609_CSV.zip`.
The [receipt](../empirical/htops_joint_hardship/report.json) keeps aggregates
only, not respondent IDs or rows.

See the [Census-region decomposition](HTOPS_HARDSHIP_REGIONS.md) for a
check of the conditional independence assumption on the same paired data.
