# Chile audit threshold: procurement procedure substitution

Gerardino, Litschig and Pomeranz (2024), [*AEJ: Applied Economics*, 16(4), 71–108](https://doi.org/10.1257/app.20220512), study Chilean public procurement in 2011–2012. Crossing an audit-priority cutoff raised the probability of a procurement audit. Near the cutoff, spending shifted away from public auctions and toward direct contracting. This benchmark recomputes contrasts from the exact printed estimates and clustered standard errors in the [May 2023 author-hosted manuscript](https://www.econ.uzh.ch/dam/jcr%3Aba646c6f-f8c4-49f0-a8e9-f86340cd362a/Distortion%20by%20Audit%20-%20AEJ%20Applied.pdf). It is a published-cell benchmark, not a re-estimation of the regression discontinuity using microdata.

## Local change at the cutoff

Tables 3 and 4 report jumps as shares. We match columns (3) and (6) by reported bandwidth, polynomial, controls and sample size. We do not divide outcome-specific optimal-bandwidth columns by a first stage from a different bandwidth. The two columns are sensitivity checks, not independent experiments.

| Fixed specification | Entity-years | Audit probability, pp (SE) | Auction spending share, pp (SE) | Direct contracting share, pp (SE) |
| --- | ---: | ---: | ---: | ---: |
| ±4, local linear, column 3 | 477 | +18.1 (6.9) | -6.9 (3.2) | +6.1 (2.8) |
| ±10, local quadratic, column 6 | 992 | +19.3 (8.4) | -8.5 (2.7) | +7.3 (2.5) |

The point estimate for **direct minus auction** is +13.0 pp and +15.8 pp across the specifications. The respective approximate 95% envelopes are [+1.24, +24.76] and [+5.61, +25.99] pp even with the covariance most adverse to precision. The sum is -0.8 and -1.2 pp, with envelopes [-12.56, +10.96] and [-11.39, +8.99] pp: the result does not establish exact one-for-one displacement. A two-contrast Bonferroni check for both individual directions excludes zero in column 6, not column 3. For each linear contrast we bound its SE by the sum of the weighted marginal SEs in absolute value; no covariance matrix is assumed.

### Why not calibrate to a per-audit effect?

The raw ratios of reduced form to first stage are -38.1 and -44.0 pp for auctions and +33.7 and +37.8 pp for direct contracting. The squared first-stage z statistics are 6.88 and 5.28; the authors caution about weak instruments. To show magnitude sensitivity without assuming the two estimates are independent, invert the approximate normal moment inequality `|Y - b X| <= 1.96 (sY + |b| sX)`. Here `Y` is the outcome jump, `X` is the audit-probability jump, and the two `s` values are printed marginal SEs. The right side uses the maximum SE allowed by Cauchy–Schwarz for that candidate `b`. With the positive denominator band in both columns, the extrema follow from the ratios of endpoint pairs. This is a conservative sensitivity envelope under the normal approximation, not joint coverage of two marginal intervals, exact finite-sample inference, or the paper's own weak-IV test. All four ratio envelopes reach beyond at least one logically feasible bound for a causal change in a share. That indicates weak precision, not a prediction outside [-100,+100] pp. The reduced-form jumps are firmer targets.

## What the additional checks measured

In Table A12's supplemental audit sample, the raw average checks per purchase are 18.91 for direct contracts and 50.65 for auctions. Of the adjusted gap of 31.66 checks, 28.54 are at the award stage; 2.24 of the 2.70 additional detected infractions are also there. The adjusted follow-up difference is +12 pp (SE 7 pp), not a measured increase in sanctions. The archive follows table cells rather than the slightly different rounding in the surrounding prose. Audited purchases were not randomly assigned to procurement procedure in this comparison; more detected infractions could reflect both more scrutiny and differences across contracts. Neither counts nor follow-up identify true misconduct, missed infractions, or false positives.

**Use in Institutional Lab.** The [formal action-substitution assay](AUDIT_ACTION_SUBSTITUTION.md) compares two ways to misbehave. Chile adds a different test: agents can switch between procurement procedures, not necessarily between kinds of misconduct. Compare model predictions for the audit-probability jump and the two spending-share jumps at a common cutoff. Keep process compliance checks, detected infractions, follow-up and realized sanctions separate; do not equate direct contracting with corruption, or treat the cutoffs as evidence about constitutional regime performance.

Rebuild with only Python standard library. To verify the retained cells against the original source, use Poppler's `pdftotext`:

```sh
python -m empirical.chile_audit_distortion.benchmark > /tmp/chile-audit.json
diff -u empirical/chile_audit_distortion/report.json /tmp/chile-audit.json
python -m empirical.chile_audit_distortion.verify_pdf /path/to/author-paper.pdf
python -m unittest empirical.tests.test_chile_audit_distortion -v
```
