# Independent model audit — v0.3

Date: 2026-10-28 UTC. Scope: the conditional-cooperation payoff model,
finite-population copying process, ESS checks, and accountability sensitivity
module. This was an independent inspection and execution pass, not a formal
refinement proof or historical/ethnographic validation.

## Executed checks

- 37 fairness unit tests passed after the fixes below.
- 18 accountability unit tests passed.
- Pairwise and four-type payoff kernels agreed exactly on 816 states: population
  sizes 2, 3, 4, 5, 10, and 50; every ordered distinct E/F/D/H pair; every
  interior mutant count.
- Neutral exact-chain fixation equaled 1/N for one entrant at N=2, 3, 10, 50.
- The mixed-mutant ESS check correctly rejected an example where both pure
  alternatives pass the second ESS condition but their mixture defeats the
  resident. Its exact quadratic minimum agrees with direct algebra.
- H into F matched the constant-selection closed form
  `(1 - exp(-beta*k)) / (1 - exp(-beta*k*N))` for a single H entrant at
  N=2, 10, 50. At N=50, beta=1, k=0.1 this is 0.0958081320800774,
  compared with neutral fixation 0.02.
- Initial Lean A/B scaled-integer formulas and rational-mixture ESS definitions
  agree with the corresponding Python formulas by source inspection. The root
  validation run's `v03-lean.log` records successful compilation and axiom audit
  of the theorem modules present at that run. This is not machine-checked
  correspondence between Python execution and Lean semantics.

## Issues found and corrected

1. Singleton-only assortment fallback originally gave incompatible reciprocal
   encounter rates. The final finite kernel disables assortment for **all**
   extant classes whenever any class is a singleton. Pairwise and multi-type
   implementations use the same common fallback. This is an explicit modeling
   convention, not a theorem about actual social matching.
2. Finite individual log increments could overflow when cumulatively summed in
   exact-chain fixation evaluation. Reproducer: benefit=2, cost=1, same_tag=0,
   monitoring=0, leakage=1, N=100, one F in E, beta=1e307. The final code rejects
   this with ValueError instead of returning NaN.

## Interpretation and limitations

- F's ESS result is relative to E/F/D only. With positive fixed monitoring cost,
  unconditional nonmonitoring H invades F with payoff advantage k, also under the
  effective assortative matrix. At k=0 the F/H comparison ties in both ESS
  conditions; strict ESS is still not established against H.
- At the default random-matching parameters both F and D are strict ESS in the
  restricted game; E is invaded by D. Fairness is not globally dominant.
- Infinite-population effective assortment assumes same-strategy partners remain
  accessible at rarity. Finite singleton invasion and clustered entry are
  distinct experiments. The common finite fallback creates a discontinuity at
  singleton counts, disclosed in the output.
- The suite reports **fixation probabilities**, including random drift. Fixation
  above the neutral baseline does not necessarily imply a positive payoff
  advantage when rare. Exact-chain eventual fixation, observed fixation by the
  finite horizon, and censored outcomes are kept separate. Censored trials are
  retained rather than discarded or relabeled extinction.
- The process copies strategies using expected payoffs. It is not biological
  reproduction, explicit tag inheritance, the spatial-paper baseline, a physical
  resource model, or institutional replacement. No empirical calibration or
  conclusion about inevitable monarchy collapse follows.
- Accountability is a risk-neutral one-deviation incentive calculation. Political
  labels do not change payoffs; transfers are not automatically aggregate losses.
  A profitable diversion is not proof of regime instability.

No blocking defect remained in the reviewed Python code after these fixes.
