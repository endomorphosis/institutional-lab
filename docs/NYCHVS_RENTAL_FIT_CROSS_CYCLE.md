# NYC rental exit stock in 2021 and 2023: price bands do not align

The citywide 2023 [size-and-rent benchmark](NYCHVS_RENTAL_FIT.md) has a
historical comparison, but the earlier survey file groups its asking rents
differently. This comparison separates what follows from the released price
bands from what depends on accepting the survey's allocated responses.

## Joint stock under a common nominal question

For each survey, link the all-unit and vacant-unit files on the within-cycle
public unit identifier, select `OCC=2` (vacant and available for rent), and verify
that both files report the same weights on those records. Some 2021 cases
outside `OCC=2` have an asking-rent code; a valid code alone must not define the
denominator. The final weights sum to about 103,188 available units in 2021
(279 records) and 33,214 in 2023 (110 records).

Consider monthly asking rent **strictly below $2,400**, in nominal dollars,
plus a minimum bedroom count. The 2021 bands 1 and 2 are wholly below the
threshold; band 3 ($2,300–$3,099) crosses it. Counting no qualifying records
from that band, or counting all of them, gives lower and upper endpoints
conditional on the released codes. In 2023, the lower band is published with
an ambiguous exact-$2,400 endpoint; treating its full count as eligible is
an upper comparator for a strict cutoff, not an assertion about exact rent.

| Minimum bedrooms | 2021 bands entirely below cutoff | 2021 including crossing band | 2023 full lower band | Minimum 2021 minus 2023 at released point weights |
|---|---:|---:|---:|---:|
| 1 | 32,863 | 54,765 | 10,768 | 22,095 |
| 2 | 16,155 | 24,224 | 4,738 | 11,417 |
| 3 | 2,516 | 4,066 | 1,069 | 1,447 |

The 2+ bedroom stock is smaller in the 2023 released point comparison even
if no 2021 crossing-band records are counted. But the estimated share of the
entire available stock is much closer: 15.7%–23.5% across the 2021 band
endpoints and 14.3% for the 2023 lower band. These are not confidence bounds
for a common price-adjusted change.

## What the comparison does not establish

- Each endpoint gets its own within-cycle replicate diagnostics (80 weights;
  scale `4/80`); a shared denominator is recomputed in every ratio replicate.
  NYCHVS is a longitudinal housing-unit sample, with two-thirds of 2023
  sample units included in the city's matched analysis. Nothing here links
  identities or replicate indices across years. No independence assumption,
  cross-year change SE, or significance test is used.
- Of the eligible sample records, 119 of 279 had an allocated rent in 2021
  and 61 of 110 in 2023. Treat all flagged bedroom and rent codes as ambiguous
  and hold survey weights and the eligible roster fixed. For 2+ bedrooms the
  2021 minimum falls to 10,758 and the 2023 upper comparator rises to 14,575.
  The worst-case minimum gap is then **−3,818**, so the direction is not
  guaranteed under unrestricted recoding. This does not estimate how
  likely an error or alternative assignment is.
- The fixed nominal cutoff holds dollars constant, not purchasing power.
  Available units are a survey stock, not completed flows, applicant demand,
  leases guaranteed to any household, or a causal estimate of exit discipline.
  The 3+ bedroom cells are especially small. Do not calibrate a model's
  admission capacity by treating these stocks as known thresholds.

## Reproduce

The [official file index](https://www.nyc.gov/site/hpd/about/research.page)
links the 2021 and 2023 all-unit and vacant files. See the [2021 codebook,
p. 251](https://www.nyc.gov/assets/hpd/downloads/pdfs/about/2021-nychvs-puf-user-guide-codebook-v2.1.pdf),
[2023 codebook, p. 297](https://www.nyc.gov/assets/hpd/downloads/pdfs/about/2023-nychvs-puf-user-guide-codebook.pdf),
and the [2023 initial findings, matched sample technical appendix](https://www.nyc.gov/assets/hpd/downloads/pdfs/about/2023-nychvs-selected-initial-findings.pdf).
The CLI verifies source digests and emits only aggregate statistics.

```sh
python -m empirical.nychvs_rental_fit.cross_cycle \
  allunits_puf_21.csv vacant_puf_21.csv allunits_puf_23.csv vacant_puf_23.csv
python -m unittest discover -s empirical/tests -p test_nychvs_cross_cycle.py
```
