# Housing voucher lease-up and calendar overlap

The [HUD study](https://www.huduser.gov/portal/sites/default/files/pdf/Voucher-Success_Rates.pdf#page=16)
reports grouped time from Housing Choice Voucher search issuance to qualifying
lease-up for 194,788 searches initiated in 2019 in 1,379 quality-screened
public housing agencies. Exhibit 9 reports 31.9%, 44.9%, 61.0%, and 63.2%
by days 60, 90, 180, and 240. Exhibit 7 gives the exact 180-day count:
118,854. Some households can lease up where they already live; missing
issuance records can bias the denominator. This is a voucher-search
completion series, not a relocation series or a general admission rate.

## An overlap estimand, not an effect of closing offices

Consider a fixed **cohort-relative** unavailable window, e.g. search days
61–90 for each voucher holder. How many of the recorded baseline completions
could have fallen on those days? This is not a claim about a calendar-date
closure relative to staggered real issuance dates. The calculation does not
say whether an overlapping completion would be lost, rescheduled, shifted
earlier, or unaffected by a real interruption.

The [retained report](report.json) inverts the published rounded rates to
integer count intervals, treating a printed tenth of a percentage point as
nearest with half ties rounded up. It retains the exact count where reported.
Checkpoints split elapsed days into inclusive bins [0,60], [61,90],
[91,180], [181,240]. With no additional daily throughput caps, a fully
covered bin contributes all its completions; a disjoint bin contributes
none; a partly covered bin permits any split between its two kinds of days.
The resulting sum of selected bin counts is linear in the cumulative
checkpoints, whose admissible count intervals are disjoint in this cohort.
The extrema select endpoints according to coefficient signs and provide
explicit day-count schedules attaining both bounds. The witness schedules
are deliberately concentrated, not plausible forecasts. They also reproduce
the reported median of 60 days among searches completed within 240 days.
No profile is presumed for searches not completed by the last checkpoint.

| Unavailable elapsed days | Baseline completions overlapping those days | Share of starts |
| --- | ---: | ---: |
| 61–90 | 25,129–25,517 | 12.90–13.10% |
| 70–99 | 0–56,814 | 0–29.17% |
| 91–120 | 0–31,491 | 0–16.17% |
| 181–210 | 0–4,349 | 0–2.23% |
| 61–90 and 181–210 | 25,129–29,866 | 12.90–15.33% |

All first four windows are 30 days long. Days 61–90 line up with two
published checkpoints, whereas days 70–99 straddle two bins. The much wider
range is loss of identification, not evidence that a nine-day change would
improve or worsen a policy. A daily or finer-grained source, or defended
assumptions about daily capacity, would narrow it.

Reproduce with:
```sh
python -m empirical.voucher_completion.calendar
python -m empirical.voucher_completion.review
```

The independent reviewer checks decimal rounding across the full cohort's
integer counts, all cumulative-box corners, the ten witness schedules, and
their median. Tests also exhaustively enumerate a small daily-count model
over every closure mask. Lean checks the sharp cumulative-count difference
and the feasible mixed-bin split in [OpenEndpoints.lean](../../lean/OpenEndpoints.lean).
No Lean theorem claims this is an estimate of counterfactual effects.

This complements the [native bulletin timing assay](../../docs/NATIVE_OUTSIDE_SIGNAL.md#seven-window-bulletin-release-and-appointment-timing):
use it to bound an observed program-specific stage before stipulating its
calendar. It does not map model ticks to days, transport the timing to
ordinary migration, or identify willingness, queue priority, or entry
policy effects.

## Sensitivity to a daily completion ceiling

A second [retained report](throughput_report.json) asks what a **hypothetical**
uniform ceiling changes. Its unit is total completions across the national
cohort at a given elapsed search day. People start at different real dates,
so this is not a count of daily office workload or a capacity estimate.
The published points require at least one elapsed day with 1,018
completions: even the lowest admissible day-60 count (62,040) cannot fit on
61 dates at a cap of 1,017, and a full schedule fits at 1,018. The actual
peak could be higher; none of the tested ceilings is estimated.

| Hypothetical cap per elapsed day | Sharp baseline overlap on days 70–99 |
| --- | ---: |
| 1,018 (smallest compatible) | 16,103–30,540 (8.27–15.68%) |
| 1,250 | 13,879–36,767 (7.13–18.88%) |
| 1,500 | 11,629–39,017 (5.97–20.03%) |
| 2,500 | 2,629–48,017 (1.35–24.65%) |
| No effective cap | 0–56,814 (0–29.17%) |

For this window, 2,793 is the least cap compatible with **zero**
overlap, and 3,478 is the least compatible with the unconstrained
**maximum**. For example, only nine days of the 61–90 bin lie outside
the window, so accommodating even its smallest possible 25,129
completions there requires at least 2,793 per elapsed day. This is
a sensitivity statement, not evidence about an interruption's effect.

For a bin with `n` completions and total capacities `o` on open dates
and `s` on unavailable dates, the feasible overlap is
`[max(0,n-o), min(n,s)]` if `n <= o+s`. The exact integer path solver
allows the shared cumulative count in each checkpoint's rounding
interval and jointly optimizes across the adjacent bins. It retains
witness placements, checked to satisfy the ceiling, all checkpoints,
and the separately published median. Lean proves the per-bin split
(`capped_bin_overlap_iff`), not the full solver or a policy
interpretation. An independent check enumerates the adjacent count
choices for the HUD cohort, and a small exhaustive daily-count test
checks every closure mask at several ceilings.

```sh
python -m empirical.voucher_completion.throughput
python -m empirical.voucher_completion.throughput_review
```

For a separate 2018–2022 public agency workbook, see the
[one-year lease-up coverage benchmark](../../docs/VOUCHER_PHA_LEASEUP.md).
It does not combine its denominators with this 2019 HUD timing series.
