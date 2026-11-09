# Calendar-phase checks for overlapping forecast scores

`python -m empirical.v24.nonoverlap_rate_diagnostic --output /tmp/panels.json`
re-scores the unchanged rolling share forecasts and stock-derived labor rates.
For horizon h, every origin is assigned to `(12*year + month - 1) modulo h`.
All phases are retained, including empty panels. Within a phase the monthly
forecast intervals `(origin, target]` do not overlap. Shared training data,
boundary observations and macroeconomic shocks still preclude treating these
as independent observations. No significance tests, confidence intervals or
effective-sample-size estimates are supplied.

For each rate and non-persistence model, the report gives the exact mean of
`absolute model error - absolute persistence error`, plus endpoint wins/ties/
losses. Negative favors the model. Scoring is paired on the same origins for
which observed, model and persistence rates are all defined. Undefined
unemployment rates are explicitly unscored, not replaced by zero. Empty panels
have null means. All three rates and all calendar phases are retained; no
favorable phase is selected and unequal-sized phase means are not averaged.

The retained inspected development sample has 24 origins at one month;
three panels of 7, 7 and 8 at three months; six panels of 3–4 at six months;
and twelve panels of 1–2 at twelve months. This makes the limited temporal
coverage visible rather than presenting overlapping endpoints as replication.
At six months, share-trend unemployment-rate error minus persistence ranges
from -0.085315 to +0.058333 percentage points across phases: four phases favor
trend and two favor persistence. Its pooled improvement does not imply a
uniform advantage across starting months. These tiny panels are descriptive,
not evidence of stable seasonal effects or out-of-sample superiority.

The retained source hashes are verified, not externally authenticated. Targets
are ratios of revised-vintage seasonally adjusted stocks, not new headline-rate
observations. Prior development inspection, population scope restrictions and
closed-core modeling limitations remain. This is a Python diagnostic, not a
Lean theorem, causal institutional comparison or validation of a society model.

Tests independently reconstruct all panel scores, verify coverage, calendar
spacing, permutation invariance, undefined/empty cases, duplicate and invalid
months, report reproduction and CLI output protection.
