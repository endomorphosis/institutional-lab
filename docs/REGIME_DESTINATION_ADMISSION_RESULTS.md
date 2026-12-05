# Fixed-total receiving policy: simulated exit endpoints

**Model result, not empirical evidence.** In the
[frozen](REGIME_DESTINATION_ADMISSION_PROSPECTIVE.md) 384-world panel,
concentrating receiving headroom lowered neomonarchy's pooled relative exit
response by **1.81 percentage points versus resident voting** and **2.15
versus hereditary rule**, averaging the three rotations. Its pooled relative
response remained positive under each of the four vectors. This measures
being alive away at tick eight, not welfare or political stability.

## Fixed founder cohort

The primary outcome is the share of all opening founders who are alive at a
different physical site at tick eight. Regime labels refer to their opening
sites. The physical limit is 36 at each site and each policy vector sums
to 96; household exit on/off is crossed with all six regime placements,
four seeds and two ecologies. A returnee alive at home, a deceased mover
and an alive-away founder are different outcomes. The denominator is 480
per pooled vector/gate/role, 240 within an ecology, and 60 within a block.

| Ordered receiving policy | Alive away, exit on: Neo / vote / hereditary | Relative exit effect: Neo minus vote | Neo minus hereditary |
| --- | ---: | ---: | ---: |
| (32,32,32) | 150 / 132 / 126 | 3/80 | 1/20 |
| (36,30,30) | 137 / 127 / 126 | 1/48 | 11/480 |
| (30,36,30) | 145 / 138 / 134 | 7/480 | 11/480 |
| (30,30,36) | 147 / 136 / 128 | 11/480 | 19/480 |
| Mean of three rotations | — | 7/360 | 41/1440 |
| Mean rotations minus uniform | — | **−13/720** | **−31/1440** |

Every exit-off arm had zero crossings and zero alive-away endpoints. Under
the 144 matched exit-off comparisons, founder tick projections and closing
RNG digests matched; this does not establish equality of every internal state.
The pooled moderation was negative under both ecologies for both comparators:
abundant −1/360 (vote), −13/360 (hereditary); constrained −1/30 and −1/144.
At block level the signs were not uniform (vote: two positive, five negative,
one tie; hereditary: two positive, six negative). In the constrained ecology,
two individual rotations had negative Neo-relative responses against
hereditary rule (−1/240 each), despite all rotations being positive in the
pooled comparison. Neither this heterogeneity nor the pooled average is a
population uncertainty estimate.

## Native movement accounting

| Ordered policy, exit on | Household commits | Person crossings | Transport food | Physical denials | Policy denials | Commits after earlier policy veto elsewhere |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| (32,32,32) | 880 | 1,119 | 880 | 265 | 90 | 4 |
| (36,30,30) | 849 | 1,084 | 849 | 257 | 159 | 8 |
| (30,36,30) | 912 | 1,163 | 912 | 198 | 49 | 4 |
| (30,30,36) | 877 | 1,118 | 877 | 231 | 110 | 4 |

Concentrating the same nominal total did not move all outcomes in one
direction. One rotation generated more crossings than uniform even though
all three rotations narrowed the pooled relative alive-away gap. A crossing
may involve a nonfounder or repeat mover. The fallback tally requires a
prior same-tick policy veto at another site for the exact same ordered
household and origin. It is neither a measure of latent demand nor a
counterfactual count of induced moves. No decomposition attributes the
endpoint change causally to these vetoes. Secondary pooled meal moderation
even differs by comparator (+43/1440 versus voting, −61/1440 versus
hereditary), in recorded meal units per opening founder, not welfare.

## Evidence and replay

- **Simulation:** One complete execution of the frozen arms; no rerolls.
  The archive retains all planned keys, live sites and alive bits, journal
  events, observation values, migration charges and RNG digests. The journal
  reconstructs all live sites across 3,072 tick projections. These are two
  records from the same engine, not independent observations of society.
- **Formal:** The unchanged [Lean module](../lean/DestinationAdmissionDesign.lean)
  proves the equal-total and rotation-mean arithmetic and conditional
  contrast cancellation. It does not derive these simulated outcomes.
- **Empirical:** This run adds no population observations or parameter
  calibration. The panel has conflict disabled and ends after eight ticks;
  it cannot establish permanent migration, welfare or a real regime ranking.

The [complete score archive](../validation/regime_destination_admission_prospective/score_report.json.gz)
contains all absolute and contrast rows by pooled sample, ecology and seed
block, including all secondary outcomes. The
[trace](../validation/regime_destination_admission_prospective/execution_trace.json.gz)
was produced only after the exact runner and scorer were independently
reviewed on the published harness commit `421804488e9749850c96db0a04e9bb627658d8b6`.

| Receipt | SHA-256 |
| --- | --- |
| Runner | `55f3f8d47d97f8e51490f904079d68cd617cc6ae5e80732e69c8ec60a6e819f4` |
| Scorer | `4cba048b511226d89cb70a266c0c13f534bc33f6e65e8d25b1a3151e42fe74f0` |
| Compressed trace (34,899 bytes) | `42a3819f284efbc9563a9135f9766ead55b29abde468d326fc51334042266caa` |
| Compressed score (14,025 bytes) | `27d0d75a25069ed0cac4d7e9eea6ed97e1ca3f30939f47ab649df5e6cb0eea08` |

Verify the retained outcomes without generating new worlds:

```sh
python3 -m unittest discover -s empirical/tests -p test_regime_destination_admission_results.py -v
```

For a post-hoc partition of the same archived endpoints by the roomier
site's relation to origin and destination, see the
[geometry replay](REGIME_DESTINATION_ADMISSION_GEOMETRY.md).
