# v22 labor-flow protocol (fixed before downloading numerical observations)

Training: January 2022 through December 2023. Retrospective evaluation:
January through December 2024, with December 2021 onward retained for lagged
stocks/flow references. United States, total sexes, civilian noninstitutional
population age 16+, monthly seasonally adjusted BLS CPS research gross flows,
thousands of people. Current revised vintage; not a real-time forecast test.

Fit one constant three-state E/U/N transition matrix by pooling training core
flows and normalizing each origin row. Denominator is the sum of the three core
outflows, conditional on remaining within the represented survey universe;
not the entire prior stock. This is descriptive estimated mass, not independent
person-level trials. No likelihood confidence intervals are inferred.

Evaluate without retuning:
- Core-flow predictions conditional on observed origin core exposures, versus
  last-month transition probabilities using the same exposures. Report all nine
  cell MAE, state-row probability errors and signed errors, with every month.
  Outcome-period exposures make this a conditional retrospective flow check.
- One-step stock predictions from observed prior stocks, with zero external
  scope flows, versus unchanged prior stocks. These deliberately closed-system
  forecasts omit universe change; report errors rather than concealing it.
- Separately show scope-conditioned stock reconstructions with observed current
  other inflows/outflows; compare with identity transitions under identical
  scope forcing. This is NOT a forecast. Other flows include population-control
  adjustments and cannot be treated as deaths, migration or behavioral hazards.
- Show source core/scope accounting discrepancies against preceding/current
  stocks; retain rounding and revisions without fitting them away.

No coupling to ACS households, income, demographic ages, or the existing society
runtime is implied. No wage, institutional, causal regime or individual-history
mechanism is identified. Training choice is development design, not preregistration.
