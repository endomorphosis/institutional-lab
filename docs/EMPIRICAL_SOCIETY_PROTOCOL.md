# Empirical society baseline: fixed assessment protocol

This development increment links measured demographic forcing to household and economic accounting. It does not establish a validated causal model of human institutions or conflict. The original integrated engine is not changed. The United States 2023/2024 target remains provisional.

## Prespecified comparisons

1. Project July 2024 onward using fixed 2024 demographic schedules. Compare no migration with the most recently observed Census Vintage 2024 net international migration total. Reuse beyond its observed period is a scenario assumption. Keep net domestic migration and the statistical residual distinct.
2. Retrospectively project July 2023 to July 2024 with fixed 2023 fertility/mortality and revised Vintage 2024 starting population. Compare (A) previous-period international migration persistence with (B) known target-period international migration forcing. Use the same declared age/source-sex allocation in both; do not estimate an age profile from gross moved-from-abroad statistics.
3. Report signed differences in births, deaths and final population against Census component estimates. These sources have different observation/denominator/calendar conventions, and the initial population vintage was revised using later information. Neither comparison is pristine holdout validation or a historical real-time forecast. Do not tune rate schedules or migration to close endpoint discrepancies.
4. Fit household marginal constraints separately from physical household reconstruction. Published ACS unit and person weights differ. Any effective 7+ occupancy obtained by forcing different tables to balance is an algebraic closure parameter, not an observed physical tail mean. Explicitly expose raw ACS population versus Census population, reweighting factors, reconstruction limitations and remaining discrepancies.
5. Fit a bounded lognormal income curve to published household-income bin proportions only. Keep median and Gini out of fitting; report their discrepancies as same-year cross-statistic checks, not independent future validation. Published survey estimates are not independent multinomial subjects; no confidence interval is inferred from synthetic sample size. Keep observed-bin forcing as the default.
6. If public ACS PUMS housing data are available, independently aggregate household-weighted persons, type, size and adjusted-income joint cells. Preserve disagreement with full-sample published ACS estimates. Do not conflate household weights, person weights, physical occupancy and population control totals.

## Required accounting checks

- Population: final = initial + births - deaths + actual net migration, retaining explicit statistical residuals only when separately applied.
- No-migration path preserves v0.20 behavior.
- Half-step migration timing and negative-flow feasibility are explicit; no clipping or silent age-profile normalization.
- Household resident mass plus group-quarters mass equals the chosen bridged population only under the declared closure.
- Economic household bin masses sum to the chosen household count; no fabricated size-income independence is presented as observation.
- Published margins of error are retained, not combined as independent errors without covariance information.

Tests establish numerical/provenance/accounting fidelity. Social behavior, institutional effects, conflict, reproduction biology, household formation/dissolution, migration choice and genetic effects remain unidentified. No governing regime is ranked empirically by these components.
