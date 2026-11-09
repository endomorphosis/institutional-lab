# Endpoint unemployment is not uninterrupted unemployment

`spell_diagnostic(matrix, initial_state, horizon)` separates remaining in the
initial E/U/N state without a departure from departing and being back at an
endpoint. Under the frozen first-order Markov model, uninterrupted probability
at step t is P[i,i]^t, first-exit mass at t is P[i,i]^(t-1)(1-P[i,i]), and
left-and-back-at-endpoint mass is (P^t)[i,i] minus P[i,i]^t. The last quantity is
not the probability of ever returning by t, since someone may return and leave
again before the endpoint.

The tool also reports restricted initial-spell periods and all expected periods
in that state, counting indices 0 through h-1. Both include the initial period
and exclude endpoint h; their difference is expected occupancy after reentry.
They are finite-window model expectations, not completed-spell duration estimates
or elapsed unemployment measurements. Absorbing states and zero horizons are
handled without infinite-duration divisions.

```
python -m empirical.v24.labor_spell_diagnostic --output /tmp/spells.json
python -m unittest discover -s tests -p test_labor_spell_diagnostic.py -v
```

All E/U/N initial states, all steps through 12, and the unchanged pooled 12/18/24-
month pre-origin fits are retained. With the 24-month fit and initial U, month-12
U membership is approximately 2.319268%, but uninterrupted U survival is only
0.011214%. The remaining 2.308054% consists of model paths that left U and are
back at month 12. Restricted initial U-spell occupancy is 1.881654 periods, versus
2.075293 expected U periods including reentry in the 12-period window.

These are model results from survey transition inputs, not observed spell data.
Repeated stationary rows impose geometric, duration-independent hazards. The
source contains no individual elapsed-duration, completed-spell or censoring
records to validate that assumption. Sampling people already in a state can be
length-biased and differs from observing new spell starts. Population entry/exit,
subgroup heterogeneity and changing transitions remain omitted. One step per
source month is an imposed clock, not an independently calibrated institutional
cadence. Window sensitivity is not a confidence interval.

Inputs retain exact normalized three-state rows, 32-bit source fractions and
horizons 0..12. Exhaustive short-path tests check first exits, returns and both
occupancy quantities; deterministic cycles, absorbing states, guards, report
reproduction and CLI protections are covered. This is tested Python, not a
Lean-checked theorem, causal regime comparison or society validation. Existing
defaults and unfavorable forecast benchmarks are unchanged.
