# Migration crossings are not linked endpoint movers

Across 48 exit-enabled worlds from the [frozen regime-placement design][design],
the integrated engine records **1,285 person-crossings**, but only **475**
opening founders who survive and finish at a different site. Those are
different outcomes on different populations, not a discrepancy to correct
with a fitted multiplier.

| Site ecology, exit on | Worlds | Person-crossings, all people | Surviving founder endpoint moves | Surviving founders with crossings who returned to their original site |
| --- | ---: | ---: | ---: | ---: |
| Abundant | 24 | 643 | 272 | 19 |
| Constrained | 24 | 642 | 203 | 16 |
| Pooled | 48 | 1,285 | 475 | 35 |

Nearly equal crossing totals mask different linked endpoint counts.
The gap of 810 is exactly:

- **42** crossings beyond the first among surviving founders ending away.
- **73** crossings by survivors who finished back at their original site.
- **452** crossings by founders absent from the closing living roster.
- **243** crossings by nonfounders.

This is an accounting partition, not a causal decomposition. Of 1,440
founder instances across exit-on worlds, 813 are in the closing living
roster, and 419 closing residents are nonfounders. The exit-off worlds
record no crossings and no changed-site founder endpoints. Counts pool
replicate-person instances, not unique people across worlds.

## Preserve both directions

For each world, the [report][report] retains a 3 × 3 matrix of shared
opening/closing founder IDs. Sum off-diagonals by rows for departures and
columns for arrivals; each cell compares the same linked people, not
full site populations. In exit-on worlds:

| Initial regime | Linked arrivals | Linked departures | Net | Gross endpoints |
| --- | ---: | ---: | ---: | ---: |
| Neomonarchy | 153 | 163 | −10 | 316 |
| Resident vote | 148 | 164 | −16 | 312 |
| Hereditary | 174 | 148 | +26 | 322 |

Summing gross across the three regimes counts two endpoints per mover.
These regime aggregates are descriptive and conditional on endogenous
survival and fixed placement; neither a small net nor a high turnover
identifies a governing regime's causal effect.

## Evidence boundaries

**Simulation:** Deterministic replay reproduces every frozen native cell;
the observer does not alter simulator dynamics. It tracks site
membership, not distinct addresses, and does not identify the full routes
from endpoint counts alone. A separate person-path calculation reproduced
all cell matrices, crossings, and cohort classifications.

**Formal:** Lean proves that a changed site needs at least one crossing,
that a nonempty no-self-crossing path returning to its original site needs
at least two, and the aggregate gap identity. It does not prove that model
traces represent human behavior.

**Empirical:** The [two-way Census benchmark][acs] motivates reporting
arrivals and departures separately, but its prior/current residency
universe, calendar window, geography, age and survey weights are not
matched by these 8-tick, three-site worlds. No ACS fit score, real annual
move hazard, political exit opportunity, or evidence for or against
neomonarchy is asserted.

```sh
python -m validation.regime_migration_endpoints.assay
python -m unittest discover -s tests -p test_regime_migration_endpoints.py
```

[design]: ../validation/regime_placement_exit/design.json
[report]: ../validation/regime_migration_endpoints/report.json
[acs]: ACS_ORIGIN_DESTINATION_ENDPOINTS.md
