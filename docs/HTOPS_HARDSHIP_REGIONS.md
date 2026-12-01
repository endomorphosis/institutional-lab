# Food and temperature hardship within Census regions

The [national HTOPS benchmark](HTOPS_JOINT_HARDSHIP.md) found more
co-reporting than a product of the two marginal rates predicts. Does
independence conditional on broad geography reproduce the joint rate?
Use the same pinned September 2026 household records, complete-case
denominator, and released household weights. Group by the four public-use
Census regions. This is an observational benchmark of a narrower
independence assumption, not a new simulation or a calibration update.

For each weight set, let s(r) be region r's share of the national paired
household weight, f(r) and t(r) its paired food and temperature margins,
and j(r) its joint rate. The within-region component is
sum s(r)[j(r) − f(r)t(r)]. The between-region component is
sum s(r)f(r)t(r) − [sum s(r)f(r)][sum s(r)t(r)], the weighted covariance
of regional margins. They sum to the pooled joint rate minus the pooled
product. A region with no paired weight has no contribution. Keep all
shares and rates exact until report formatting and standard errors.
For each of the 80 replicate weight sets, recompute shares, margins
and both components together. Use the Census successive-difference
replication factor 4/80 and 1.645 standard errors, as in the parent
benchmark. Component interval endpoints are not additive.

| Complete-case benchmark | Estimate (percentage points) | 90% design interval |
| --- | ---: | ---: |
| Pooled joint minus pooled product | +0.927 | +0.410 to +1.444 |
| Within-region component | +0.931 | +0.417 to +1.444 |
| Between-region component | −0.004 | −0.025 to +0.017 |

All four region-specific point gaps are positive, from +0.412 pp in the
Midwest to +1.820 pp in the West; no region ranking or region-specific
significance test is claimed. In these paired reports, allowing marginal
rates to vary across broad regions adds almost none of the excess
co-reporting over the pooled product. A geography-stratified independent
generator would still miss the joint target on this measurement base.
The within-region term includes any smaller-area or household
composition effects and is not evidence of a causal interaction.
The hardships have different recall windows; the analysis cannot place
them on the same date. Complete-case selection, coverage and low unit
response remain limitations, and household geography is not a proxy
for governance regime or the simulation's ordering of events.

[Lean 4](../lean/HouseholdHardshipRegions.lean) checks the additive gap
identity after clearing a common denominator. It also checks the
two-stratum special-case numerator as a product of the two margin
differences and the two weights, including fixture signs. These are
algebraic results, not proof of survey inference or a regime comparison.

Reproduce:
`python3 -m empirical.htops_joint_hardship.region HTOPS_HPS_2609_CSV.zip`.
The [receipt](../empirical/htops_joint_hardship/region_report.json)
contains regional and national aggregates only.
