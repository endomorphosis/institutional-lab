# External audit coverage is not enforcement

This benchmark adds a non-mobility accountability channel to the evidence
base for Institutional Lab. It is a comparison target, not a change to the
simulation or Lean theorems. The useful empirical question is whether an
independently administered, announced audit changes behavior when the
institution can disclose findings but cannot necessarily impose penalties.

## Randomized intervention and distinct measures

[Olken, 2007, JPE 115(2), DOI 10.1086/517935](https://doi.org/10.1086/517935)
studied 608 Indonesian villages about to begin road projects. Subdistricts
were randomized to the audit treatment within strata. The announced and
delivered intervention changed external audit coverage from about 4% to
essentially 100%; findings were read at open village meetings. This is a
bundled treatment at two coverage levels, not a randomization of
prosecution, election consequences, or the disclosure mechanism.

[Published tables 4, 7 and 8](https://courses.washington.edu/pbaf531/Olken_corruptionexperiments.pdf)
support separate checks of outcomes, findings, and paid work:

| What was observed | Published result |
|---|---|
| Road major items, 477 villages with usable outcome | Arm means .277 and .192. Audit coefficients: no fixed effects −.085 (SE .044; p=.058), engineer fixed effects −.076 (.036; .039), stratum fixed effects −.048 (.031; .123). |
| Road plus ancillary major items, 538 villages with usable outcome | Arm means .291 and .199. Audit coefficients: −.091 (.043; .034), −.086 (.037; .022), and −.090 (.034; .008), respectively. |
| Auditor reports, 283 phase-II audited villages | About 90% had at least one finding, mostly procedural. This is neither verified corruption prevalence nor a detection, prosecution, or sanction probability conditional on misconduct. |
| Household paid work, 3,386 households | Audit-by-family interaction +.079 (SE .034) for village-official family and +.138 (.060) for project-head family, from separate specifications. This suggests a possible shift toward a less scrutinized activity, not an estimate of illicit gain or total corruption; alternative productivity explanations remain. |

The spending outcome is **log reported expenditure minus log estimated
actual expenditure**, constructed with independent engineering, price
and labor surveys. The arm means are descriptive and the regression
coefficients adjust for the parallel invitation/comment treatments.
Standard errors cluster by subdistrict. The article notes that stratum
fixed effects remove the identifying contribution of strata without
within-stratum treatment variation, and that some expenditure records
could not be matched to engineering measures. These are published
aggregates, not an independent fit; the public metadata for the
[replication deposit](https://doi.org/10.7910/DVN/I6B536) was accessible,
but the file-access endpoint required a guestbook response. Findings
and paid-work indicators cannot be combined with log spending into
a net welfare or enforcement estimate. The published-table transcription
was checked against the University of Washington copy of the JPE PDF
(SHA-256 `c3ec58ab6fce6a9671f5e17c3f38d1c2862a36d33561a3f7cf29de9676cabdad`).

## An unobserved coverage level

Treat the rounded road-only arm means as fixed descriptive anchors and
let R(p) be the reduction from the baseline log gap. Set R(.04)=0 and
R(1)=.085; any intermediate shape is an assumption. At 25% audit
coverage:

- Monotone only: reduction from 0 to .085 log units.
- Monotone and concave: .01859375 to .085.
- Monotone and convex: 0 to .01859375.
- Linear: exactly .01859375.

These are pointwise **shape bounds, not confidence intervals**. Both slopes of the two straight segments connecting the anchors
through the candidate middle point must be nonnegative for monotonicity.
Concavity orders the left slope above the right; convexity reverses it.
The corresponding chord inequalities are necessary for any such curve and
the two segments attain the bounds. Consequently, a target of .04 log
units at 25% coverage is either met or missed by monotone curves with
the same two anchors. It cannot be read off the randomized comparison.
The benchmark does not estimate outcome variation between jurisdictions,
an optimal audit rate, or a transferable cost function.

## Application to the three-jurisdiction experiment

Keep audit coverage, evidence, publication, response, and realized penalty
as separate measurements. Apply the same disclosed audit intervention to
each rule system before comparing outcomes with exit held fixed. Log
measured spending and off-target allocations separately; a match on the
first does not validate the second. Use each published denominator and
outcome definition explicitly. The existing
[credible-enforcement formal scope](CREDIBLE_ENFORCEMENT_FORMAL_SCOPE.md)
conditions on observing the ruler's action; the benchmark supplies no
probability for that assumption and no empirical sanction primitive.
Neither the trial nor the shape bounds can rank constitutional regimes.

Run `python -m empirical.audit_monitoring.olken` for the source constants,
estimator labels, and exact rational shape bounds at 25% and 50%.

A [separate Gujarat benchmark](REGULATORY_DISCRETION_BENCHMARK.md) follows
additional inspections through citations, costly enforcement actions, and
independently measured end-line pollution.

The [Ghana audit timing replay](GHANA_AUDIT_TIMING_BENCHMARK.md) compares
treated and control trajectories before and after release of audit findings,
using district officials' survey responses rather than audited transactions.

The [Chile procurement benchmark](CHILE_AUDIT_DISTORTION_BENCHMARK.md)
tests whether increased audit exposure shifts spending between procedures,
and separates scrutiny from detected infractions and eventual sanctions.

The [Guatemala procurement replay](GUATEMALA_PROCUREMENT_THRESHOLD.md)
separates price bunching at a legal procedure cutoff from evidence of
political favoritism.
