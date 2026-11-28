# 2025 ACS bilateral destination forecast freeze

**Status: forecast frozen, outcome not scored.** At the November 28, 2026,
18:03 UTC check, the [Census State-to-State Migration Flows index][index] listed
2024 as its latest workbook and the [expected 2025 workbook URL][candidate]
returned HTTP 404. This freeze is prospective relative to the official 2025
**joint route workbook**, not to all 2025 evidence: the separate published
B07001/B07401 state point margins were already examined. None of those margins
enter the forecasts. We make no claim about other possible sources of bilateral
information. If the official workbook was already public before the repository
freeze, mark the evaluation retrospective.

## What is fixed before scoring

For the 50 states and DC, predict the destination of an age-1-and-over mover
whose residences at survey and one year earlier are in different states/DC.
For each origin, predict across its 50 other jurisdictions, not the probability
of moving, intermediate departures, retained population, or repeated moves.

- **Persistence:** that origin's distribution of destinations in the pinned 2023
  route table.
- **Pooled:** 2023 inbound destination totals as weights for every origin, removing
  that origin as a destination and renormalizing. It does not remove that
  origin's contributions to other destinations' historical inbound totals.
- **Blend:** `14/15 × persistence + 1/15 × pooled` with a single global weight.
  The weight was chosen after examining retrospective 2024 results; 2024 is
  tuning/development evidence, not independent validation of the blend. No
  state-specific weights, no retuning on 2025. The 2023-to-2025 transfer is
  a two-year gap between survey vintages, not a two-year move window.

The baselines use the same largest-remainder normalization as the pinned
2023→2024 transfer (per-origin scale 1,000,000; ties by ascending two-character
FIPS). The frozen scale is 15,000,000: multiply each baseline numerator by 15;
the blend numerator is `14*p + q` from the original baseline numerators.
There is no second rounding step. The code and pinned hashes are enough to
regenerate the entire forecast without network access:

```sh
python -m validation.acs_bilateral_2025_freeze.assay
python -m validation.acs_bilateral_2025_freeze.assay --rows | sha256sum
```

The second command must give
`3e4c5e2ff17735f3ab03038d03c480d4d68e942263249f51e6d30291fa7a3f8b`.
The hashed bytes are 2,550 compact ASCII JSON rows in (origin FIPS,
destination FIPS) order, with no trailing newline. Each row contains the two
FIPS strings and scaled persistence, pooled, and blend numerators in that order.

## Fixed analysis at official release

1. Use the first official 2025 release if its bytes can be verified. Record
   publication timing, workbook URL and SHA-256, orientation (prior→current),
   labels, universe, and normalizer/normalized export hashes. Inspect actual
   2025 workbook sheets; do not assume the 2024 schema. Reconcile duplicate
   workbook representations point-for-point and check MOEs if both give them.
   Match the exact 51×51 frame, direction-specific Census point margins and
   national mass for state/DC interstate moves, with positive mover counts at
   every origin. Independently reconcile the same-universe point margins with
   the already archived 2025 B07001/B07401 extract. If release provenance,
   universe, frame, or reconciliation cannot be verified, stop and report the
   discrepancy; do not quietly change the target or treat a revision as first
   release.
2. Exclude within-state diagonals and all external origins/destinations (including
   Puerto Rico). Keep reported numeric zeros fixed; only explicit unavailable
   off-diagonal cells verified from the workbook may vary. Require a feasible
   integer completion under exact same-frame point margins. Do not substitute
   zero for suppression, use MOEs as caps, or release an imputed route table.
3. Use the full categorical Brier score (sum across the 50 destination
   coordinates, no factor of 1/2). The **primary** contrast is blend minus
   persistence, reported both mover-pooled (weights equal to origin mover shares)
   and equal-origin (weights 1/51). Report blend minus pooled as secondary and
   persistence minus pooled as a control. In every paired optimization, both
   methods face the same completion; use the full joint transport constraints
   for each endpoint. Report all individual-origin intervals as diagnostics,
   never only selected states. Separate extrema need not be attained by the
   same completion across comparisons or estimands.
4. A wholly negative interval favors the first method for every completion;
   wholly positive favors the second. `[0,0]` is an exact tie; any other interval
   containing zero does not certify a strict uniform winner. Keep the two
   primary weightings separate; do not claim joint improvement unless both
   certify it. Do not use secondary comparisons to overturn a primary result.

The included scorer accepts an **already reconciled** frame, not a raw release
workbook. A separate source-specific normalizer and verification are required
at release. The tests replay the 2024 tuning target and an exhaustively scored
synthetic masked grid; neither is a 2025 result. These are identification
bounds conditional on released estimates, not survey confidence intervals.

**Evidence boundary.** Lean checks the denominator-cleared convex-mixture
identity for squared error, not the implementation, workbook or forecast
ranking. No new simulator runs or parameter estimates result from the freeze.
A holdout success would strengthen a non-institutional destination benchmark
that simulated exit forecasts should compete with on the same observer frame;
it would not identify a causal effect of exit rights or favor any regime.

[index]: https://www.census.gov/data/tables/time-series/demo/geographic-mobility/state-to-state-migration.html
[candidate]: https://www2.census.gov/programs-surveys/demo/tables/geographic-mobility/2025/state-to-state-migration/State_to_State_Migration_Table_2025_T13.xlsx
