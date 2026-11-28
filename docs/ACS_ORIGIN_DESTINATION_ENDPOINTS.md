# Interstate mobility: matching origin and destination endpoints

Net migration can hide movement in both directions. For Oregon in the
2025 ACS, **110,629 interstate arrivals and 105,107 departures** yield
a net of **+5,522** on **215,736** combined arrival/departure endpoints.
The separate published 90% margins of error are ±8,600 for arrivals and
±8,507 for departures. This assay does not estimate a margin for the net.

| Oregon, age one and over | Arrivals | Departures | Net | Two-way endpoints |
| --- | ---: | ---: | ---: | ---: |
| 2024 ACS one-year | 118,547 | 112,955 | +5,592 | 231,502 |
| 2025 ACS one-year | 110,629 | 105,107 | +5,522 | 215,736 |

The 2025 departure count was 2.49% of Oregon's prior-residence
endpoint denominator. Ages 18–19 had the largest Oregon age-band point
estimate, 9.31%; no statistical ranking is claimed. The two years'
net point estimates alone do not establish a trend.

## Pairing and checks

- [Census B07001][destination] tabulates respondents by their **current**
  residence, and [B07401][origin] by where the **current respondents**
  lived a year before. Each has an interstate category at E065 for the
  total, plus 15 age bins. These are ages at interview, not at departure.
  The scope is the 50 states plus DC; not Puerto Rico-specific tables.
- Validate the separate estimate and MOE columns, both age/category
  partitions, and the matching same-house, same-county and same-state
  different-county **estimates** across all 1,632 state/DC-age/total-year
  rows. MOEs need not be equal, and are not reconciled by addition.
- Every row satisfies
  `prior = current - from_abroad - interstate_in + interstate_out`.
  For each age/total, state/DC inbound and outbound counts separately
  sum to the B07001 U.S. interstate estimate. The totals on either side
  are **7,157,607** in 2024 and **7,025,589** in 2025. Adding both
  national sides would count two endpoints per interstate mover, not
  twice as many people.
- The [source manifest][manifest] pins each official origin file and
  metadata download plus the retained state rows and 160 metadata
  labels/concepts. Both years' metadata projections match. Destination
  data reuse the existing validated 2024 release and [2025 archive][transfer]
  without changing their contents. An independent parser of the complete
  source tables reproduced all paired rows and derived fields.

## What this can and cannot constrain

**Empirical:** These two-way totals and age profiles can constrain a
model's *observed endpoints* once its observation rules match the survey.
B07401 is not a census of everyone who used to live in a state. It does
not follow people who died or left the survey universe, resolve repeated
moves or returns, identify destinations from these marginals, or measure
feasible or political exit. A [fixed-margin witness assay](ACS_ROUTE_IDENTIFICATION.md)
shows that even the sign of Oregon’s net exchange with Washington is
undetermined by the 2025 state/DC margins. No covariance is inferred from the shared
count identities; thus no confidence interval for gross, net, or shares.

**Formal:** Lean proves the count identity conditional on shared
stayers and the two partitions; gross bounds signed net, and equal
increments to both flows can raise gross without changing net. It does
not prove measurement error is zero or that the assumptions apply to
another data source. **Simulation:** No policy, calibration parameter,
simulator behavior, or regime comparison changed.

```sh
python -m validation.acs_origin_destination.assay
python -m validation.acs_origin_destination.assay --geography 0400000US41
# Download both full B07401 .dat and .json files from the manifest first;
# use the names YYYY-b07401.dat and YYYY-b07401.json:
python -m validation.acs_origin_destination.assay --source-dir /path/to/input
```

[destination]: https://api.census.gov/data/2025/acs/acs1/groups/B07001.html
[origin]: https://api.census.gov/data/2025/acs/acs1/groups/B07401.html
[manifest]: ../validation/acs_origin_destination/manifest.json
[transfer]: RESIDENTIAL_MOBILITY_2025_RESULTS.md
