# Voucher portability: what billing misses

**Historical empirical benchmark, not a simulator fit.** A family can move
between housing agencies while the receiving agency bills the original
agency, or the receiving agency can absorb the voucher into its own program.
A billing record can end when the latter happens even if residence does not
change. The standard [HUD portability guidebook](https://www.hud.gov/sites/dfiles/PIH/documents/HCV_Guidebook_Moves_and_Portability.pdf#page=34)
distinguishes the accounting categories. This benchmark measures what goes
wrong if billed portability is mistaken for all mobility.

## An observed stock measure, not move counts

[Abt/PAHRC Exhibit 12](https://www.pahrc.org/wp-content/uploads/2025/07/Testing_Performance_Measures_for_the_Moving_To_Work_Program_Report.pdf#page=31)
uses HUD FY 2013 and FY 2014 Voucher Management System reports for 38 Moving
to Work (MTW) housing agencies and 118 comparison agencies. The comparison
agencies are weighted. The exhibit excludes absorbed port-ins and port-outs.

| Billed statistic | MTW | Comparison | MTW minus comparison |
| --- | ---: | ---: | ---: |
| Port-outs, mean count per agency | 228.2 | 172.7 | +55.5 |
| Port-outs, median count | 64.0 | 75.3 | −11.3 |
| Port-outs, average agency stock share | 2.6% | 3.1% | −0.5 pp |
| Port-ins, mean count per agency | 251.3 | 130.7 | +120.6 |
| Port-ins, median count | 137.6 | 22.3 | +115.3 |
| Port-ins, average agency stock share | 4.3% | 3.2% | +1.1 pp |

Even within the billed channel, the sign of the outbound mean count
contrast differs from the sign of the average stock-share contrast.
The denominator is the agency's stock of administered vouchers; averaging
agency shares is not a pooled household probability, and the count summaries
cannot be divided to reconstruct it. The printed 90% comparison-only
intervals are retained in the replay, not treated as intervals for the
difference. The observed contrasts are not causal effects of MTW.

Baltimore's [FY 2024 plan proposal](https://www.habc.org/media/3628/01-habc-mtw-annual-plan_fy2024_-8-3-23.pdf#page=53)
illustrates the difference in units: it reports about 1,300 ongoing port-outs
being administered elsewhere at any given time, about 1,100 vouchers absorbed
by one agency during 2022, and 67% of port-outs leasing in one jurisdiction.
Do not divide those first two numbers. One is a stock description, the
other an absorption flow, and neither is a count of new moves. This account
is not validation of the proposed policy or a claim about current totals.

## Conditional missing-channel check

Fix the original snapshot, each agency's reference stock denominator, and
the comparison weights. Assume an additional, disjoint numerator for
absorbed placements could be measured on that same scale. Let `a` be the
resulting extra MTW minus comparison difference in percentage points.
Using only the displayed arm shares, each rounded to a tenth of a
percentage point, the conservative closed band for the adjusted gap is:

| Direction | Billed gap including display rounding | Strict reversal possible if | Strict reversal guaranteed if |
| --- | ---: | ---: | ---: |
| Port-outs (billed MTW lower) | [−0.60, −0.40] pp | `a > +0.40` pp | `a > +0.60` pp |
| Port-ins (billed MTW higher) | [+1.00, +1.20] pp | `a < −1.00` pp | `a < −1.20` pp |

For instance, added difference +0.60 pp for outbound gives [0, +0.20],
not a guaranteed strict reversal. A compatible numerator is not available
from this exhibit, and actual absorption can change a reporting stock
denominator. This is a **fixed-reference arithmetic sensitivity**, not an
estimate of real missing absorption, a confidence interval or a full
portability rate. It does not combine the rounded gap label with the
separately rounded means.

[Lean](../lean/BilledPortabilityBounds.lean) proves the display rounding
band and exact strict-sign rules on the scaled integer grid. The
[replay](../empirical/mtw_billed_portability/report.json) pins the table and
denominator source pages. For model validation, keep physical residence,
active portability billing, and funding transfer as separate observations.
No simulator worlds or parameters changed, and the benchmark says nothing
about a real or simulated political regime ranking.

```sh
python3 -m empirical.mtw_billed_portability.replay
python3 -m unittest discover -s empirical/tests -p test_mtw_billed_portability.py -v
```
