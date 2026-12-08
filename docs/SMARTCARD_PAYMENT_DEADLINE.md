# A faster average payment is not a deadline receipt rate

[Table 2 of the Smartcards manuscript][table] reports employment-program
(NREGS) **control means** of 34 days for measured payment lag and 12 days
for absolute deviation from a week-specific mandal median. The experiment
compares lag with a [14-day benchmark][benchmark]. Its [appendix
definition][appendix] starts the measured lag at the end of the relevant
study week and ends at reported collection. The unit is an individual-week,
not an invoice or every eligible worker. The two clocks should not be
treated as a direct audit of legal compliance.

| NREGS individual-week outcome | Control mean | Treatment contrast (clustered SE), plain / adjusted | Estimation cases, plain / adjusted |
| --- | ---: | ---: | ---: |
| Payment lag | 34 days | −5.8 (3.5) / −10 (3.5) | 14,213 / 7,201 |
| Absolute deviation from the week-specific mandal median | 12 days | −2.5 (0.99) / −4.7 (1.6) | 14,213 / 7,201 |

These are separate published estimates, not new regressions. The case
counts are for the reported estimations, not control-group observation
counts. Twelve days is a **mean** absolute deviation around the stated
reference, not a standard deviation or a median absolute deviation. The
paper's [Figure 4(b)][quantile] reports smoothed quantiles of residualized
outcomes. That is additional evidence about the distribution, but it does
not supply a raw count of receipts by day 14.

## What the two printed control moments alone permit

This is an exact sensitivity calculation treating the printed centers
34 and 12 as illustrative targets. The fictional rows are not observed
study participants and their deadlines are inclusive.

1. **If every week's reference were fixed at 34:** the mean is also 34,
   so of the 12 days of average absolute deviation, exactly 6 are below
   the reference (in expectation). Each observation at or below 14
   uses at least 20 days of that lower deviation budget. Thus the
   timely share is at most 6/20 = **30%**. The distributions
   `18×3, 34×2, 50×3` and `14×3, 34×4, 54×3` attain 0% and 30%;
   each has median 34 and the same two target moments. This common
   reference is an extra assumption, not a property established by the table.
2. **If references can vary by week:** put 24 observations at 14 days
   in week one. Put 3 at 30, 2 at 94 and 3 at 158 in week two. The weekly
   medians are 14 and 94. The pooled mean is still 34 and the mean
   absolute deviation from each observation's week median is still 12.
   But **75%** are now at or below 14 days. The [exact report][report]
   also has witnesses at 50% and 95%. In the mathematical abstraction
   with no imposed support ceiling the share can approach, but not
   reach, 100%. The largest lags must grow in that construction. It
   is not a claim about the original survey window or actual rates.

For calibrating a simulation, a faster average measured lag is not a
substitute for the chance of money arriving before it is needed. Match
the clock and the covered population, and obtain raw deadline counts
or delay histograms with receipt status, a follow-up window, and unpaid
or right-censored obligations separately. These examples do not
establish actual receipt rates, the timing distribution of the
treatment arm, a relative deadline performance ranking, or any result
about political regimes. No simulation default or world changed.

- **Evidence:** Original study and frozen manuscript transcription.
- **Computation:** Nonnegative finite witnesses, uniquely checked weekly
  medians, and exact rational summaries, not a fitted model of the trial.
- **Formal:** Seven Lean declarations and two regression examples check
  fixed-reference inequalities and scaled witness sums. They do not prove
  source interpretation, Python refinement, or the absence of other
  study constraints.

```sh
python -m validation.smartcard_payment_deadline.assay | cmp validation/smartcard_payment_deadline/report.json -
python -m validation.smartcard_payment_deadline.source_replay /path/to/smartcards.pdf
python -m unittest discover -s tests -p test_smartcard_payment_deadline.py -v
```

[table]: https://econweb.ucsd.edu/~kamuralidharan/papers/Published%20Articles/Building%20State%20Capacity.pdf#page=33
[benchmark]: https://econweb.ucsd.edu/~kamuralidharan/papers/Published%20Articles/Building%20State%20Capacity.pdf#page=17
[appendix]: https://econweb.ucsd.edu/~kamuralidharan/papers/Published%20Articles/Building%20State%20Capacity.pdf#page=63
[quantile]: https://econweb.ucsd.edu/~kamuralidharan/papers/Published%20Articles/Building%20State%20Capacity.pdf#page=41
[report]: ../validation/smartcard_payment_deadline/report.json
