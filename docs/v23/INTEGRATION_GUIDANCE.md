# v23 integration/release guidance

This file is guidance, not a claim that proposed checks have passed.

## Minimum accurate release statement

v23 adds a standalone SHED savings-capacity envelope, an explicitly assumption-dependent exit-incentive assay, and conditional Lean proofs. It does not calibrate whole societies, identify a regime's causal effect, upgrade native governance training, or establish political superiority. Keep the favorable and unfavorable conditional scenarios together. Describe the empirical source as adult emergency savings capacity, not measured household moving cost or actual exit probability.

## Merge/verification gates

1. Retain all old source/protocol hashes and negative results, especially v22 constant-labor versus baseline failures. Do not rewrite them as successes.
2. Check new raw source hash, exact Table 22 category labels/percentages, offline regeneration, rounding-compatible mass bounds and missing-data failure behavior.
3. Check scenario input/assumption manifest separately from the empirical source manifest. Moving cost, willingness, utility, net owner contribution and destination slots must never receive an `observed` label.
4. Verify jointly allocated shared slots, baseline/deviation coupling, incremental rather than gross exits, net contribution accounting, and exact owner-payoff interval sign/tie classifications. After dropping willingness/response assumptions, affordability must not produce a positive lower bound on actual exit; the diagnostic still retains other structural assumptions.
5. Compile actual Lean additions with the repository's pinned toolchain; audit for unapproved axioms/placeholders and report verified theorem names. Python scenario results and Lean abstract theorems need an explicit mapping; co-location is not a proof that one verifies the other.
6. Run affected offline tests, historical integrity checks, full Python suite and existing native/Lean regressions as appropriate. Record command, toolchain, revision, exit code and resulting artifact hash. Do not infer a full pass from targeted tests.
7. In README/version/release summaries, link `docs/v23/EXIT_DISCIPLINE_PROTOCOL.md`, retained evidence, scenario outputs and exact reproduction commands only once those paths exist and commands have succeeded. Root/version edits are intentionally left to the integrating agent.

## Follow-on priorities

Close the empirical–behavioral gap before increasing agent count or claiming fidelity: observe attempted and completed moves, household finance, destination admission, and causal response to adverse treatment. Transport adult savings to household moves only with a defensible linking model. Separately construct net owner cash-flow accounts and compare institutions with equal physical opportunities and computational effort. The existing native production task is an engineering baseline; a political PufferLib experiment first needs a tested state/action/observation/reward bridge, differential transition tests, fixed-policy controls and genuinely separated training/evaluation. Lean can make the conditional logic exact while these premises remain empirically unresolved.
