# State-specific residential mobility baselines

The national [prior-year comparison](RESIDENTIAL_MOBILITY_TEMPORAL.md) does not
show whether a national age profile describes particular states. The opt-in
`empirical.residential_mobility.geographic` workflow addresses that empirical
gap using **all 50 states plus DC, all 15 source age bins and all five endpoint
categories**. It fits 2023 ACS B07001 estimates and compares them with 2024
estimates on the same 765 state-by-age cells. No state or age is selected by its
result, and every method receives the identical evaluation observations.

This is **retrospective aggregate development evidence**, not a holdout or an
institutional comparison. National training includes each state's prior-year
observations; this is temporal input separation, not geographic holdout. The
2024 source had already been inspected before this evaluation was designed.

## Observed sources and coverage

The [new 2023 excerpt and manifest](../empirical/residential_mobility/prior_2023_states/)
retain the unmodified source header, national row and 51 state/DC rows from the
same official full table previously downloaded for the national comparison.
They preserve original row order and line endings, the earlier actual retrieval
timestamp, original-download hash, and a separate excerpt hash and byte length.
This is an additional extraction, not a fresh download or a replacement of old
evidence. The verified prior-year metadata is reused. The existing complete 2024
source and both national source snapshots remain unchanged.

Each year supplies **4,992 count/MOE pairs** including its national reference.
Every one of the 96 national estimates equals the sum of its 51 state estimates;
the usual 22 age/category partitions also reconcile in every geography. All
source 90% count MOEs are retained, but are **not added**. Neither state/national
covariance nor covariance between categories or years is supplied by this table.

The state GEO_IDs use Census state FIPS codes, including 11 for DC. Puerto Rico
is not part of the national current-US-resident universe or this 51-geography
panel. Previous residence in Puerto Rico and US Island Areas is included in the
source's `from_abroad` category. All current residents age one and older,
including group quarters, are covered. Age and state are measured at interview.
Same-house includes people who moved and returned; categories are residence
endpoints, not counts of all moves or departure risks from an origin population.

County/state geometry matters. In particular, DC has no different-county,
same-state category mass in these sources. These zeros are retained without
smoothing. Geographic composition differences cannot be read as government
performance, preferences or differences in policy-induced exit.

Official sources and definitions:

- [2023 B07001 table](https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/1YRData/acsdt1y2023-b07001.dat)
- [2024 B07001 table](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-b07001.dat)
- [2023 B07001 metadata](https://api.census.gov/data/2023/acs/acs1/groups/B07001.json)
- [2024 B07001 metadata](https://api.census.gov/data/2024/acs/acs1/groups/B07001.json)
- [2023/2024 definition checks and population-control limitations](RESIDENTIAL_MOBILITY_TEMPORAL.md#retained-observations-and-provenance)

These federal statistical tables are public-domain US government works. Hashes
check retained-byte consistency, not source authentication or coordinated
source/manifest changes. No agency endorsement is implied.

## Matched 2 × 2 reference design

Four fitted methods cross geographic specificity and age specificity:

| Method | Geography fitted in 2023 | Age fitted in 2023 | Maximum free proportions |
| --- | --- | --- | ---: |
| `state_age` | Each state/DC separately | Each age bin | 3,060 |
| `national_age` | National | Each age bin | 60 |
| `state_pooled` | Each state/DC separately | All ages pooled | 204 |
| `national_pooled` | National | All ages pooled | 4 |

These are maximum counts before structural zeros. A fifth, `always_same_house`,
places probability one on same-house and has no fitted parameters. Pooled models
use estimated population mass, not equal weighting of ages or states. The
larger models have more flexibility and noisier local survey estimates; they
are descriptive baselines, not estimated behavioral mechanisms.

`fit_state_baselines(prior_panel)` has no target argument. The public evaluator
fits before loading 2024. Replacing all target observations with another coherent
table leaves every fitted probability unchanged. Exact fitted probabilities are
retained once per distinct row in the report. No target-age or state population
is used to choose or fit a model.

## Scores and explicitly different aggregations

For each state-age cell, predicted shares p and observed shares q use the same
five categories. TV is half the sum of absolute discrepancies; excess Brier is
the sum of squared discrepancies. Expected categorical Brier equals excess
Brier plus `1 − sum(q²)`, equivalently the q-weighted score against each possible
one-hot category. It is an algebraic survey-mass-weighted score, not validation
on independent individual histories.

Two summaries retain within-cell error before averaging:

1. **Target state-and-age weighting:** weight each cell by its 2024 population
   divided by national 2024 population.
2. **Equal-state, target-age weighting:** give each state/DC 1/51 weight, then
   use its 2024 age proportions within that state.

Both are descriptive evaluations conditional on observed target composition.
None of these methods forecasts population counts. State-specific age-weighted
scores and every cell's score are also retained. Separate pooled state and
national scores average predicted shares first, permitting offsetting errors.

Fitting and cell/state/pooled score arithmetic use exact `Fraction` values.
Displayed scores are binary64 numbers, not exact ratio strings. Cross-state
means use `math.fsum` over rounded, exact weighted state terms; the report makes
this rounding boundary explicit. Exact-ratio probabilities remain available.

## Retained results

Target state-and-age weighted scores:

| Method | Within-cell TV | Expected Brier | Excess Brier |
| --- | ---: | ---: | ---: |
| State age | 0.01064815 | 0.21004792 | 0.00025664 |
| National age | 0.02117134 | 0.21071530 | 0.00092403 |
| State pooled | 0.05569547 | 0.21610844 | 0.00631716 |
| National pooled | 0.05756060 | 0.21654499 | 0.00675372 |
| Always same house | 0.11762824 | 0.23525647 | 0.02546519 |

Giving each state equal weight raises state-age TV to **0.01659667**, versus
**0.02448605** for national-age. State-age has lower target-age-weighted TV in
43/51 states and lower excess Brier in 43/51 states, but the sets differ. The
national-age baseline wins TV in Alabama, Kansas, Kentucky, Maine, North Dakota,
South Dakota, Tennessee and Wyoming. It wins excess Brier in Alabama, Kentucky,
Maine, Missouri, North Carolina, North Dakota, South Dakota and Tennessee.
These are descriptive point-estimate comparisons, not significance tests.

State-age improves TV in **513/765** cells and excess Brier in **503/765** cells.
The remaining 252 and 262 cells favor national-age, respectively; none tie.
Cells are not independent trials, and their totals do not give a sampling
precision or an empirical success probability.

**Pooling reverses the apparent geographic advantage.** National pooled TV is
0.00358285 for state-age, 0.00355044 for national-age, 0.00339271 for state-pooled
and 0.00334839 for national-pooled. Pooled excess Brier has the same ordering.
Small national error therefore does not imply equally small error within states
and ages. All favorable and unfavorable results remain in the
[full report](../validation/residential_mobility_geographic/retrospective.json).

This supports geographic specificity in a descriptive prior-year endpoint
baseline for these observed point estimates, with clear exceptions. It does
not identify migration causes, calibrate a policy-response hazard or establish
future superiority of a more complex model. Census sampling/nonresponse,
imputation, overlapping interview/lookback windows, population-control vintages
and the 2024 international-migration methodology change remain relevant.

No covariance, share confidence interval, p-value or independent sample size is
fabricated from source MOEs. No new simulation, Lean theorem, institutional
ranking, demographic-fairness finding or whole-society validation is claimed.
The integrated engine remains household-only and fails the national ACS coverage
contract. No strategic-game or integrated-society parameter is changed.

## Reproduce and verify

```sh
python3 -m empirical.residential_mobility.geographic --output runs/mobility-geographic.json
python3 -m unittest empirical.tests.test_residential_mobility_geographic -v
# Optional original-download verification, using the previously retained full file:
python3 -m empirical.residential_mobility.geographic \
  --original-2023-table /path/to/acsdt1y2023-b07001.dat \
  --output runs/mobility-geographic-original.json
```

The workflow requires no new dependencies or network requests. It verifies
hashes, official labels, complete geography coverage and all partitions before
fitting/scoring. It refuses existing output files, output symlinks and paths
inside empirical inputs or frozen history; these are not defenses against
hostile concurrent filesystem changes. Tests independently parse every source
cell and enumerate one-hot Brier outcomes, check exact fitted probabilities,
target-input isolation, corruption rejection, unfavorable results, output guards
and retained-report reproduction. `make check` includes them.

## Prior-only trend competitor

[Categorical trend forecasts](RESIDENTIAL_MOBILITY_TREND.md) extrapolate the
2022–2023 state-age profile change with fixed half/full strengths and exact
probability-simplex projection. Both worsen retrospective 2024 state-level scores
relative to persistence in all 51 jurisdictions; cell-level exceptions and all
weighting sensitivities are retained rather than suppressing the negative result.
