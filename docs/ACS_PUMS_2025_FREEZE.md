# Frozen 2025 ACS PUMS mobility comparison

On November 28, 2026, the [Census release schedule][schedule] still listed
the 2025 one-year PUMS release as TBD. This packet freezes predictions,
one comparison and the target data contract without retrieving or scoring
2025 PUMS outcomes. The previously published 2025 **B07001 tabulations**
were already examined; this freeze is prospective for the PUMS scoring,
not blind to all related 2025 statistics or an independent replication
of the [five-category tabulation analysis][previous].

## Fixed predictions and frame

The [packet][packet] pins **765 state/DC-by-age cells** (51 × 15), current
residents age one and over including group quarters, excluding current
Puerto Rico residents. Predictions use only 2024 B07001 counts. Compare
state-age persistence against the same fixed blend used previously:
**0.8910513350292882** state-age and the remainder national-age, with
the weight fitted on 2022→2023. Collapse the two same-state B07001 move
categories before scoring. The four outcomes are:

1. Same residence a year ago.
2. Different residence in the same state/DC.
3. Different state/DC.
4. Previous residence outside the 50 states/DC (including Puerto Rico and
   U.S. Island Areas, consistent with the U.S. B07001 scope).

An independent raw 2024 table derivation matched the exact rational
prediction matrix (6,120 numbers), SHA-256
`e92f0a28038fd08d62d764998433864993b0f3a3ce1330557ddaeeb441108ccb`.
The [Oregon pilot][pilot] established a four-category prototype, not
the results of this 51-geography analysis.

## One primary comparison

For each record, compare the two fixed predictions at its actual
state and age cell. The national contrast is **state-only minus blend**
expected one-hot Brier, using the same current person records and
weights for both models. Positive favors the blend. Algebraically the
paired excess-Brier difference is identical. This is not an equal-state
average, nor an assessment of the Brier score of one nationally pooled
prediction vector.

Compute the ratio of the sum of weighted differences to the sum of
weights for the full sample and each of the 80 replicate weights.
Use each replicate's own national denominator and retain the shared
replicate index across all geographies. Negative replicate contributions
are permitted. The planned 90% normal interval is the full contrast
± 1.645 times its SDR standard error, using the fixed multiplier 4/80
on squared differences from the **full** estimate. If no replicate
difference exceeds the 1e-14 replay tolerance, suppress that interval
rather than implying exact precision. An interval including zero is
inconclusive, not evidence of equivalence. This measures target
sampling variation conditional on fixed priors, not training or coefficient
uncertainty, nonsampling error, or cross-year dependence.

## Intake gate and evidence boundary

Before obtaining target **records**, check the official 2025 person-file
codebook and release identity without viewing outcome values. Verify
the year, population, age/geography, group quarters, origin codes and
shared replicate definition. The frozen scorer validates normalized
integer aggregates, not raw source authenticity. The results step must
pin full archive hashes, enforce complete coverage and unique person
keys, check official verification totals and replay normalized inputs
from source. Independently reproduce all 81 contrasts with at least
50-digit decimal arithmetic within absolute tolerance 1e-14. Reject an
incompatible release rather than changing the crosswalk, model, scope,
or primary metric after inspection. No outcome archive or results are
included here.

**Formal:** Lean checks the denominator-cleared one-hot score contrast
and cancellation under shared signed weights. It does not prove Census
comparability, confidence-interval coverage, or Python/Lean equivalence.
**Empirical:** The origins are official survey estimates, but there is
no new observed target result. **Simulation:** Nothing estimates an
exit hazard, adjusts a policy, or establishes a regime effect.

```sh
python -m validation.acs_pums_2025_freeze.freeze
python -m validation.acs_pums_2025_freeze.freeze --predictions | sha256sum
python -m unittest discover -s empirical/tests -p test_acs_pums_2025_freeze.py
```

[schedule]: https://www.census.gov/programs-surveys/acs/news/data-releases/2025/release-schedule.html
[previous]: RESIDENTIAL_MOBILITY_2025_RESULTS.md
[pilot]: ACS_PUMS_PAIRED_MOBILITY.md
[packet]: ../validation/acs_pums_2025_freeze/packet.json
