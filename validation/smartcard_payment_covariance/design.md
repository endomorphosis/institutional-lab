# Development lock: the paired uncertainty of a recorded payment gap

Use Table 3 in the author-hosted February 2016 manuscript of
Muralidharan, Niehaus and Sukhtankar, PDF p34 / printed p33,
DOI for the published article 10.1257/aer.20141346. Use both panels
and all six printed columns, including treatment point estimates,
clustered SEs, control means and case counts. Do not mix the
weekly household NREGS and monthly beneficiary SSP outcomes.
The development lock follows inspection of the printed table, before
running the rounding-bound calculation.

Under one common linear estimator, matched rows/weights/design,
and the same cluster-variance convention, official amount O minus
survey-reported receipt R has coefficient beta_O−beta_R. Its
estimated variance allows implied covariance
(s_O²+s_R²−s_gap²)/2. Apply this conditional bridge to the odd
columns (1,3,5) only: equal printed counts and common specified
controls are compatible with common design, but do not prove
raw-row/weight/cluster identity. Reject (2,4,6) for the bridge
because these columns control for the baseline mean of their
respective dependent variable, so common design is not assured
even with identical counts. Do not reconcile coefficients by
silently substituting across columns.

Treat each displayed cell as rounded to its shown decimal place;
retain the exact central calculation and closed half-unit ranges.
For the odd triples check whether rounded coefficient intervals
allow O−R=gap. For the SE triples report exact possible correlation
bounds based on the displayed rounding boxes and PSD. Establish
monotonicity on each printed box before taking corners:
when a'≥a>0, the sign of rho(a',b,d)−rho(a,b,d) is that of
(a'−a)(a'a−b²+d²); use endpoint lower bounds, then repeat for b.
The rho formula decreases as positive gap SE d increases.
If a monotonicity check fails, do not claim a sharp rectangle bound.
These are conditional rounding bounds, not statistical confidence
intervals. Report the squared gap SE implied by independence for
comparison, without declaring or recalculating p-values.

Keep the funded amount, reported receipt, estimated gap, case
composition and inferential covariance distinct. The official and
survey records measure different processes; discrepancies, especially
the negative control-group NREGS gap, are not directly measured
diversion. No microdata, fitted regime values, mechanism effect,
new world or simulator default. Independent primary table replay,
exact rational receipts, small rejection tests and scoped Lean
variance/sign facts. No proof of the regression, raw data linkage,
or end-to-end equivalence.
