# Parcel tax limits can hide a funding shortfall

[The preceding levy-ceiling model](LEVY_CEILING_EXIT.md) applies a hypothetical
rate limit to one jurisdiction's aggregate base. Oregon supplies a different
mechanism: the cap is applied to **each parcel**. Under
[ORS 310.150(3), (5)–(6)](https://www.oregonlegislature.gov/bills_laws/ors/ors310.html),
other-government taxes are capped at $10 per $1,000 of real market value.
Local options in the category are reduced proportionately first. If the
remaining claims still exceed the category limit, they are reduced in the
second tier. Spare room on one parcel cannot cover a different parcel.

## Controlled comparison

Each synthetic parcel has $100,000 assessed value, $1,450 in non-option claims
in the same category, a hypothetical Parks option rising from $80 to $140,
and a fixed Children's option of $40. Hold the existing stack fixed. Vary only
how the same $322,000 of aggregate real market value is split between parcels.
If the Children's option loses revenue due to the increase, Parks reimburses
that incremental loss in full in this model.

| Market values | Option headroom per parcel | Combined option tax before → after | Added net Parks funding | Gap against a $70 target |
| --- | --- | --- | --- | --- |
| $161,000 + $161,000 | $160 + $160 | $240 → $320 | $80 | $0 |
| $157,000 + $165,000 | $120 + $200 | $240 → $300 | $60 | $10 |

The lower-value parcel in the uneven pair already fills its headroom at
baseline. Its Children's levy loses $40/3 after the increase, and the Parks
gain on that parcel disappears on reimbursement. In the balanced pair,
the combined reimbursement is $80/9. Pooling headroom before clipping would
incorrectly report an $80 net increment in both cases. Lean checks the
two-parcel aggregation bound and proves that full reimbursement leaves
only the change in combined option tax; where both periods fully use the
same parcel headroom the net increment is zero. Python checks the simplified
proportional allocation using exact fractions.

## Portland connection and limits

[Portland Resolution 37710](https://www.portland.gov/council/documents/resolution/adopted/37710)
directs an annual Parks-to-Children's Investment Fund appropriation for
compression caused by the Parks levy, contingent on passage. Separately,
[Portland Parks' FY 2024–25 annual report](https://www.portland.gov/parks/2024-25-parks-levy-annual-report)
reports an actual $454,638 payment for that purpose under the prior levy.
That number documents a cross-fund transfer, not a calibration of the
two synthetic parcels or proof that each parcel is separately reimbursed.

Values, claims, and target above are illustrative. This is not a bill
calculator. It omits other categories, overlapping additional options,
urban renewal, exemptions, round-off and collection timing; the second
tier is represented as one aggregate claim. For competition-and-exit
experiments, the comparison identifies a missing variable: even if
aggregate values and existing taxes are known, the parcel distribution
can determine which replacement revenue is available. It does not
estimate a relocation response or any leader's incentives.

Replay: `python -m empirical.regional_tax_base.oregon_parcel_compression`.

When only total headroom is known, see the [sharp parcel headroom
bounds](PARCEL_HEADROOM_BOUNDS.md) for what can still be inferred.

When more than two funds compete on the same parcel, see
[selective reimbursement](PARCEL_SELECTIVE_REIMBURSEMENT.md) for how the
initiating fund can gain without any increase in combined local-option tax.

For a direct comparison with the published FY 2026–27 assessment totals, see
[the same-roll levy bounds](SAME_ROLL_LEVY_BOUNDS.md). The historical change
in taxes imposed is not the effect of changing only the rate.
