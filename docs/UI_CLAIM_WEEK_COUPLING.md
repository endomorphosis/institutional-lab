# Concurrent initial claims in Oregon and Washington

The [cash-reserve pooling fixture](POOLED_CLAIM_MOMENTS.md) shows why
independence can be misleading. This benchmark uses observed **application
counts**, not payments, to measure how an assumed joint law changes the load
above an illustrative shared weekly limit.

## Observation window

Freeze the U.S. Department of Labor's [ETA 539 CSV](https://oui.doleta.gov/unemploy/csv/ar539.csv)
for Oregon and Washington, containing 52 matched reporting weeks in each
of 2019 and 2020. The observation stores the raw CSV SHA-256. The
[data map](https://oui.doleta.gov/dmstree/handbooks/402/402_4/4024c6/4024c6.pdf#page=41)
and [reporting instructions](https://oui.doleta.gov/dmstree/handbooks/401/5th/hb401_5.pdf#page=37)
define the state UI initial-claims column (IC, c3), [excluding intrastate
transitional claims](https://oui.doleta.gov/dmstree/handbooks/401/5th/hb401_5.pdf#page=42).
The projection
uses the report week ending (`rptdate`), not the different reflected-week
date (`c2`), which is one week earlier in every selected row. Separate
federal, military and worksharing columns are not added. The reported
counts include agent-state interstate claims as defined by the handbook;
they are not a count of distinct residents, first payments or amounts paid.
Calendar-year membership here is defined by the date the reporting week
ends, not a proration of weeks that straddle dates.

The largest observed combined load in 2020 was **232,713**
initial claims in the week ending April 4. Summing the separate state
maxima would give **244,625**: Oregon peaked April 4 and Washington one
week earlier. That sum is not an observed week.

## Claims above a hypothetical weekly limit

For each year, hold both states' observed weekly distributions fixed.
Compute mean `max(0, OR + WA − limit)` from the actual date pairing, then
from all ordered cross-pairs within that year (independent empirical draws
from each margin). This second comparison deliberately removes calendar
alignment. There are no modeled applications carried between weeks, no
assumptions about actual staff capacity, and no policy fitted to these data.

| Year and illustrative limit | Observed pairing | Independent pairing | Lowest and highest re-pairing |
| --- | ---: | ---: | ---: |
| 2019, 15,000 | 179 | 53 | 5 to 230 |
| 2020, 30,000 | 29,360 | 27,556 | 24,166 to 29,604 |
| 2020, 60,000 | 20,285 | 16,196 | 13,428 to 20,395 |
| 2020, 100,000 | 13,041 | 8,306 | 6,601 to 13,135 |

Values are rounded claims above the limit per week; the replay stores exact
fractions. At 60,000, preserving observed alignment raises the modeled
excess by about 4,088 claims a week versus the independent baseline, and
10 of the 52 observed weeks exceed that limit. The effect of breaking
alignment depends on the specified limit. A re-pairing is not assumed
plausible in chronological order or within seasons.

For the permutation bounds, sort each state margin. Pairing the two lists
in the same order maximizes excess. Pairing in opposite order minimizes
it. The local swap comparing two lows/highs puts at least as much
excess on low/low plus high/high as on the two crossed pairs. Removing
inversions (or reversing the direction for the minimum) proves the
finite permutation claim, including when observations tie. Lean 4
checks the integer swap inequality and the partition into served and
excess under the assumed cap. Python verifies the finite solver against
exhaustive small examples. Lean does not verify the dataset or assert
this was a real constraint.

## Calibration boundary

For a regime comparison, preserve same-window arrivals when stress
testing administrative service. This retrospective two-state shock
contains crisis timing and seasonal variation, not a causal estimate of
dependence, an estimate of processing delays, or evidence favoring any
regime. It does not use [monthly checks issued](UI_PAYMENT_LEDGER.md)
or [federal borrowing](UI_TITLE_XII_ENDPOINT.md) as substitutes for
applications. No simulator defaults or world runs change.

Reproduce with `python -m empirical.ui_claim_week_coupling.replay`.
Regenerate the small observation from its raw vintage with
`python -m empirical.ui_claim_week_coupling.freeze PATH_TO_AR539_CSV`.

The [carryover queue check](UI_CLAIM_CARRYOVER_QUEUE.md) applies the
same dated arrivals to illustrative pooled and ring-fenced service.
