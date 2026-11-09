# Observed core flows versus stock-only possibilities

The stock-margin feasibility diagnostics are not empirical estimates of
transitions. This companion accounts for the retained nine-cell CPS E/U/N
core-flow table itself. For each of the same 24 one-month endpoints, it divides
the target month's cells by their own total, derives origin/destination margins
from that joint table, and sums its six off-diagonal cells. It checks the result
against sharp bounds computed from **those core margins**, not unrelated stock
margins. Reported empirical values remain rounded, adjusted survey estimates.

```
python -m empirical.v24.observed_core_turnover --output /tmp/core-turnover.json
python -m unittest discover -s tests -p test_observed_core_turnover.py -v
```

In the retained January 2023–December 2024 tables, observed core endpoint-label
change shares range from 5.604493% to 6.002433%. January 2023 is 5.970296%.
These observations supply information absent from state stocks alone. A good
persistence stock forecast does not imply individuals stayed in the same state;
this diagnostic does not reject persistence as a forecasting benchmark.

None of these 24 core-margin pairs exactly equals the corresponding pair of
separately normalized stocks. For January 2023, origin and destination margin
TV discrepancies are approximately 0.044885 and 0.046192 percentage points.
The report explicitly retains both discrepancies and a mathematical margin-
equality flag. Stock-only bounds are contextual, not used to claim observed
core flows are feasible/infeasible when the populations differ. Equality, if
present in another input, would not establish survey or causal validity.

Core totals exclude external-universe flows. Open-population changes and survey
adjustment discrepancies are not corrected by normalization. These changes are
between E/U/N endpoint labels, not job/employer changes, within-month moves,
migration or institutional exits. Hash verification establishes retained byte
integrity, not external source authentication or measurement accuracy. No new
sources, forecasts, default mechanisms, holdout evidence, Lean proofs or causal
institutional conclusions are introduced; society validation remains false.

Tests use the raw CSV directly to reconstruct all joints, changes, bounds and
margin discrepancies, plus synthetic zero/all-change/zero-origin cases, input
guards, retained-report reproduction and CLI protection.
