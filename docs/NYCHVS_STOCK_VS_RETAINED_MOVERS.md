# NYC standing rental vacancies are not the recent mover cohort

The [NYC vacancy benchmark](NYCHVS_RENTAL_FIT.md) measures rentals offered
when the survey took place. This companion uses a separate portion of the
2023 NYCHVS public-use release to measure the current contract-rent profile
of renter households whose earliest current occupant moved into the unit in
2022. They are observed still housed at interview. This deliberately excludes
move-ins no longer represented at that address, repeats within-year or
unit-level churn, and whether a unit ever appeared in the standing vacancy
stock. It is not an annual lease-start or migration count.

| Minimum bedrooms | 2022 renter cohort still in place in 2023, contract rent $1–$2,399 | Share of 2022 renter cohort still in place | 2023 vacant for rent, lower asking band | Share of 2023 for-rent vacancies |
|---|---:|---:|---:|---:|
| 1 | 139,852 | 43.0% | 10,768 | 32.4% |
| 2 | 63,513 | 19.5% | 4,738 | 14.3% |
| 3 | 24,010 | 7.4% | 1,069 | 3.2% |

The denominators are 325,432 retained 2022 renter households and 33,214
for-rent vacancies. The former rounds to the city's published 325,400. The
2+ bedroom cells draw on 156 occupied and 19 vacant sample observations.
Their composition difference is +5.25 percentage points, with individual
normal replicate interval −2.16 to +12.66 points. That does not distinguish a
nonzero difference at this conventional diagnostic threshold. The 3+ vacancy
domain has four observations, so its ratio interval has poor normal behavior.

**Why this matters for the simulator:** the prior-cohort count can be much
larger than the standing vacancy benchmark even in the same size and broad
price range. Neither count can replace the other, and their quotient does not
identify vacancy duration, fresh capacity per tick, or the probability of
completing a move. Rent for occupied units is measured in the survey, not
necessarily what was paid on entry; nominal contract rent can differ from
asking rent. The vacancy release's lower asking band is near a $2,400 split
and does not reveal exact boundary classification. No-rent occupied units
remain in the cohort denominator but are omitted from its positive-rent
numerators. Allocation flags, unobserved departures, nonparallel rent
measurement, and other market or application restrictions are not corrected
by survey weighting.

## Reproduce

Join `ALLUNITS` with `OCCUPIED` within 2023 by `CONTROL`; select `TENURE=1`
and treat `HHFIRSTMOVEIN=2022` as the earliest arrival among current
occupants. Separately join `ALLUNITS` and `VACANT` as in the previous
benchmark. The program pins all source digests and verifies per-unit weights
against both sets of source data. Each contrast is recomputed within all 80
shared 2023 replicates before using the survey's `4/80` variance formula.
Intervals concern released classifications, not total measurement error.

Sources: [2023 public use files](https://www.nyc.gov/site/hpd/about/research.page),
[2023 codebook](https://www.nyc.gov/assets/hpd/downloads/pdfs/about/2023-nychvs-puf-user-guide-codebook.pdf),
[variance guide](https://www.nyc.gov/assets/hpd/downloads/pdfs/about/2023-nychvs-guide-to-estimating-variances.pdf)
and [2023 initial findings, Table 10](https://www.nyc.gov/assets/hpd/downloads/pdfs/about/2023-nychvs-selected-initial-findings.pdf).

```sh
python -m empirical.nychvs_rental_fit.recent_movers \
  allunits_puf_23.csv occupied_puf_23.csv vacant_puf_23.csv
python -m unittest discover -s empirical/tests -p test_nychvs_recent_movers.py
```
