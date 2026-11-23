# The local-versus-cross-county gap replicates in 2026

The [published Table 13 benchmark](CPS_MOVE_REASON_COMPOSITION.md)
showed different move reasons for local and county-crossing movers in
2022 and 2023. This follow-up validates a fixed-width extractor on
[2023 public-use CPS ASEC records](https://www2.census.gov/programs-surveys/cps/datasets/2023/march/)
before computing the same predeclared directional comparisons in the
[2026 release](https://www2.census.gov/programs-surveys/cps/datasets/2026/march/).
2026 estimates here are calculated from public-use records, not copied
from a published Census Table 13. All 16 selected 2023 cells reproduce
at the published precision of one thousand persons.

## Weighted point estimates

| 2026 completed move scope | Raw person records | Estimated persons | Employment as main reason | Housing as main reason |
|---|---:|---:|---:|---:|
| Within county | 4,579 | 14,200,961 | 11.18% | 50.99% |
| Cross county, domestic | 3,276 | 9,574,982 | 29.98% | 28.60% |
| Cross county, same state | 1,735 | 5,567,223 | 21.40% | 37.43% |
| Cross state | 1,541 | 4,007,759 | 41.90% | 16.32% |

The two cross-county subgroups exhaust the cross-county row. The
employment contrast is **+18.80 percentage points** and the housing
contrast **−22.39 points**, consistent with both predeclared directions.
There are no domestic in-scope records with reason code zero. These
are surveys of people who moved, not of moves attempted or desired.

## Allocation sensitivity

Of the 2026 weighted mover population in each scope, 17.83% of the local
and 32.19% of the cross-county reason codes have a nonzero allocation
flag. Restricting to known, zero-flag reasons gives gaps of +23.55
(employment) and −28.69 (housing) percentage points. That is a
selected-population check, not a correction for missingness or evidence
that allocation is ignorable.

A more demanding check allows every flagged or unknown reason to change
while scopes, weights and unflagged known reasons stay fixed. For one
reason at a time, a cohort's share ranges from its known reason weight
over total weight to that ratio with all uncertain weight put into the
reason. Opposite endpoint assignments across scopes attain the two
bounds. The [Lean theorem](../lean/OpenEndpoints.lean) checks this
criterion by cross multiplication. In 2026 the resulting gap ranges are **[−3.28, +46.74]** for
employment and **[−44.87, +5.15]** for housing. Both contain zero, so
neither direction is robust to arbitrary reassignment. The two ranges
are separate, not a joint confidence region. This does not imply that
flagged reasons are wrong. Nor is it a bound on survey sampling,
geography misclassification, or unflagged response error.

## Scope and replay

Use only person records with MIG_MTR3 codes 2–6, with codes 3–6 pooled
as domestic intercounty. Exclude abroad and out-of-universe codes, and
retain counts by raw scope for audit. Exact integer MARSUPWT counts
have two implied decimals. Keep reason-zero weight and nonzero I_NXTRES
weight separately and take their union for the reassignment envelope.
A zero flag means no change recorded in that field; it is not proof of
a personal response. The design and year-specific dictionary links
are in [design.json](../empirical/cps_move_reason_microdata/design.json).
The [report](../empirical/cps_move_reason_microdata/report.json) pins
aggregate counts and exact fractional results, not individual records.
This is an observed reason-composition check, not a governance-choice
estimate or a comparison of sampling uncertainty across waves.
No replicate-weight confidence intervals are claimed.

Replay from official gzip files (their expected SHA-256s are in the
extractor):
`python -m empirical.cps_move_reason_microdata.assay 2023.dat.gz 2026.dat.gz`.
