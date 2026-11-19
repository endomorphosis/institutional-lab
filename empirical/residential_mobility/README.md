# Observed US residential mobility baseline: 2024 ACS

This component describes current-resident composition. It is not a policy-induced
exit model, causal elasticity, transition kernel or forecast. It fits no simulator
parameters. The official source is Census 2024 ACS 1-year B07001, Geographical
Mobility in the Past Year by Age for Current Residence in the United States.
Only national GEO_ID 0100000US is extracted.

## Reproduce

From this archive's root, with Python 3.10+ and the standard library:

```
python empirical/residential_mobility/ingest.py --verify
python -m unittest discover -s empirical/tests -v
```

Omit `--verify` to regenerate from retained, hash-verified raw data. For an
independent download, use a fresh destination:

```
python empirical/residential_mobility/ingest.py --fetch --output /tmp/acs-mobility-new
python empirical/residential_mobility/ingest.py --verify --output /tmp/acs-mobility-new
```

The raw directory contains actual official downloads, not reconstructed source
files. The manifest records URLs, retrieval time, byte counts and SHA-256 hashes.
Hashes certify byte integrity, not independent authentication. Fetch failures
exit nonzero and substitute no data. Existing evidence is not overwritten. Both
source downloads and extraction must succeed before writing a fetched snapshot.
Verify is offline and read-only. Review upstream changes as a new snapshot.

## Coverage and mapping

Counts and published 90% margins of error are persons, not households or events.
The universe is current US residents age 1 year and over, including household and
group-quarters residents. Infants are excluded. Group-quarters mobility patterns
may differ from household patterns. Interviews occur throughout 2024 and ask
about residence one year earlier, not moves during the calendar year. Same-house
residents include people who moved away and returned to that same residence.
This is not a count of every move or a start-of-year exposed population.

All 96 estimate/MOE pairs are preserved with source labels and variable IDs.
Summary-file B07001_E001/M001 map to metadata B07001_001E/001M, and similarly for
subsequent cells. Six blocks start at 001, 017, 033, 049, 065 and 081: total,
same house, within county, different county within same state, different state,
and abroad. Each block contains its total followed by 15 age bins:
1–4, 5–17, 18–19, 20–24, 25–29, 30–34, 35–39, 40–44, 45–49, 50–54,
55–59, 60–64, 65–69, 70–74 and 75+.

Shares are fractions in [0,1], with the corresponding current-resident age-group
population as denominator. Six age sums and sixteen residence-category partitions
must exactly reconcile: 22 checks. Missing values, negative Census sentinels,
nonintegral values, malformed rows, duplicate/missing national records and changed
labels are rejected rather than imputed. MOEs are retained but not added. No
covariance, confidence intervals or MOEs for derived shares are invented.

## National result

| Residence one year earlier | Persons | Share |
| --- | ---: | ---: |
| Same house | 297,038,514 | 88.2372% |
| Different house, same county | 19,924,391 | 5.9187% |
| Different county, same state | 9,963,763 | 2.9598% |
| Different state | 7,157,607 | 2.1262% |
| Abroad | 2,552,193 | 0.7581% |
| Total | 336,636,468 | 100% |

Different residence: 39,597,954 persons (11.7628%). The generated profile also
contains all age-specific counts, source MOEs and descriptive shares.

## Interpretation boundaries

“Abroad” includes previous residence in foreign countries, Puerto Rico and U.S.
Island Areas, including Armed Forces members and dependents. It is not limited
to foreign-country immigration; returning residents are included. People who
left and remain outside the current-resident universe are not counted. These
scope conventions follow official 2024 ACS Subject Definitions pp. 132–133.

The different-state category identifies current residents who came from another
state, not departures caused by policy. Neither migration motives, moving costs,
institutional exposure, treatment/control contrasts nor counterfactuals are
identified. Age differences are not age-specific causal government responses.
ACS sampling and nonsampling uncertainty remain. Using these shares as simulated
exit hazards requires an additional explicit modeling assumption and a suitable
origin-based exposure population. This component leaves that bridge uncalibrated
and establishes neither institutional superiority nor an ESS.

Official sources:
- https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b07001.dat
- https://api.census.gov/data/2024/acs/acs1/groups/B07001.html
- https://www2.census.gov/programs-surveys/acs/tech_docs/subject_definitions/2024_ACSSubjectDefinitions.pdf#page=132

## Prior-year reference model

The opt-in [temporal workflow](../../docs/RESIDENTIAL_MOBILITY_TEMPORAL.md) adds
verified official 2023 estimates and prior-only fitted endpoint-share baselines.
It compares all 15 ages and all five categories with the already-inspected 2024
table, retaining an unfavorable pooled ordering alongside favorable within-age
comparisons. It does not modify this 2024 snapshot or fit a policy-exit mechanism.

```sh
python3 -m empirical.residential_mobility.temporal --output runs/mobility-temporal.json
```

## State-specific prior-year references

The [geographic comparison](../../docs/RESIDENTIAL_MOBILITY_GEOGRAPHIC.md) retains
all 51 state/DC geographies and crosses state/national fitting with age-specific/
pooled fitting. It preserves every state-age score, exact prior-only probability,
source count/MOE, local failures and the unfavorable national pooled ordering.
National averages can conceal substantial state-age discrepancy. This is
retrospective observed composition evidence, not institutional performance or
a geographic holdout; the national prior includes each state's prior data.

```sh
python3 -m empirical.residential_mobility.geographic --output runs/mobility-geographic.json
```

## Prior-transition-calibrated state/national blend

The opt-in [shrinkage workflow](../../docs/RESIDENTIAL_MOBILITY_SHRINKAGE.md)
adds verified official 2022 state/national observations and fits one Brier weight
on 2022→2023. It transfers that weight unchanged to 2023→2024, with all previous
baselines and a fixed half blend retained. This improves observed within-cell
aggregate scores but loses in some states and after national pooling. It is not
an untouched holdout, uncertainty model or calibration of institutional exit.

```sh
python3 -m empirical.residential_mobility.shrinkage --output runs/mobility-shrinkage.json
```

## Sampling-uncertainty source readiness

The [replicate-source audit](../../docs/RESIDENTIAL_MOBILITY_UNCERTAINTY_SOURCES.md)
documents why the inspected public VRE package cannot supply covariance for this
one-year B07001 benchmark: it is a five-year package and omits B07001. A separate
PUMS design is a possible next step, not a drop-in uncertainty correction.

## Endpoint/event identification and target readiness

[The event-history diagnostic](../../docs/ENDPOINT_EVENT_IDENTIFICATION.md) computes exact conditional bounds on ever-moved people and event totals under explicit optional move caps. Its target contract refuses direct scoring of integrated move-event counts against ACS endpoints and leaves institutional feasible-exit shares unidentified.
