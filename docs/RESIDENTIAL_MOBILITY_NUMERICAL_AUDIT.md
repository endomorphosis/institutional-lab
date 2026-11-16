# Exact arithmetic audit of mobility calibration

Run `python -m empirical.residential_mobility.numerical_audit` from the repository root.
The workflow sums the 2022→2023 quadratic calibration terms as rational numbers,
then computes the exact constrained minimizer. The existing binary64 calibration
and all its outputs remain unchanged. The retained report is in
`validation/residential_mobility_numerical_audit/report.json`.

The existing state-weight differs from the exact optimum by approximately
1.3071e-17. Its exact excess objective is approximately 1.5641e-37. Thus rounding
of this fitted coefficient is negligible on the objective's observed scale;
this says nothing about model misspecification or sampling uncertainty.

The objective regret is calculated as
`(existing-optimal) * (a*(existing+optimal)-2*b)`, which remains valid for clipped
boundary solutions. Nonnegativity is checked in exact arithmetic. Decimal fields
are rounded to 50 significant digits for readable serialization; the computations
preceding display use exact fractions.

This is an executable numerical check, not a Lean theorem. It uses no 2024
outcomes and adds no prospective holdout or new empirical source. Source estimates
are still uncertain survey estimates; exact arithmetic does not make them exact
population truths, identify causal migration effects, or rank institutions.
