# Conditional preference frontier for a residual-claim ruler

This extension is exact arithmetic for two stipulated actions, not a fitted
behavioral model, universal welfare theorem, equilibrium selection, ESS, or
new SHED estimate. It specializes familiar agency logic; no novelty is claimed.
Existing v23 capacity, source files, protocol and results are unchanged.

## Utility and units

Compare extraction H to restraint R on one declared cardinal utility scale:

`ΔU = α(G − L) + P + K + F + C + E − S`.

- `G` is the signed enterprise pecuniary increment before exposure; `L` is
  signed incremental NET enterprise PV lost through exit. Negative `L` can
  represent improved net value after avoided costs. The v23 adapter retains
  its stronger nonnegative loss restriction.
- `α ∈ [0,1]` is exposure to BOTH enterprise increments: full owner `1`,
  fractional residual claimant `1/10`, zero exposure `0`. It is not a measured
  preference weight. CEO compensation need not be proportional: performance
  pay/firing losses require an explicit additional component or sanction.
- `P,K,F,C,E` are signed, stipulated, mutually nonoverlapping increments from
  private benefits, kin, favored-group/tag preferences, competition, and
  nonpecuniary preferences over departure. Their sum is `B`. No genetic,
  ethnicity, relatedness or inclusive-fitness weights are calibrated here.
- `S ≥ 0` is a separate expected sanction in the same utility units. It must
  not already be counted in `L`, `G` or another component. An enterprise loss
  already net of avoided costs/replacement cannot count these benefits again.

Private diversion paid directly to the ruler belongs in `P`, not enterprise
`G`, unless its exact financial incidence justifies that mapping. The earlier
`owner_incentives.discipline` uses a private gain convention and is unchanged.
The adapter treats v23's full owner-PV claim as enterprise residual PV before
multiplying by `α`; do not pass an already alpha-scaled loss.

## Exact thresholds, ties and interval scope

Restraint is weakly optimal exactly when `B ≤ α(L − G) + S`. For positive
`α`, equivalently `L ≥ G + (B − S)/α`; strict inequalities give strict
preferences. Equality is a tie, not guaranteed restraint. For `α=0`, the test
is `B ≤ S`: financial exit losses alone no longer discipline, but sanctions,
firing costs, preference effects or other compensation still can.

For fixed `α,G`, ordered loss interval `[Llo,Lhi]`, aggregate benefit interval
`[Blo,Bhi]`, and sanction interval `[Slo,Shi]`, the exact box enclosure is

`[α(G−Lhi)+Blo−Shi, α(G−Llo)+Bhi−Slo]`.

The runtime reports strict/weak restraint, tie, strict/weak extraction or
indeterminate. A Cartesian product domain makes the extrema jointly attainable.
Without that explicit assumption these are outer bounds: robust conclusions
remain sufficient, but straddling zero does not establish realizable reversals.
Unknown correlations are not evidence of independence.

An additional nonnegative bias `b` causes strict extraction at a point iff
`b > α(L−G)−B+S`. The runtime reports crossing thresholds plus infima and
whether the infimum is attained. A strict crossing generally has NO smallest
rational bias; calling the threshold an attained minimum would be wrong.

For unchanged ample-exit v23 `G=1000`, `L∈[1360,1390]`, no other benefits or
sanctions, full-owner bias crossings span **360–390**, fractional `α=1/10`
crossings span **36–39**. At the lower endpoint restraint is only weak robustly;
at the upper endpoint extraction is only weak robustly. Interior values are
indeterminate for the box. These are conditional utility quantities, not
observed ruler tastes or population estimates.

## Two distinct limits, with explicit quantifiers

1. **Unbounded bias, finite deterrence.** For fixed finite `α,G,B,S` and
   `L ≤ Lmax`, choose `b=max(0,α(Lmax−G)−B+S)+ε`, `ε>0`.
   Then `ΔU≥ε` for EVERY allowed loss. Thus no finite exit cap guarantees
   restraint for ALL unbounded additional bias types. This is not an
   impossibility for bounded preferences, or sanctions that grow with bias.
2. **Bounded slope, endogenous exit benefit.** Stipulate
   `ΔU(m)=αG+P−S+(b−αv)m` for nonnegative exit mass `m`, nonnegative enterprise
   value per exit `v`, and signed utility benefit per exit `b`. If `b>αv`, more
   exit increases extraction incentives. If `αG+P−S>0` and `b≥αv`, NO
   nonnegative mass deters extraction. With `α=1,v=2,G=1000,P=S=0`, the frozen
   values `b=1,2,3` give slopes `−1,0,+1`. Only the negative slope eventually
   deters; the zero/positive slopes do not. These are constructed, not measured.

The fixed-B threshold does NOT assert exit monotonicity when `B` co-varies with
exit. `evaluate_exit_feedback` explicitly handles this simple linear dependence.
More general sorting, endogenous entry, replacement, coalition or strategic
responses need their own model. Large enough sanctions restore restraint in
bounded examples; the validation includes such a favorable governance case.
Neither result proves that monarchy always fails or that another regime always
works. No benevolent disposition is implied merely by ownership.

## Reproduction and audit

- Runtime: `institutional_lab/ruler_preferences.py` (exact `Fraction`; rejects
  floats/bools; fixed finite arithmetic, no training).
- Tests: `python -m unittest tests.test_ruler_preferences -v`.
- Frozen design: `validation/ruler_preferences/frozen_design.json`; base grid
  declared at 2026-11-01 21:08:02 UTC, feedback extension at 21:09:14 UTC,
  before grid execution. The 108 cases are three exposures × nine constructed
  benefits × four existing exit scenarios. Boundary values are intentional;
  counts are not prevalence or statistical inference.
- Run: `python validation/ruler_preferences/run_checks.py --output
  runs/ruler-preferences.json`. New retained result:
  `validation/ruler_preferences/results.json`. The runner verifies retained
  v23 source bytes before loading and records input/runtime/design hashes.
  Verification is local integrity, not external authentication.
- Source savings capacity supplies only the conditional transported exit-loss
  interval under all attached v23 assumptions; it identifies none of the
  ruler utility components. No new Puffer training is relevant to this proof.

Lean's denominator-cleared counterpart uses exposure `n/d` and scales benefits
and sanctions by `d>0`; runtime remains unscaled rational utility. Shared
arithmetic examples are checks, not an executable refinement proof.
