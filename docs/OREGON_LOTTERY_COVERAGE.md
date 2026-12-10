# Oregon's lottery awarded a chance to apply, not automatic coverage

[Run 520](AGENDA_SERVICE_CAPACITY.md) distinguishes eligibility from
actual service. Oregon's 2008 Medicaid lottery provides a separate
empirical anchor for that distinction: random selection let adults
apply for OHP Standard. It did not enroll them automatically, confer
coverage forever, or schedule a treatment appointment.

## Administrative first stage: three clocks, distinct outcomes

[Finkelstein and colleagues, QJE 2012, pp. 1063–64, 1070][qje]
report 89,824 listed people, of whom 35,169 were selected in 29,664
households. Winners had 45 days from form mailing to submit paperwork.
The paper reports **approximately** 60% returning applications and
30% enrolling, not exact funnel counts. Selection was assigned at the
household level; the main individual analysis has 29,834 selected
and 45,088 controls, totaling 74,922. The raw list and the analysis sample
differ by 14,902 individuals, not by 14,902 refusals.

[Table III, full-sample columns only][qje-table], reports adjusted
lottery-assignment coefficients, not the raw enrollment mean for
winners. The denominator for the first two probabilities and the fourth
is the individual; the third row is measured in months per individual.

| Administrative outcome | Control mean | Assignment coefficient (SE) |
| --- | ---: | ---: |
| Ever on Medicaid during study window | 0.141 | +0.256 (0.0035) |
| Ever on OHP Standard during study window | 0.027 | +0.264 (0.0029) |
| Months on Medicaid during study window | 1.408 | +3.355 (0.045) |
| On Medicaid at the September 30, 2009 study end | 0.106 | +0.148 (0.0031) |

The two Medicaid probabilities differ by **10.8 percentage points in
their printed assignment coefficients**, not an individual retention
rate. If coverage on the final day is nested in ever covered and the
same linear regression design is used, subtraction gives the implied
coefficient for coverage at some point but absent at the final day.
The difference has no reported contrast standard error here. The paper
notes that differential matching could modestly overstate the first
stage. Renewal and control-group coverage can both change the contrast;
there is no estimated recertification hazard in this replay.
Neither adding an adjusted coefficient to an unadjusted control mean
nor dividing 3.355 by 0.256 identifies observed enrollment in winners
or an individual spell length.

## Linked household evidence: the child spillover changes with horizon

[Sacarny, Baicker and Finkelstein, author's 2021 manuscript, Table 3][woodwork]
analyze 52,873 geocoded, filtered households using linked Medicaid
records. Their reported underlying 74,922 individuals match the earlier
study's count, but they report 66,210 base households where QJE reports
66,385. The difference of 175 is a discrepancy between published
frames, not identification of which households differ. Within the
second analysis, Section 3.3 and the tabulated sample counts give
53,147 geocoded less 274 excluded, yielding 52,873. A [later robustness
paragraph][woodwork-robustness] instead says 275. We retain the
reconciling methods count, not the inconsistent prose count, for
this sample arithmetic.

The later study clocks outcomes from the weekday after forms were
sent to the adult draw. The coefficients below are **enrolled members
per household** caused by lottery assignment as estimated in that
study, not individual probabilities. Children could qualify
independently of the adult lottery. The adult column is reservation-list
adults, not all adults in each household.

| Day | Child coefficient (SE) | Adult coefficient (SE) | Reported child/adult ratio |
| ---: | ---: | ---: | ---: |
| 30 | +0.023 (0.005) | +0.224 (0.004) | 0.103 |
| 90 | +0.024 (0.005) | +0.223 (0.004) | 0.110 |
| 180 | +0.020 (0.006) | +0.211 (0.004) | 0.093 |
| 270 | +0.010 (0.006) | +0.152 (0.003) | 0.068 |
| 365 | +0.008 (0.006) | +0.141 (0.003) | 0.059 |

The authors report that the one-year child estimate is not statistically
significant. That is not a zero result or a test of the change from day
90. Nor is a change in the ratio evidence of the same children losing
coverage. The printed ratios can differ from division of displayed
rounded coefficients. Under nearest-thousandth rounding for numerator,
denominator and ratio, the respective intervals overlap in all five
rows. This arithmetic check supplies neither confidence intervals nor
hidden unrounded values.

## What this calibrates, and what it leaves open

These are reference targets for **applying, enrollment, coverage at a
dated endpoint and household spillovers** in one policy experiment.
They are not a basis for fitting a service-appointment queue, assuming
enrollment implies treatment, or transporting a take-up rate across
regimes. There are no new appointments, individual linked histories,
selection-regression re-estimates, or simulated regime results here.
Lean checks the nested-indicator identity, count arithmetic and
rounding intersection; it does not verify PDF extraction, regression
assumptions, identification, or that individual coverage persisted.

The [source pins](../empirical/ohie_coverage/sources.json),
[extracted observations](../empirical/ohie_coverage/observed.json)
and [frozen report](../empirical/ohie_coverage/report.json) are separate.
Omit the source flag to replay the frozen observations without a PDF
reader. With the two exact original PDFs, replay also checks PDF bytes,
pages, numeric rows and a same-sample 90-day cross-check to Table 2.

```sh
python -m empirical.ohie_coverage.replay --source-dir /path/to/originals
python -m unittest discover -s empirical/tests -p test_ohie_coverage.py -v
```

[qje]: https://economics.mit.edu/sites/default/files/2022-08/The%20Oregon%20Health%20Insurance%20Experiment%20%20Evidence%20f.pdf#page=7
[qje-table]: https://economics.mit.edu/sites/default/files/2022-08/The%20Oregon%20Health%20Insurance%20Experiment%20%20Evidence%20f.pdf#page=23
[woodwork]: https://economics.mit.edu/sites/default/files/2022-08/SBF-Woodwork-2021-06.pdf#page=35
[woodwork-robustness]: https://economics.mit.edu/sites/default/files/2022-08/SBF-Woodwork-2021-06.pdf#page=23
