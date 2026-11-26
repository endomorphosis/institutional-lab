# Bounding a levy increase on the same tax roll

Multnomah County reports that combined Portland local-option taxes imposed
in the county rose **$34.26 million** from FY 2025–26 to FY 2026–27. That
difference mixes the higher Parks rate with changes in the tax roll and
cannot isolate the rate effect. Holding the newer roll fixed, a
proportional-compression model bounds the increase in the **combined City
assessment** from the rate change at roughly **$3.61 million to $36.49
million**. The wide interval measures what a single aggregate cannot tell us,
not sampling error or a forecast interval.

## Published observations

These are row 130L from Multnomah County's
[2025–26](https://multco.us/file/2025-2026-summary-of-assessments-and-taxes/download#page=1)
and [2026–27](https://multco.us/file/2026-2027-summary-of-assessments-and-taxes/download#page=1)
summaries, p. 1. The row combines Parks and Children's levies only within
Multnomah County. Dollars imposed are neither cash collected nor fund receipts
after reimbursement. [Portland ordinance 192196](https://www.portland.gov/council/documents/ordinance/passed/192196)
sets FY 2026–27 rates of 1.4000 for Parks and 0.4026 for Children's per $1,000
of assessed value.

| Year | Combined rate per $1,000 | Extended before compression | Measure 5 loss | Imposed |
| --- | ---: | ---: | ---: | ---: |
| 2025–26 | 1.2026 | $103,663,068.34 | $28,306,362.14 | $75,356,706.20 |
| 2026–27 | 1.8026 | $158,896,203.56 | $49,277,532.46 | $109,618,671.10 |

## A bound rather than a point estimate

Freeze taxable coverage, assessed and Measure 5 values, senior claims and
non-City local options on the current roll. Before rounding, let one parcel's
rated base be `v`, headroom for all local options in this category be `h`,
and its non-City claims equal `r v` with `r ≥ 0`. Then City options at
combined rate `s` are imposed at `min(s v, h s / (s + r))`. This follows from
the same proportional reduction used in the
[parcel compression replay](OREGON_PARCEL_COMPRESSION.md), now allowing any
fixed rival claim total.

Write `a` for the old and `b` for the current rate, with `0 < a ≤ b`,
and `q = a/b`. Divide the parcel's old imposed amount by `q` to compare it
on the same gross basis as the new imposed amount `t`. The result is
`min(b v, k_i t)`, with `k_i = (b + r)/(a + r)`. The formula includes
uncompressed parcels: on those, `t = b v` and the old rate is also uncompressed.
Since `1 ≤ k_i ≤ (b + R)/(a + R) = k` for a known lower bound `R` on
rival rates, the old amount on this common basis is at least `t` and at
most both `b v` and `k t`. Summing over parcels gives:

- Old-rate imposed: `q T ≤ old ≤ q min(E, k T)`.
- Increase from the rate alone: `T - q min(E, k T) ≤ increase ≤ (1 - q) T`.

Here `E` is current extended and `T` current imposed. Our main interval
uses `R = 0`, requiring no confirmed positive floor. If every parcel actually
had rival claims at least 0.1460 per $1,000 of the same rated base, the model
would raise the lower bound to about $3.95 million. That condition is a
sensitivity example, not a verified claim about parcel coverage.

Both ends are attainable in a model population with freely allocated bases,
not necessarily on the actual Portland microdata. Uniform retention at
`T/E` when `E > 0` attains the largest old total. Putting all retained dollars
on fully paid parcels and the rest of the gross base on parcels with zero
headroom attains the smallest old total. They have identical observed current
combined totals. Combining weighted portions of both synthetic populations
can also attain intermediate values.

The replay uses published extended as a gross calibration. Multiplying the
published current assessed value by 1.8026 per $1,000 instead gives an extended
amount $31.526998 lower; we do not assign a cause to that difference. Using
that denominator instead raises the lower bound by about $21 and leaves the
upper bound unchanged. Neither computation models statutory rounding,
delinquency, transfers, or behavior. The bounds do not estimate the Parks
Fund's net receipts, the change in taxpayers' full bill across jurisdictions,
or a causal historical effect. Parcel-level rated base, local-option stacks and
headroom on one roll would allow a direct replay of the two rates.

[Lean](../lean/SameRollLevyBounds.lean) verifies the normalized aggregation
bounds and endpoint constructions in exact common units. It does not verify
assessor data or the statutory model. The
[exact replay](../empirical/regional_tax_base/same_roll_levy_bounds_report.json)
retains observed amounts, the model interval and synthetic populations as
separate entries. Regenerate with
`python -m empirical.regional_tax_base.same_roll_levy_bounds`.

A comparable same-roll measurement of one unchanged levy’s loss can narrow
or identify the rate effect. See [the recipient-loss identity](RECIPIENT_LOSS_ANCHOR.md)
for the evidence needed to use that observation and why a budget transfer
does not suffice.
