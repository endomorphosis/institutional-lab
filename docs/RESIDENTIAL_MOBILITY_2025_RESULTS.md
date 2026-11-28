# 2025 ACS mobility endpoint transfer: fixed models, new outcome year

The [frozen comparison](RESIDENTIAL_MOBILITY_2025_FREEZE.md) was committed
and verified on main at `45bda48e565c4f5687e687ea4a55eb22037ba865`
before this run retrieved 2025 B07001 outcome values. The 2025 release was
already public, so this is not a forecast issued before release. The methods,
coefficient, cells and scoring rules were unchanged after retrieval.

## Transfer result

| 2024-origin prediction | State-age population-weighted excess Brier (primary) | Equal-state excess Brier | National pooled excess Brier |
| --- | ---: | ---: | ---: |
| State-age persistence | 0.000262035 | 0.000648476 | 0.00000510325 |
| National-age persistence | 0.000902005 | 0.001590325 | 0.00000504198 |
| Fixed 89.1% state-age blend | **0.000245431** | **0.000590396** | 0.00000509650 |

The blend reduced the primary error **6.34%** versus state-age persistence.
It had the lowest excess Brier in **40 of 51** state/DC results; state-age
persistence won 10 and national-age persistence won one (Alabama).
Pure state-age persistence won California, Colorado, Connecticut, Illinois,
Maryland, Minnesota, New York, Texas, Virginia and Washington. All 51
state/DC results are in the [report][report]. National-age persistence still
won after national pooling, which uses 2025 population composition and allows
local errors to cancel. None of the models predicts population totals.

## Outcome source and checks

The [Census 2025 B07001 Summary File][table] and [API metadata][meta] were
retrieved at 09:11 UTC on November 28, 2026, after verifying the freeze on
GitHub. The [manifest][manifest] records actual retrieval times and SHA-256
of the complete downloads and of retained files. The retained table is the
byte-exact header and US/state/DC rows. The retained metadata is a canonical
projection of the 192 estimate/MOE labels and concepts; those match the
retained 2024 descriptions. Validation checks 4,992 estimate/MOE pairs and
reconciles the 96 national estimate sums; MOEs are not added or used as
effective sample sizes.

The Census Bureau's [2025 definitions][defs] (printed pages 135–137) and
[2024 definitions][defs24] (printed pages 131–134) use comparable core
categories and the age-one-plus current-resident endpoint. This includes
group quarters, treats returns to the same residence as same-house, and
includes Puerto Rico and U.S. Island Areas in the U.S. from-abroad category.
The wording on response allocation is not identical. The [Census comparison
guidance][comp] separately cautions about geographic boundaries and population
controls. This is not a claim of identical survey operations.

An independent Decimal program parses both sources directly and reproduces
all 765 cell calculations, the aggregate scores and all state/DC winners.
The published Lean proofs from the freeze check only blend arithmetic.
The empirical result is about predicting aggregate survey shares for a
later year using existing published estimates. It does not identify moves
that returned before interview, migration hazards, policy effects, or the
behavior of people outside the survey universe. No society-engine mechanism
or real-world governance claim is validated. Differences have no attached
confidence interval or sampling significance.

```sh
python -m validation.acs_mobility_2025.evaluate
python -m validation.acs_mobility_2025.independent_score
```

[report]: ../validation/acs_mobility_2025/report.json
[manifest]: ../validation/acs_mobility_2025/observed/manifest.json
[table]: https://www2.census.gov/programs-surveys/acs/summary_file/2025/table-based-SF/data/1YRData/acsdt1y2025-b07001.dat
[meta]: https://api.census.gov/data/2025/acs/acs1/groups/B07001.json
[defs]: https://www2.census.gov/programs-surveys/acs/tech_docs/subject_definitions/2025_ACSSubjectDefinitions.pdf
[defs24]: https://www2.census.gov/programs-surveys/acs/tech_docs/subject_definitions/2024_ACSSubjectDefinitions.pdf
[comp]: https://www.census.gov/programs-surveys/acs/guidance/comparing-acs-data/2025.html
