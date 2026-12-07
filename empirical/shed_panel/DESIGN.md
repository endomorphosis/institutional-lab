# A prior SHED response vs reported family help one year later

Freeze after checking official source schema and instruments but before
joining respondents or inspecting outcome counts. SHED 2025 panel_weight
documents the 2024–2025 recontact cohort; the 2024 panel weights instead
refer to 2023–2024. Link only published shedid in memory, require uniqueness
and exact agreement between linked IDs and respondents with 2025 positive
panel_weight. Use its four-decimal units for point estimates. Do not emit
IDs, rows, individual weights, or cross-tabs with geography, demography,
or individual imputation changes.

Compare 2024 and 2025 EF3_e (would borrow from a friend or family member
for a hypothetical $400 emergency) with 2025 EF8_g (borrowed or received
money from friends or family during recent bill difficulty). EF8_g was not
in the checked 2024 public release. The primary denominator requires the
target's 2025 routing (EF5C no, or EF5D yes when EF5C yes). Do not code a
structural skip as non-help. Compare both predictors against the same
respondents, outcome and weights. Report selected shares, actual-help
share, actual given selected/not selected, and share of actual help
captured. Include full-panel 2024→2025 hypothetical response stability.
Use released values; compare unweighted point estimates on the same
panel. Exclude cases with positive imputation flags on either EF3_e,
EF5C/EF5D or EF8_g for an ordinal sensitivity (do not publish small
excluded intersections or exact weighted masses). Administrative missing
flags for structural skips are not imputations.

Release only rounded basis-point descriptive rates and broad denominators.
Require at least 20 unweighted cases in every cell supporting a reported
two-by-two statistic, including private complete-case sensitivity. If
that bar fails, suppress the associated statistics. Do not publish a
joint linked cube or exact income/wealth. No standard errors or causal
identification. The lagged question is temporally prior, while the
contemporaneous question can follow the event; reported loans and gifts
are combined. This audits report persistence and association, not move
exit, household donor balance, spendable receipts, or actual borrowing
options at a deadline. No default calibration or regime weights change.

Pre-outcome structural correction: exact equality of ID-match and
weight-eligible sets failed. The published positive panel-weight cohort
must be contained in the ID join and is the analysis universe. Exclude
ID-only matches without positive weights, without counting or describing
their outcomes in public artifacts. Abort on any positive-weight row
without a prior match. Keep the unweighted sensitivity on that same
weight-eligible cohort. No outcomes were inspected before this correction.
