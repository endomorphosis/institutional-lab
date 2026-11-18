# Conditional heterogeneous exit discipline

`lean/ExitDiscipline.lean` extends the prior one-resident exit example with a finite heterogeneous list, not a claim about an actual political regime. The earlier exit example and endogenous-barrier counterexample remain intact.

## Results

For eligible incremental exits E and nonnegative net owner losses v_i:

    |E| × minimum ≤ Σ_E v_i ≤ |E| × maximum

provided each eligible resident's contribution lies between those bounds. A scenario lower bound on |E| thus supplies a lower bound on loss; a scenario upper bound supplies an upper bound. Under the explicit comparison `extraction return = restraint return + gain − loss`:

- loss lower bound strictly above gain guarantees strict restraint;
- gain strictly above loss upper bound guarantees strict extraction;
- loss equal to gain is indifference, not strict deterrence.

Restricting the feasible set cannot increase nonnegative loss. Raising moving costs alone restricts feasible exits and weakly reduces that loss. This is **not** an unconditional comparative-static result when equilibrium prices, admission, capacities, replacement, gain or owner behavior also change.

The source has 16 audited named theorems; its regression file has ten additional examples. Cases include successful discipline, permitted but unaffordable exit, actual exit with insufficient owner exposure, unavailable destination slots, zero exposure, and equality. Repeated equal-valued list entries represent different residents with identical attributes, not duplication of one person.

## Explicit premises, not empirical findings

1. Each row is a distinct resident who stays under restraint: counted departures are incremental under extraction.
2. Departure is permitted, admission granted, a destination slot jointly allocated, moving funds sufficient, and destination utility net of cost strictly exceeds origin utility. An individual `capacity=true` assertion cannot justify collectively oversubscribing one slot.
3. All and only these eligible residents depart. Full behavioral response is stipulated; eligibility alone does not prove realized exit.
4. The destination allocation and other resident attributes remain fixed during the comparison.
5. Lost contribution is nonnegative **net owner present value**, after ownership exposure, discounting, replacement, avoided costs and offsets. Gross resident taxes and welfare are not this estimand.
6. The owner's only other payoff change is the specified extraction gain. The theorem `externalPayoffBridge` requires separate payoff equations for any external model.

Four numerical regressions align with the separate assay under hypothesized count bounds: a floor of 680 with contribution at least 2 beats gain 1000; a ceiling of 100 with contribution at most 2 does not; blocked exit (ceiling zero) does not; and a ceiling of 695 at contribution one half does not. The last case doubles owner-value units (maximum 1, gain 2000). These are conditional integer-list witnesses, not realized counts or a statistical transfer from normalized expected mass.

No premise is a new Lean axiom declaration: theorems are universally conditional or finite computed examples. The audited dependencies are only Lean's standard `propext`, `Classical.choice`, and `Quot.sound`; no proof escapes are permitted by `lean/check.sh`.

## Empirical and simulator boundary

SHED adult emergency-savings capacity bounds do not identify these joint feasibility conditions, incremental migration responses, or net owner losses. Transferring that estimand to liquidity for relocation requires an explicit scenario assumption, as do all other gates. Without such information, the empirically identified feasible-exit lower bound can be zero even when a savings-capacity lower bound is positive. Grouped-data rounding envelopes are not sampling confidence intervals.

A normalized expected-mass runtime calculation using exact fractions is not a literal instantiation of the finite-person Lean list. Positive common-denominator scaling permits related arithmetic comparisons under an additional encoding contract, but no Python/PufferLib refinement is proved here. Nor is a whole-society equilibrium, ESS, shareholder/CEO alignment, welfare maximization, or hereditary monarchy established or refuted.

## Verification

Using the already installed workspace-only Lean 4.19.0 toolchain, the complete `lean/check.sh` passed on 2026-11-01: source/audit coverage, all library builds, permitted-dependency audit, all regressions, and 11,027 exact arithmetic checks. No network installation or commit was performed.

[Signed incremental losses](SIGNED_EXIT_LOSS.md) separately relaxes the
nonnegative-owner-loss restriction. It proves expansion monotonicity when newly
eligible losses are nonnegative and checks a counterexample when they are not.
The original nonnegative theorems and their assumptions remain unchanged.
