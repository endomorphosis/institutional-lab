# Paired destination scores with suppressed routes

A target can be nearly complete nationally and still leave a close
destination-score comparison undecided. The [2024 ACS benchmark][data]
has **0.393%** of total interstate mover mass in suppressed cells under
the frozen point margins. The unweighted mean across origins is
**1.299%**, and Wyoming's share is **8.164%** (1,653 of 20,247).
For destinations the equal-geography mean is **0.927%** and the largest
share is **5.014%** for New Hampshire. These are coverage diagnostics,
not survey confidence intervals.

## Scoring contract

Supply two full off-diagonal conditional forecasts, one row per origin,
represented by nonnegative integer numerators with a shared positive
scale `s`. Every row sums to `s`. The forecasts cannot change as cells
are completed. The reported gap is *pooled mean Brier(A) minus Brier(B)*,
with negative favoring A. The Brier loss is the sum over destinations
of squared probability error against a one-hot actual destination,
averaged over all interstate mover mass, not over origins equally.

For realized destination `j` from origin `i`, the scaled one-hot gap
is the difference of squared row norms plus `2s(b_ij − a_ij)`. Thus
origin totals fix the norm contribution; published routes, including
numeric zeros, fix their part of the linear term. The unknown part
is a signed linear cost over the sparse suppression support. The
assay minimizes and maximizes it subject to all row and column residual
margins, using integral augmenting paths. It verifies both endpoint
solutions' exact balance and absence of improving residual cycles.
Only aggregate score bounds are reported, not filled Census cells.

For a deliberately constructed illustration, both forecasts start
uniform (2% each of 50 destinations). Only Wyoming differs: A moves
two percentage points from Indiana to Georgia, B does the reverse.
Both cells are suppressed. The [exact result][report] spans
**−0.000003543 to +0.000006471** in pooled Brier units. Either ordering is
compatible with the same published table. An independent linear
program over the same mask attained both bounds, and its integer
solutions were checked against the exact margins. The example was
chosen to illustrate ambiguity, not fitted, held out, or used to
recommend either forecast. The [2023-to-2024 transfer](ACS_BILATERAL_TRANSFER.md)
applies the same scoring contract to historical forecasts.

## Interpretation

- **Empirical:** Coverage figures use the reconciled 2024 point-estimate
  benchmark. The interval conditions on the published counts and
  margins as exact constraints. It neither combines margins of error
  nor quantifies survey, model, or cross-year uncertainty. Using only
  published routes after renormalization changes the target distribution:
  in a row with positive published mass its total-variation distance
  from every compatible full target equals that row's suppressed share.
  This is a different target, not the Brier score bounded here.
- **Formal:** Lean verifies the common-scale, arbitrary-dimension
  one-hot contrast (the nonrealized coordinates enter through the sum
  of their squares), and preservation of an objective interval by
  the positive affine map. Lean does not verify the Python optimizer
  or Census assumptions.
- **Simulation:** This is a scoring tool and a synthetic forecast
  example evaluated against empirical constraints. No simulation rule
  or regime ranking changed. Applying it to the simulator requires a
  matched endpoint observation frame.

```sh
python -m validation.acs_bilateral_brier.assay
```

[data]: ACS_BILATERAL_2024.md
[report]: ../validation/acs_bilateral_brier/report.json
