# New York City rental vacancies by bedroom count and asking rent

A housing vacancy is not a usable exit option unless it also matches the
household's needs and budget. The [synthetic joint matching test](JOINT_RENTAL_FIT.md)
showed why size and rent marginals alone are not sufficient. Here we measure
their intersection in one historical city survey, without setting a simulator
parameter or estimating actual moves.

## Public-use estimates

New York City's 2023 NYCHVS surveyed the city from January through mid-June
2023. We join the official **All Units** and **Vacant Units** files via their
shared unit identifier and use the subset marked vacant and available for
rent (`OCC=2`). The source definition excludes units that were off-market,
already committed, or unavailable to move into as classified by the survey.
This is not a count of every vacant unit, or an inventory on any single date.
All 81 weights agreed between files on the selected 110 sample records. The
public-use universe reproduces the city's published 33,210 stock estimate
when rounded to tens, compared with 33,214 before that rounding.

Only two asking-rent bands are released. The table uses the lower public-use
band (`ASKINGRENT=1`, around the $2,400 monthly split). The codebook's printed
descriptions overlap at $2,400, so we make no claim about classification of
an exact $2,400 asking rent. Asking rent is not signed lease rent and does
not consistently include utilities. No finer cutoff can be recovered here.

| Minimum bedrooms | All asking rents | In the lower rent band | Normal 95% diagnostic for the joint estimate | Joint sample n |
|---|---:|---:|---:|---:|
| 1 | 29,263 | 10,768 | 7,663–13,873 | 43 |
| 2 | 16,417 | 4,738 | 2,514–6,962 | 19 |
| 3 | 4,415 | 1,069 | −233–2,372 | 4 |

The lower rent band alone has an estimated 12,025 vacancies across all sizes.
Requiring at least two bedrooms cuts that estimate to 4,738, about **14.3% of
all for-rent vacancies** (normal replicate interval 7.7%–20.9%). At the
published weighted point marginals the two-bedroom/lower-rent intersection
could lie anywhere from 0 to 12,025 without the linked records. The joint
estimate instead uses that actual linkage. The three-bedroom joint cell is
particularly sparse; its negative normal endpoint is a warning about the
approximation, not a possible negative unit count.

## Two distinct sources of uncertainty

Each statistic is calculated with the final survey weight and recalculated
with all 80 public-use replicate weights. The variance is the sum of squared
replicate deviations around the full-weight estimate times `4/80`. Ratios
recompute both numerator and denominator per replicate. The reported normal
intervals are individual design-based diagnostics conditional on the
released classifications, not simultaneous guarantees or the official report's
published variance method for all rent-domain estimates.

61 of 110 sample records have a survey allocation flag on rent, and 19 have
one on bedrooms. Holding the vacancy roster and final weights fixed, keep
unflagged codes and let any flagged bedroom or rent code cross the threshold
independently. The pessimistic and optimistic endpoints for the two-bedroom
joint stock are then **2,000 to 14,575 units**. This is a worst-case coding
sensitivity, not a sampling interval and not a claim that those reassignments
are likely. It is not combined with the replicate interval. The wide range
is a reason not to impose a precise stock constraint from this source alone.

## Reproduce

Sources: [NYC HPD files](https://www.nyc.gov/site/hpd/about/research.page),
[codebook, pp. 12, 22, 297–298](https://www.nyc.gov/assets/hpd/downloads/pdfs/about/2023-nychvs-puf-user-guide-codebook.pdf),
[variance guide, §§2 and 8](https://www.nyc.gov/assets/hpd/downloads/pdfs/about/2023-nychvs-guide-to-estimating-variances.pdf),
and [initial findings, p. 20](https://www.nyc.gov/assets/hpd/downloads/pdfs/about/2023%20NYCHVS%20Selected%20Initial%20Findings.pdf).
Use the 2023 [All Units](https://www.nyc.gov/assets/hpd/data/allunits_puf_23.csv)
and [Vacant Units](https://www.nyc.gov/assets/hpd/data/vacant_puf_23.csv)
public-use CSVs. The command checks both SHA-256 digests and emits aggregate
statistics only. An independent pandas merge and NumPy replicate calculation
reproduced the highlighted cell and SE.

```sh
python -m empirical.nychvs_rental_fit.estimate allunits_puf_23.csv vacant_puf_23.csv
python -m unittest discover -s empirical/tests -p test_nychvs_rental_fit.py
```

No household demand, approval rates, queues, relocation flows, or causality
are inferred. This is NYC in 2023, not the US or today's rental market.
