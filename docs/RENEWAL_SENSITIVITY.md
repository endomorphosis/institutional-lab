# Which age schedules drive the renewal rate?

This diagnostic adds local age-specific sensitivities to the
[fixed-period female replacement model](DEMOGRAPHIC_REPLACEMENT.md). It uses the
same existing2024 table and frozen fitted fertility schedules, with48 numerical
cells per year. It does not refit parameters, change default forcing, or evaluate
new target-year outcomes.

Run `python3 -m empirical.v20.renewal_sensitivity` to reproduce
`validation/renewal_sensitivity/report.json`. The report retains all8 fertility
bins and50 female mortality years for both schedules, not only high-sensitivity
ages. Source-manifest and frozen-fit hashes accompany the output.

## Derivatives and units

At the model's renewal root r, the discounted daughter-production density is

    K(a) = exp(-r*a) * l(a) * f * m(a), with integral K(a) da = 1.
    G = integral a*K(a) da.

G is the mean maternal age under this **discounted renewal kernel**, not the
observed mean age of mothers or a cohort estimate. Implicit differentiation of
the renewal equation gives:

    dr/d(log fertility multiplier in bin B) = integral_B K(a) da / G
    dr/d(additive hazard in year j) = -integral K(a)*t_j(a) da / G

Here t_j(a)=min(1,max(0,a-j)) is elapsed survival exposure to age year[j,j+1).
Changing mortality at age j affects every subsequent reproductive age; it must
not be treated as a local fertility-bin adjustment. Since annual hazard is
h_j=-log(1-q_j), dr/dq_j = (dr/dh_j)/(1-q_j). These are partial derivatives holding
other schedules and the female newborn share fixed.

A fertility-bin direction multiplies its existing cells, including fitted curve
cells within that bin. It is not a derivative with respect to a fitted curve's
log-scale/linear/quadratic parameters. A uniform fertility multiplier applies to
all bins, including empirical edges.

The implementation integrates exponential kernel mass and first age moments
within cells. The fitted fertility curve is still cell-midpoint approximated,
exactly as in the earlier renewal calculation. Normalizing the floating kernel
mass cancels in derivative ratios; the raw mass is retained for auditing.

## Retained results

| Quantity | Empirical table | Fitted interior |
|---|---:|---:|
| Discounted mean maternal age G, years |30.353221|30.362774|
| dr/d uniform log fertility |0.03294543|0.03293507|
| dr/d log fertility at ages30..34 |0.00983577|0.00966849|
| dr/d additive age30 hazard |-0.01635224|-0.01615924|

The ages30..34 bin has the largest fertility derivative in both retained
schedules. For the table, a1% multiplicative increase in all fertility bins gives
a first-order change about0.000328 per year, using log(1.01)/G. This is a local
model calculation, not a predicted behavioral response or finite-policy effect.
Age-year hazards below10 all have the same derivative, about-0.03294543 for the
table, because every modeled reproductive event must survive those entire years.
That equality does not mean equal empirical mortality levels or equal feasible
scope for improvement.

## Internal identities and checks

Fertility shares sum to1 and fertility derivatives sum to1/G. Since the first50
age years partition reproductive survival exposure, sum_j t_j(a)=a on the
support, so mortality hazard derivatives sum to-1. Adding the same hazard to
every age simply shifts the renewal rate by its negative. These identities
check units and age indexing; they are not formal pipeline proofs.

Tests check all8 table fertility derivatives and50 mortality hazard derivatives
against central differences, all8 fitted-bin directions separately, stable
conditional means, the sum identities, zero-fertility rejection and retained
report reproduction. Independent review reconstructs the derivatives separately.

## Interpretation boundaries

The root remains a stationary no-migration female renewal quantity, not actual
population growth. Source rounding, period/cohort distinctions, the45+ numerator
proxy, population momentum and absence of institutional mechanisms retain the
earlier diagnostic's limitations. Fertility and mortality derivatives have
*different perturbation units*; their raw magnitudes cannot rank interventions.
No costs, feasible changes, uncertainty intervals, causal mechanisms, welfare
criterion, genetic fitness or ESS are identified here.
