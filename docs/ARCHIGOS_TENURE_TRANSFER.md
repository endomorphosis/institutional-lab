# Do tenure-linked payoff bounds transfer to later spells?

The [tenure exposure benchmark](ARCHIGOS_TENURE_EXPOSURE.md) held
1950–74 first- and fifth-anniversary survival fixed and bounded
five discounted unit payments conditional on continued office. Its
intervals were sharp for those **training margins**, not forecasts
guaranteed to cover later cohorts. This audit checks the distinction.

Hold the previously frozen predictors, discount scenarios and illustrative
gain of 1.50 fixed. Use the pinned Archigos 4.1 dates to compute how many
of the five anniversaries each cohort's spells actually reached or
could have reached. A known exit on the anniversary excludes that
payment, while an incumbent observed still in office on that exact day
includes it. Unknown exit cause does not erase a dated endpoint.
Each incomplete spell permits a monotone continuation sequence, not
five independently selected status labels. Its lowest and highest
feasible number of anniversaries give sharp additive mean exposure
bounds when spells can be completed separately. No outcomes are used
to refit a forecast.

## At annual discount 0.95

| Entry stratum | Frozen training-based band | Resolved 1980–2009 mean | 2010–15 archive exposure bounds |
|---|---:|---:|---:|
| Irregular | [1.5274, 2.2237] | 1.9498 (106 spells) | [0.5795, 0.9542] (11 spells, 2 unresolved) |
| Regular | [1.6419, 2.6653] | 2.2505 (838 spells) | [1.4302, 2.8506] (185 spells, 95 unresolved) |

Both resolved means lie inside their training-derived bands at all
three discounts. But the irregular-entry 2010–15 bounds lie wholly
below the old band at **every** tested discount. At 0.95 the stipulated
gain of 1.50 implies strict restraint throughout the training-derived
band and strict extraction throughout the irregular archive interval,
even allowing both unresolved records their longest feasible duration.
This is a direct failure of transfer to that small historical cohort,
not an estimate of a current leader's behavior. Regular-entry
right-edge bounds overlap the old interval without being contained;
at 0.95 either strict sign is possible.

[Lean 4](../lean/ArchigosTenureExposure.lean) verifies the sign reversal
conditional on inequalities separating two value ranges. The archive
supplies dates and office statuses, **not payment observations** or
regime labels. Discount, gain, tenure-dependent forfeiture and common
payment amounts are assumptions. This is a descriptive check on
previously analyzed historical cohorts, not a new holdout, a sampling
interval or a causal claim. The tiny irregular-entry tail should not
be treated as a calibrated regime default. No new worlds ran.

```sh
python3 -m empirical.archigos_annual_clock.tenure_transfer /path/to/Archigos_4.1_stata14.dta
python3 -m unittest discover -s empirical/tests -p test_archigos_tenure_transfer.py -v
```

The [exact report](../empirical/archigos_annual_clock/tenure_transfer_report.json)
retains year-by-year count bounds and all prior/archival comparisons.
