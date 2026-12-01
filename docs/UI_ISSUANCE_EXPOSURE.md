# How much of the issuance delay falls beyond a bridge window?

The [first-payment lapse benchmark](UI_ISSUED_PAYMENT_LAPSE.md)
bounds how many issued payments crossed particular deadlines. The
frequency of crossing does not measure how far past the deadline a
payment was issued. A fixed window can capture this distinction
without estimating any delay beyond its end, even with an open last bin.

## Population and clock

Use the SHA-256-pinned offline state-year histograms from the earlier
ETA 9050 extraction (50 states and DC, 2019, 2020, 2024, 2025). The
[DOL handbook](https://oui.doleta.gov/dmstree/handbooks/401/5th/hb401_5.pdf)
starts the clock at the end of the first compensable week and stops it
at first issuance, including offsets or intercepts. This is not
unemployment onset, filing, or receipt of spendable money. Group events
by issue year and state UI class (intrastate and interstate, excluding
Workshare), not by household or job-loss cohort. The later contrast
could reflect reporting, case mix, program changes, or who gets paid.
Never-issued payments and nonclaimants are outside the denominator;
the interstate class is not an indicator of migration.

## Exact bounds

For a realized delay `T`, the event contributes
`max(0, min(T,end) − start)` elapsed pre-issuance days in
`[start,end)`. Each bin's least and greatest delay attains its endpoints
because this function is nondecreasing. For an open bin the upper
contribution is the window length, attained at a delay at or beyond the
end. The first category uses the earlier benchmark's 0–7 day support.
The `>70` bin contributes exactly 40 days to `[30,70)`; it contributes
1–20 days to `[70,90)`, not a guessed average open-bin delay.
All segments share the same delay clock. Adjacent segments add within
each event, so the 14–30 day exposure is the exact paired reduction in
exposure from extending a hypothetical bridge from day 14 through
day 30, for any common endpoint at or beyond 30. Independently
subtracting worst-case values for the two bridge settings would lose
that information. No actual bridge use, coverage, amount, borrowing,
expiry or change in issuance is assumed.

Average over the reported events or average state-level intervals with
the common 2019 geographic weights from the earlier benchmark
(both classes' payment volumes combined). Cross-year and cross-class
differences subtract opposite endpoints of the contributing intervals.
These bounds concern compatible allocations within published bins,
not sampling variability, and do not fix changes within a state.

## Empirical result: what the longer delays show

Mean pre-issuance delay-days per issued payment in **days 30 to 70**,
using observed weights:

| Issue year | Intrastate | Interstate |
| --- | ---: | ---: |
| 2019 | 0.83–1.08 | 1.05–1.35 |
| 2020 | 3.90–4.65 | 5.31–6.13 |
| 2024 | 2.75–3.25 | 3.50–4.10 |
| 2025 | 2.43–2.88 | 2.99–3.55 |

The 2025-minus-2019 increase is **1.35–2.05 days** intrastate and
**1.64–2.49 days** interstate; both stay positive with common 2019
state weights. In 2025, the interstate-minus-intrastate contrast
is **0.12–1.12 days** in this window (0.20–1.24 with fixed weights).
The earlier after-day-30 share did not identify a class ordering.
Neither does the larger **days 0–70** mean window, whose 2025
class difference can have either sign. Thus the identified ordering
is about later-window exposure, not a ranking of overall mean
delays. In 2025 the observed event-frame reduction from extending
an illustrative 14-day bridge to 30 days is 2.33–3.20 issuance-clock
days per intrastate payment and 2.79–3.68 per interstate payment.

[Lean 4](../lean/IssuanceExposureWindow.lean) proves monotonicity,
partition of adjacent windows on a common event clock, endpoint
bounds for nonnegative bin mass, and late-bin saturation. These
formal results do not validate the empirical inputs or establish
that days without issuance were days without cash. The projection
gives separate observational targets for payment-delay severity, not
a household liquidity calibration, treatment effect, regime ranking
or result from a new society simulation.

```sh
python -m empirical.ui_issuance_exposure.assay
python -m unittest discover -s empirical/tests -p test_ui_issuance_exposure.py -v
```
