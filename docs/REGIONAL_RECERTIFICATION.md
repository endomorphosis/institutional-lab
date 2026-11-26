# Recertification can reverse a municipality's loss

The [fixed-share test](REGIONAL_TAX_BASE_EXIT.md) and
[contribution-floor test](REGIONAL_CONTRIBUTION_FLOOR.md) hold
distribution weights fixed. This test separates the immediate
change in eligible local base from a later change in the weights.

Under [Minnesota's distribution rule](https://www.revisor.mn.gov/statutes/cite/473F.07),
the full-member index is population times area-average fiscal capacity
divided by the municipality's fiscal capacity. The common numerator
cancels when computing exact relative shares before rounding.
[Fiscal capacity in that rule](https://www.revisor.mn.gov/statutes/cite/473F.02)
is broad adjusted market value per person, not the eligible commercial-
industrial base used to compute contributions. The index uses certified
prior data. The test does not cover partly included members.

## Matched synthetic cases

A starts with 3/8 of a 400-unit pool. The same internal move in
each case shifts 100 units of eligible base from A to B, all still
qualifying for sharing. The pool is unchanged and 60 units of
local retained base shift. A separate hypothetical revaluation
multiplies A's distribution index by `k` when certified; the
other indices stay at 1 and 4. This holds the pool and move
fixed by design and makes no claim that the move causes the shock.

| Certification scenario | A's pool share | A's allocated capacity change |
|:---|---:|---:|
| Old weights still in use | 3/8 | −60 |
| Index multiplier 35/19 | 21/40 | 0 |
| Index doubles | 6/11 | +90/11 (approximately +8.18) |

A's loss is `210 − 400 × 3k/(3k+5)`. Lean verifies the sign
cutoff at exactly `35/19`; the Python replay reconciles all three
members and shows combined tax capacity is unchanged. The gain
case is a redistribution, not creation of base. The two clocks
are conceptual cutoffs, not a prediction of the taxable date of
an actual move, nor a claim about tax revenue or policy choice.

## Auditor benchmark

The [preliminary payable-2026 administrative auditor Table VII,
Anoka County](https://www.lmc.org/wp-content/uploads/documents/Fiscal-Disparities-Pay-2026-Table-VII-for-Metro-Cities.pdf#page=2)
uses a total index of 3,560,230 and pooled tax capacity of
$622,016,844. The replay reproduces Andover, Hilltop and Columbia
Heights using the displayed precision. For Andover, the rounded
index is 34,028 and the ten-decimal ratio is 0.0095578095.
Multiplying that ratio by the pool and rounding to the nearest
dollar reproduces $5,945,119. Skipping the ratio rounding yields
$5,945,118. This is a check on staged arithmetic for these rows,
not a claim about every adjustment in the auditor workbook,
actual tax receipts, or a measured response to relocation.

For exit tests, distinguish the fiscal shock from the published
weight vintage. A comparison that reuses pre-move weights is
not generally valid after the distribution inputs are recertified.

Replay: `python -m empirical.regional_tax_base.recertification`.

To convert capacity to an apportioned levy, rather than treating it as
revenue, see [regional levy apportionment](REGIONAL_LEVY_APPORTIONMENT.md).
