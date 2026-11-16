# Calibration objective weighting sensitivity

This opt-in audit fits the same state/national mixture against the same 2022→2023
transition under three alternative loss weights: estimated population mass,
equal state/DC mass with population-weighted ages within each state, and equal
state-age-cell mass. It uses exact Fraction normal equations and clips each
coefficient to [0,1]. A zero-curvature tie uses the existing national-profile
convention. Nothing changes the default published coefficient or simulations.

Run `python -m empirical.residential_mobility.weighting_audit` to reproduce
`validation/residential_mobility_weighting/report.json`. This depends on the
recovered `numerical_audit.py` exact minimizer and decimal display helper.

The state weights are 0.891051 (population), 0.799748 (equal state), and 0.821815
(equal state-age cell). The report cross-scores all three fitted coefficients
under all three calibration objectives and retains exact-computed nonnegative
regrets relative to each objective's own optimum. Values are displayed with 50
decimal digits; this is arithmetic precision, not measurement accuracy.

The choice of whose loss counts more materially changes the fitted blend.
None of these weightings establishes fairness, political legitimacy, regime
superiority or a recommended objective. Equal age-bin weighting is not equal
weight per age-year because the source bins have unequal widths. Survey counts
are estimated population masses, not independent observations or sample sizes.
National training includes every state. This is not a geographic holdout,
confidence interval, empirical uncertainty estimate or independent forecast.
No 2024 observations are loaded; this is a calibration-only sensitivity audit.
No new Lean theorem is claimed. Existing source integrity checks apply before
fitting. Original sources and snapshots are unchanged.
