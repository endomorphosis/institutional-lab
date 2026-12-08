# A payment-weighted completion indicator is not a count of recipients

[Table E.2 of the Smartcards manuscript][table] records whether a
respondent had been paid for a given week's NREGS work **by their
interview**, with observations weighted by official payment amounts.
The four displayed control means are 0.9. This is not a statement
that 90% of workers were paid by a uniform date, or that 90% of
the rupees owed were actually received. A weekly observation is
not necessarily a unique recipient. The [appendix][timing] describes
typical interview timing (about ten weeks after work on average),
not a common cutoff. This source is different from the audited
[Table 2 lag moments](SMARTCARD_PAYMENT_DEADLINE.md).

| Published comparison | Plain (clustered SE) | Baseline-adjusted (clustered SE) |
| --- | ---: | ---: |
| All included work weeks, cols. 3–4 | +0.029 (0.033) | +0.032 (0.035) |
| First four work weeks, cols. 5–6 | +0.040 (0.034) | +0.044 (0.036) |
| Last three work weeks, cols. 5–6 | −0.035 (0.059) | −0.034 (0.063) |
| Printed first-vs-last test p-value | 0.19 | 0.21 |

The estimation counts 11,854 and 11,174 are the counts for the
two specifications, repeated across column pairs. They are not
control group or week-range denominators. The early/late test is
not an equivalence test. Even a small estimate for the weighted
indicator by interview does not show equal completion rates at a
fixed deadline. No new regression or inference is calculated here.

## Conditional bound on the share of observations paid

Use the printed value as an **illustrative exact weighted share**
`q`. Consider one same cohort of positive-weight observations.
If all weights lie in `[m, R·m]` for some `m > 0`, then the
ratio of the average weight on paid rows to that on unpaid rows
lies between `1/R` and `R`. The weighted odds of receipt
are the count odds multiplied by that relative average weight.
Undoing the odds gives the sharp count-share bounds:

```text
q/(q + R·(1−q))  ≤  share by count  ≤  R·q/(R·q + 1−q).
```

For the lower bound assign the maximum weight to every paid row
and the minimum to every unpaid row; swap them for the upper
bound. The [exact report][report] includes finite weighted-row
witnesses at each endpoint:

| Hypothetical max/min positive weight | With q = 0.90 exactly | With q in [0.85, 0.95] |
| ---: | ---: | ---: |
| 1 | 90% | 85% to 95% |
| 3 | 3/4 to 27/28 | 17/26 to 57/58 |
| 9 | 1/2 to 81/82 | 17/44 to 171/172 |

For example, one paid row at weight 9 and one unpaid row at weight
1 yield the weighted share 9/10, but only 1/2 by count. With 81 paid
rows at weight 1 and one unpaid row at weight 9, the same weighted
share corresponds to 81/82 by count. The ratios are not measured
for this study. Without a verified ratio cap, the two mathematical
bounds can approach zero and one; positive weight and exact q between
zero and one prevent either endpoint on the positive-weight cohort.
An inclusive half-tenth display interval is shown separately as a
sensitivity assumption, not a documented rounding rule or a confidence
interval. Rows with zero weight, if present, require a separate
denominator and are not covered by the formula.

For a service-delivery benchmark, report both reach by count and
the funded exposure attached to recipients flagged paid; neither
replaces actual amounts received. Store who was eligible, which
clock was used, what remained unpaid/censored by the observation
date, and the count and balance denominators separately. This audit
adds no trial microdata, estimated unweighted rate, simulated world,
calibration parameter, or regime comparison.

- **Evidence:** Original study, published payment block and measurement
  context; no extrapolation to a uniform follow-up clock.
- **Computation:** Exact weighted arithmetic and conditional endpoint
  witnesses. They are not case reconstructions.
- **Formal:** Seven Lean declarations and two examples check normalized
  count/weight inequalities and witnesses, not the survey weights,
  inference, or Python refinement.

```sh
python -m validation.smartcard_paid_yet_weights.assay | cmp validation/smartcard_paid_yet_weights/report.json -
python -m validation.smartcard_paid_yet_weights.source_replay /path/to/smartcards.pdf
python -m unittest discover -s tests -p test_smartcard_paid_yet_weights.py -v
```

[table]: https://econweb.ucsd.edu/~kamuralidharan/papers/Published%20Articles/Building%20State%20Capacity.pdf#page=81
[timing]: https://econweb.ucsd.edu/~kamuralidharan/papers/Published%20Articles/Building%20State%20Capacity.pdf#page=60
[report]: ../validation/smartcard_paid_yet_weights/report.json
