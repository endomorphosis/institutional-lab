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
