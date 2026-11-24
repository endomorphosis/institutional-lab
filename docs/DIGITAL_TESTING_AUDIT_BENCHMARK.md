# When official scores and external retests disagree

Abhijeet Singh's [2024 Economic Journal study](https://doi.org/10.1093/ej/ueae017)
compared government-run paper and tablet assessments in Andhra Pradesh.
Testing mode was initially randomized by academic cluster within mandals
(subdistricts); a documented rule reassigned 191 of 2,462 schools to
keep testing modes consistent within villages or wards. The experimental
implementation yielded official scores for 38,857 fourth-grade students
in 2,443 schools. A research team independently proctored paper retests
in 117 sampled schools two to three weeks later.

This is an empirical benchmark for **measurement integrity**, not
a validation of the [office-retention model](ELIGIBILITY_RETENTION_FACTORIAL.md).
The study did not attach a formal reward to these scores, and the
planned community report cards were not implemented. Tablet delivery
and enhanced proctor presence also cannot be separated here.

## Replay and matched-sample check

The Python script reproduces all twelve published paper-versus-tablet
slopes, clustered standard errors and sample sizes for Table 2 panels
A and B, to their printed precision. It uses common-item scores as
coded in the archive, actual mode, and academic-cluster CR1 errors.
Adjusted models absorb mandal fixed effects and omit singleton strata.
Panel C's classroom flag algorithm is outside this replay.

| Subject | Original only: adjusted paper advantage (pp) | Original minus retest: adjusted paper advantage (pp) | Retest sample and clusters, adjusted |
| --- | ---: | ---: | ---: |
| Math | 27.55 | 20.36 (SE 3.345) | 1,648 / 45 |
| Telugu | 20.94 | 13.96 (SE 2.771) | 1,638 / 45 |
| English | 27.28 | 18.22 (SE 2.437) | 1,660 / 45 |

Panel A and B have different samples, so subtracting their coefficients
does **not** recover the retest gap. Replaying original and retest
scores on the *same* adjusted math sample gives a 32.81-point original
paper advantage and a 12.45-point retest advantage. Their difference is
20.36 points. Likewise, the paper group's raw math score was 17.06 points
higher initially than on retest, whereas the tablet group's was 2.67
points lower. These are different quantities from the 20.36-point
adjusted contrast of discrepancies.

## A threshold can magnify the discrepancy

For descriptive sensitivity, apply the same illustrative cutoffs
(50%, 75%, 90% correct) to each student's official score and later retest.
These are not policy cutoffs. At **75% in math**:

| Original mode | Official ≥75% | Retest ≥75% | Official-only ≥75% | Retest-only ≥75% |
| --- | ---: | ---: | ---: | ---: |
| Paper (n=770) | 68.1% | 34.5% | 299/770 | 41/770 |
| Tablet (n=880) | 18.6% | 20.6% | 107/880 | 124/880 |

Both directional disagreements are observable, even where group rates
are close. The larger paper discrepancy is consistent with the study's
measurement-distortion interpretation, but a later retest is not a
perfect observation of the same latent skill. Familiarity with paper,
reuse of items, learning between tests, and the matched sample matter.
No student or teacher is labeled as having cheated. Neither threshold
crossings nor the continuous gaps identify the effort types, retention
probabilities, or public-welfare effects in the synthetic model.

For the simulation, keep a scored metric and an independent service
measure separate. Report their joint threshold counts in both
directions as well as the average gap. Do not fit political renewal
from education thresholds.

## Reproduce

Download the [version 1 official archive](https://doi.org/10.5281/zenodo.10727363).
The downloaded ZIP's MD5 matches Zenodo's
`95c80c74124b557c81434d4d73ef135b`. The reader verifies the exact
constructed Stata member by size and SHA-256; it reads only scores and
design groups and exports aggregates. No raw rows or identifiers are
checked into this repository.

```sh
OPENBLAS_NUM_THREADS=1 python -m empirical.score_integrity.digital_testing 3-replication.zip
```

The [pinned aggregate report](../empirical/score_integrity/digital_testing_report.json)
includes both fits for each subject and the complete 2×2 counts for
each illustrative cutoff.
