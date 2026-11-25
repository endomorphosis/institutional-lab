# Brazil: audit disclosure can help or hurt an incumbent

This benchmark reconstructs published estimates from [Ferraz and Finan (2008), Table VI](https://eml.berkeley.edu/~ffinan/Finan_Audit.pdf#page=34)
for eligible Brazilian mayors in the 2004 municipal election. It is
separate from the [later legal-action benchmark](BRAZIL_AUDIT_OUTCOME_COVARIANCE.md).
The comparison is pre-election versus post-election auditing and
disclosure, holding the number of reported violations and local radio
availability at specified values in the fitted model. Radio availability
was not randomized, and no reported violation does not prove innocence.

## Read the fitted effect at the same reported facts

Take only the four coefficients multiplied by the pre-election
indicator. For `v` reported violations and `r` local AM stations the
published linear-probability contrast is `a + b*v + c*r + d*v*r`.
Reconstructing the two specifications that use station counts without
additional interaction profiles gives:

| Reported violations | Full sample, no station | Full sample, one station | At most five violations, no station | At most five violations, one station |
| ---: | ---: | ---: | ---: | ---: |
| 0 | −5.9 pp | +17.0 pp | −3.3 pp | +23.8 pp |
| 1 | −5.2 pp | +5.9 pp | −5.1 pp | +6.3 pp |
| 2 | −4.5 pp | −5.2 pp | −6.9 pp | −11.2 pp |
| 3 | −3.8 pp | −16.3 pp | −8.7 pp | −28.7 pp |

These are changes in fitted reelection probability, not predicted
levels, sample means, or changes from adding a station. Table VI's
printed coefficients give −16.3 points at three violations and one
station in the full sample; the authors describe −16.1 points in the
text. The range from rounding the four printed coefficients is
[−16.7, −15.9] points, so those two sources agree within display
precision. The full and restricted fits use overlapping samples
(373 and 362 observations), not two independent experiments.

At one station, the fitted sign changes between one and two reported
violations in both columns, even allowing for coefficient rounding.
A model in which disclosure can only impose a penalty on an incumbent,
and never change support upward, cannot match the positive fitted
cells exactly. It misses the full-sample zero-violation/one-station
point by at least 16.9 points even after allowing for display rounding.
That is a point-fit diagnostic, **not** a population-level rejection:
the authors' full-sample F tests for zero and three violations at one
station have p-values around .09.

## Do not invent the missing covariance

For a single linear restriction the reported `F(1, df)` is the
squared t statistic. The prose estimates at zero and three violations
give approximate individual SEs of 10.0 and 9.6 points. The published
paper does not report their covariance, so taking the difference as
if the estimates were independent is not a valid test.

The replay uses the triangle and reverse triangle inequalities for the
standard deviations of a linear combination. It intersects bounds
from the four printed coefficient SEs with constraints from the two
reported F tests. With display rounding allowed, the one-station
three-versus-zero gradient has an SE bounded by about 1.8 to 19.7
points. The widest normal-reference envelope includes zero. This is a
conservative envelope across covariance possibilities, not an estimated
confidence interval for the gradient. It neither shows a zero gradient
nor proves a sign reversal in the population.

**Use in Institutional Lab:** keep media reach separate from detection;
give favorable and adverse disclosures separate response parameters so
one does not force the other. Fit reelection in its own observation
layer. This table supplies no fine, removal, or migration response
and does not tell us how constitutional regimes rank. It reconstructs
printed estimates only; it does not refit the authors' municipal data
or use the study's richer control interactions or household-radio fit.

```sh
python -m empirical.brazil_election_disclosure.replay
python -m unittest empirical.tests.test_brazil_election_disclosure -v
```
