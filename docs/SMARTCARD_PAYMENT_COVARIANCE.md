# A payment gap is a paired outcome, not two independent endpoints

The Indian Smartcards trial randomized the rollout of payment
infrastructure. [Table 3 of the authors' February 2016 manuscript][primary]
reports treatment contrasts in government disbursements, survey-reported
receipts, and the difference. Their [published study][aea] describes
the experiment. The model should keep the official transfer and the
amount reported received distinct, but should not automatically
treat their estimated errors as independent.

The manuscript's columns 1, 3 and 5 use the same stated control
structure. The calculation below is **conditional on the same
linear estimator, matched rows, weights and cluster-variance
convention**. The printed counts and descriptions are consistent
with those requirements; no underlying rows or covariance matrix
were used. Columns 2, 4 and 6 instead use each outcome's own
baseline mean. Do not recover a covariance from that adjusted
triple just because its printed counts are equal.

| Unadjusted result | Official effect (SE) | Receipt effect (SE) | Gap effect (paired SE) | Implied correlation, allowing printed rounding |
| --- | ---: | ---: | ---: | ---: |
| Employment program, rupees per household-week | +11 (12) | +35 (16) | −24 (13) | 0.534 to 0.660 |
| Pension program, rupees per beneficiary-month | +4.3 (5.3) | +12 (5.9) | −7.5 (3.9) | 0.752 to 0.773 |

These are treatment-control **estimates from the original study**,
not a new regression. Both displayed coefficient triples reconcile
with official minus receipt within decimal rounding; the pension
center need not subtract exactly. Its effect and the employment
effect are on different units; do not pool or directly rank them.

## What a common design gives, and what it doesn't

For paired official and receipt estimates with standard errors
`a` and `b`, a gap standard error `d` implies
`2 Cov = a² + b² − d²`. For the employment program the displayed
official and receipt errors would give a gap SE of 20 if treated
as independent. The reported paired gap SE is 13. The displayed
implied correlation is 77/128, and it remains positive throughout
the rounding box. Likewise, the pension variance would be
62.9 under independence, versus 15.21 for the reported gap.
This is evidence that an independence assumption doesn't reproduce
the table **under the paired identity**, not a new inference test.

The [exact report](../validation/smartcard_payment_covariance/report.json)
uses closed half-display-unit intervals and only feasible variance boxes.
The correlation is monotone in each coordinate over these particular
boxes; the bounds are attainable within that arithmetic abstraction.
They are **not confidence intervals**, and they do not prove the
underlying covariance can vary freely given the real sample.
The [development lock](../validation/smartcard_payment_covariance/design.md)
records the guard and rejects unmatched or incompatible inputs.

A negative employment control-group gap is possible in the printed
records. It is not measured negative diversion: official records
and beneficiary reports differ in coverage, household jobcard
linkage and measurement. The estimate concerns the bundled rollout,
not the effect of any single authentication mechanism. For a fair
institutional comparison, record official disbursement and reported
or verified receipt with linkage and uncertainty; do not fit extraction
or political performance to a raw discrepancy. No regime effect,
default change or simulated world follows.

- **Evidence:** Original experimental design and both manuscript
  panels, including the two unadjusted sets of effects/SEs, control
  means and counts. No new participant data, causal estimate,
  cross-outcome test, or claims about current deployments.
- **Computation:** Exact rational reconciliations and rounding
  ranges with independent table and arithmetic checks.
- **Formal:** Five Lean declarations and two examples check arithmetic
  identities and positive covariance bounds given the declared inputs,
  not common sample identity or Python refinement.

```sh
python -m validation.smartcard_payment_covariance.assay | cmp validation/smartcard_payment_covariance/report.json -
python -m validation.smartcard_payment_covariance.source_replay /path/to/smartcards.pdf
python -m unittest tests.test_smartcard_payment_covariance -v
```

[primary]: https://econweb.ucsd.edu/~kamuralidharan/papers/Published%20Articles/Building%20State%20Capacity.pdf#page=34
[aea]: https://www.aeaweb.org/articles?id=10.1257/aer.20141346
