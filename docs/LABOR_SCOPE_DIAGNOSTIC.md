# Ex-post total-mass and composition diagnostic

The separate `empirical.v22.scope_diagnostic` runner diagnoses the **unchanged**
rolling-origin closed labor forecasts. It does not alter models, reports or
defaults, and does not turn observed future population totals into forecast
inputs. This is already-inspected development analysis, not new validation.

## Declared additive accounting convention

For positive forecast and observed total masses Ptotal and Ototal, let forecast
stock vector be P and observed vector O. Define forecast shares `w=P/Ptotal` and
ex-post total-matched stocks `M=w*Ototal`. Then, componentwise:

```
P - O = (M - O) + w*(Ptotal - Ototal)
raw signed error = composition signed error + allocated total mismatch
```

Shares are computed **before** scaling to avoid overflowing the product of two
large masses. Zero totals are rejected rather than given arbitrary shares.
`decompose_endpoint` validates finite nonnegative three-state stocks, returns
all components and numerical identity residuals, and does not mutate inputs.
Composition errors sum to zero; the total component sums to total mismatch.
**Signed vectors add; their MAEs do not generally add** because errors cancel.
These are not additive percentages of forecasting error.

Allocating total mismatch by forecast shares is an explicit accounting convention,
not causal attribution. The composition discrepancy is not a pure core-transition
error: state-specific external scope changes also affect observed composition.
Matched stocks use an observed future total and are **ex-post diagnostics, never
forecasts**. No adjusted accuracy claim replaces the original raw scores.

## Observed external-scope reconciliation

For every source month, existing `source_accounting` defines:

```
origin residual = core row sum + scope out - previous stock
destination residual = core column sum + scope in - current stock
observed total change = net scope + sum(origin residual - destination residual)
```

The diagnostic sums signed scope inflows minus outflows and the published
reconciliation residuals across each origin-to-target interval, preserving monthly
ledgers and the cumulative identity. `reconcile_scope_path` requires consecutive
months and validates source stocks/flows. It does not fit away rounding/revision
residuals or change source observations. For a closed forecast:

```
forecast total - observed total
  = forecast numerical drift - cumulative net scope - cumulative reconciliation
```

This identity separates the arithmetic omitted-total discrepancy from forecast
numerical drift. Scope includes population controls and survey-universe changes;
it is **not identified migration, mortality, aging or a causal scope effect**.
Negative scope adjustments are allowed under the existing source contract.

## Results and comparators

Each 1/3/6/12-month horizon retains all original origins (24/22/19/13), endpoint
predictions, observations, signed decompositions and equal-origin/state MAEs.
The same 13-origin common subset is also reported. All four methods and persistence
comparators remain visible; no heterogeneous-horizon headline is pooled.

| Horizon | Raw adaptive MAE | Raw persistence | Composition adaptive | Composition persistence |
|---|---:|---:|---:|---:|
| 1 | 244.183 | 221.972 | 238.636 | 213.374 |
| 3 | 404.495 | 313.106 | 421.485 | 294.220 |
| 6 | 602.357 | 392.860 | 579.508 | 371.952 |
| 12 | 934.163 | 621.026 | 1001.113 | 509.998 |

Units are thousand persons/state-endpoint. Adaptive loses to persistence on both
raw and composition diagnostics at every full-sample horizon. Total-component MAE
is analytically the absolute total mismatch divided by three for each endpoint,
so it is the same across conserving closed methods up to floating-point drift.
No comparative skill flag is attached to that component. Numerical drift and
per-state total allocations remain in the report, not rounded away to manufacture
a performance difference.

```sh
python -m empirical.v22.scope_diagnostic --output runs/labor-scope-diagnostic.json
python -m unittest tests.test_empirical_labor_scope_diagnostic -v
```

The retained report is `validation/empirical_labor_scope_diagnostic/development.json`.
The CLI verifies source hashes and regenerated CSV, records source provenance,
refuses overwrites and input-tree output, and hashes the canonical upstream
rolling-origin result rather than duplicating all fit records. Future perturbation
tests confirm that ex-post diagnostics can change while forecasts from earlier
origins remain unchanged.

Revised-vintage seasonal factors may incorporate later information. Overlapping
windows are dependent. No IID confidence intervals, causal interpretation,
prospective validation, regime robustness or whole-society validity is claimed.
