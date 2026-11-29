# Exact institutional diagnostics (Lean 4)

This Std-only project was compiled using **Lean 4.19.0**, pinned in `lean-toolchain`.
It is an implementation of the small formal targets discussed in the supplied
conversation, not a verification of a civilization simulator or political prose.
No external Lean packages are required.

## Run

Install the pinned Lean toolchain from the official Lean distribution
(https://lean-lang.org/install/), then:

```sh
cd lean
./check.sh
```

The script builds the library, prints theorem dependencies, rejects proof
escape hatches, and checks six regression examples. `audit.log` is generated
from `#print axioms`; inspect it rather than assuming that compilation proves
an intended informal interpretation.

## Formal claims and assumptions

| Namespace | Definitions and results | Scope and important limitation |
|---|---|---|
| Portfolio | Two policies, two assets, long-horizon per-share values (10,10) and (12,4), Alice holdings (6,3), Bob (4,0). Both own A but rank policies oppositely. The universal claim that positive A holdings imply identical weak rankings is false. | Values are model inputs, not derived from resource production. Does not prove that disagreement causes institutional failure. The narrower sole-A positive-holder preference for higher A value is also proved. |
| Exit | Owner chooses charge 2 or 4; resident chooses stay or leave. Income is 6 and outside option is 1. High/stay is Nash, but resident prefers low/stay. General integer participation inequality is also proved. | One jurisdiction's finite game, not competitive entry, market clearing, or a complete interstate model. An exit option alone does not imply resident-welfare maximization. |
| Commitment | Honor payoff V; repudiation payoff V+G-D-S. Honor is weakly optimal exactly when G <= D+S; strict repudiation is optimal iff D+S < G. | Inputs are comparable utility/present-value units. The model does not explain how any institution determines these inputs or whether repudiation is available. |
| Invasion | Symmetric Nash means every mutant earns no more against a resident than that resident. A profitable mutant refutes this condition. | Not a full ESS theorem, not a multilevel evolutionary process, and not genetic fitness. Numeric payoff example is explicit and artificial. |

`Int` is used to avoid natural-number truncated subtraction. Share counts are
natural numbers. Policies and moves are finite inductive types. No floating
point, probabilistic inference, or historical data enters these proofs.

## Verification performed

- `lake build`: passed for the 18 named theorems in the library.
- `lake env lean Audit.lean`: passed; no custom axioms or `sorryAx`.
- `lake env lean Regression.lean`: passed for six additional exact examples.
- Numeric finite proofs are axiom-free. Some generic arithmetic proofs depend
  on the standard Lean axioms `propext`, `Quot.sound`, and `Classical.choice` as
  recorded individually in `audit.log`.
- No `sorry`, `admit`, `native_decide`, custom axioms, or unsafe code are used.

Successful checks establish the written propositions under these definitions.
They do **not** establish the accuracy of an interpretation of Yarvin, historical
causation, universal superiority of an alternative regime, fidelity of Python/C
floating-point code, or the existence of an actual political equilibrium.

## Provenance boundary

The portfolio numbers and targets follow the supplied conversation's final
proposal. They are constructed counterexamples, not empirical observations.
The user-supplied research objective is falsification, but the implementation
must also preserve favorable cases, such as the sole-A-owner result, and must
not reward a simulator for reaching a predetermined political conclusion.

The official binary used for this run was the upstream v4.19.0 release:
https://github.com/leanprover/lean4/releases/tag/v4.19.0
Build logs are reproducibility evidence, not portable proof certificates;
rerunning Lean reconstructs and checks proof terms.

## v0.2 governance properties

`Governance.lean` adds 15 named theorems and six regression examples:

- A three-resident electorate with exactly two positive shareholders chooses P
  under share weights (6 versus 4) and Q under equal resident votes (1 versus 2).
  Neither vote ties. Preferences and proposal sets are identical; the example
  demonstrates possible procedural disagreement, not which policy has higher welfare.
- In an explicit identity-based authorization model, a distinct replacement
  controller is authorized and the previous controller is not. The distinctness
  assumption is necessary: reassigning the same identity does not revoke it.
- Abstract controller replacement preserves the full stock tuple and mineral total.
- A dissenting voter precludes a stated unanimous-consent predicate. This does not
  describe every voluntary institution or establish a failure of anarchism.

All statements concern the definitions in this file. They are not a refinement
proof for `governance.py`, a security proof for an actual sovereign, or evidence
of real-world comparative institutional performance. `GovernanceAudit.lean`
prints proof dependencies; `check.sh` builds and audits both theorem modules.

## Fairness extension (v0.3)

`Fairness.lean` adds 24 named theorems. Parameters are arbitrary rational-grid
values: every integer field `x` means `x / scale`, with positive scale. `A`
stores exact payoff numerators over `scale^3`; the reduced-form assortment
matrix `B` stores numerators over `scale^4`. No integer division or rounding is
used. The source proves positivity of these common denominators.

The module proves:

- the algebraic assortment invasion threshold and the random-matching
  non-invasion result (strict disadvantage when monitoring is costly);
- exact E/F/D resident-resistance conditions;
- the effect of greater tag diversity has either sign, conditional on the
  assortment/benefit/leakage coefficient;
- strict advantages against E and D imply the standard ESS first-order or
  tie-break criterion for every **rational mixed mutant** over E/F/D;
- exact successful and unsuccessful examples at the documented parameters;
- profitable ruler diversion and sufficient-accountability thresholds in a
  separate abstract incentive model.

The ESS quantifier ranges over arbitrary natural-number mixture weights, not a
finite test grid. It does not formalize real-number mixture weights, finite
population fixation probabilities, or implementation refinement. The matrix
`B` assumes a reduced-form assortment rule; its algebra is not a proof that a
single rare mutant can locate copies of itself in a spatial population.

Crucial strategy-set caveat: `unconditionalCooperatorInvadesWhenMonitoringCostly`
proves that an additional unconditional, non-monitoring cooperator can invade
an all-F population by saving positive monitoring cost. Thus the E/F/D ESS
claim does not extend automatically to the humanitarian strategy, punishment
free-riders, or arbitrary learning policies. These are limitations of the
three-strategy hypothesis, not hidden omissions.

`FairnessAudit.lean` audits every named new theorem. The full `check.sh` compiles
all three libraries, runs all audits and the existing regression examples,
and rejects proof escape hatches and compiler-trust dependencies. Verification
for this release is recorded in `validation/v03-lean.log`.

## Resource and multilevel-selection bounds (v0.4)

`ResourceSelection.lean` adds 19 named theorems (76 named theorems across the
project). `ResourceSelectionAudit.lean` audits every one; `check.sh` now builds
four libraries. The complete run is recorded in `validation/v04-lean.log`.

The proved statements are model-generic interpretation bounds:

- A food budget including subsistence, enforcement, and positive per-birth costs
  cannot fund a birth when subsistence and enforcement exhaust the budget.
  Transfers preserve summed food, whereas consumption and waste are outflows.
- With parent counts `x,y` and offspring multiplicities `wA,wB`, the exact
  cross-multiplied focal-frequency change is `x*y*(wA-wB)`. Positive denominator
  conditions are separately proved; counts need not be divided or rounded.
- Mutation preserves the offspring total when it transfers offspring between
  types. Its frequency effect is added explicitly, and a concrete example shows
  mutation can reverse a positive selection differential.
- A two-group decomposition and exact example show that a focal type can decline
  within both groups yet rise globally when group contributions change. Thus
  global trait frequency cannot be interpreted as within-group advantage alone.
- A donation-game counterexample separates aggregate welfare from resistance to
  a selfish mutant. Another example shows owner income, offspring survival and
  resident consumption can rank outcomes differently.
- Multiplying every payoff by the same positive abundance factor preserves an
  invasion comparison. Merely renaming a global multiplier “scarcity” cannot
  establish a different institutional evolutionary outcome; changing actual
  constraints, costs, or relative opportunities can.

These algebraic identities are not a covariance estimate from simulation, a
proof of the Python resource ledger, a model of actual human genetic inheritance,
or an ESS theorem at the group/society level. Institutional labels and political
conclusions do not occur in the food or selection identities. The new simulator
requires its own accounting/property tests; no Lean/Python refinement is claimed.

## Conflict and signal interpretation bounds (v0.5)

`Conflict.lean` adds 24 named theorems (100 across the project), audited by
`ConflictAudit.lean`; `check.sh` builds all five modules. The complete run is
recorded in `validation/v05-lean.log`. See
[`docs/CONFLICT_FORMALIZATION.md`](../docs/CONFLICT_FORMALIZATION.md) for equations,
assumptions, exact witnesses and the simulator/formalization boundary.

- Loot and fines are transfers; nonnegative consumed conflict costs and
  destruction reduce aggregate resources by their exact sum.
- Expected raid profitability and deterrence have explicit probability/loot/cost
  thresholds. Lower success weakly hurts raiders at fixed nonnegative loot and
  losses; costly defense is not automatically worthwhile.
- An unlinked, unverified badge permits a lower-cost mimic payoff advantage.
  Imperfect verification reverses it only under an explicit discriminatory
  exclusion bound that includes false positives and honest verification costs.
- Predator profit can coexist with prey resource decline. Nondeclining prey
  stock requires extraction no greater than regeneration in the stated balance.

These are integer/rational-grid accounting and payoff bounds, not a proof of
Python semantics, demographic cycles, group superiority, fixation or a new ESS.

## Strategic choice and credible-commitment bounds (v0.6)

`Strategic.lean` adds 34 named theorems (**134 total**), each audited by
`StrategicAudit.lean`; `check.sh` builds six modules. See
[`docs/STRATEGIC_FORMALIZATION.md`](../docs/STRATEGIC_FORMALIZATION.md) for the
exact equations, conditions, examples and executable-model boundary.

- Depositing, refunding or transferring breach collateral conserves the total
  of liquid treasuries and escrow. Valid affordable deposits and settlements
  preserve nonnegative stocks; locking collateral is not consuming it.
- A raid must beat the forgone productive alternative, not merely doing nothing.
  Material honoring is preferred exactly when forfeitable bond plus lost
  continuation value covers the raid's opportunity-cost-adjusted advantage.
- Subjective preferences and belief error can reverse material decisions.
  Positive joint agreement surplus does not ensure both participation constraints,
  and initial mutual acceptance does not ensure later compliance.
- Deterministically bounded estimation error cannot flip a sign outside the
  stated margin; action-value error bounds add when comparing actions. Positive
  immediate advantage does not guarantee positive full-horizon advantage.
- An explicit majority can authorize a proposal despite dissent; authorization
  and unanimous consent are distinct predicates.

The whole run is recorded in `validation/v06-lean.log`. The audit now also checks
named-theorem coverage and an explicit standard-axiom allowlist, including
wrapped output. Negative validator checks are recorded in
`validation/v06-lean-audit-negative-tests.log`. No source escape hatches,
custom axioms or native/compiler-trust proof dependencies are permitted.
These results are not a Python refinement, a theorem of dynamic optimality,
credit-market stability, unrestricted ESS or human predictive validity.

## Gene–culture competition bounds (v0.7)

`Coevolution.lean` adds 34 named theorems (**168 total**), audited by
`CoevolutionAudit.lean`; `check.sh` builds seven modules and also runs six new
`CoevolutionRegression.lean` examples. See
[`docs/COEVOLUTION_FORMALIZATION.md`](../docs/COEVOLUTION_FORMALIZATION.md) for
exact equations, assumptions, witnesses and the executable-model boundary.

- Cumulative inherited-allele accounting separates newborn transmission,
  mutation, actual-allele deaths and explicit interventions; composed ledgers
  preserve the same exact balance.
- A valid finite birth–death kernel gives a one-mutant expected-growth criterion
  versus neutral drift. The mutant changes resident encounters too. This is not
  fixation probability, an unrestricted ESS, or the simulator's transition law.
- A two-group Price identity separates weighted within-group covariance,
  between-group covariance and transmission residual using scaled parental
  credits. Biparental half-credits use scale 2; extinction leaves frequency
  change undefined. The identity alone is not causal evidence of group selection.
- Reciprocal exchange preserves allele margins but changes marker/help
  association. Same parental source and matching mutation flips preserve
  initially perfect linkage; recombination or independent mutation can break it.
- Uniform positive **fitness** scaling preserves the complete birth–death
  transition probabilities. Scaling raw payoffs around an additive baseline
  is not covered by that invariance.

The complete run is recorded in `validation/v07-lean.log`. These abstract binary
states have no validated human-genetic or ethnic interpretation. Neither the
favorable nor unfavorable model witnesses establish a real-world conclusion
about neomonarchy or competing institutional forms.

## Recruitment accounting (v0.12)

`RecruitmentAccounting.lean` adds conditional cohort partitions, censoring and
competing-death accounting, nutrition and transfer budgets, local bond reserve
feasibility, and a two-parent credit guard. New audit and concrete regression
files are wired into `check.sh`; historical theorem sources are unchanged.
See [`docs/RECRUITMENT_FORMALIZATION.md`](../docs/RECRUITMENT_FORMALIZATION.md) for
exact equations, runtime fixture links and the explicit non-refinement boundary.
The aggregate pinned-toolchain run is in
`validation/v12-lean-recruitment.log`. These statements do not establish
population viability, a causal treatment effect, unrestricted ESS or human fit.

## Infinite-horizon envelope arithmetic (v0.13)

`AbsorptionBounds.lean` adds four exact conditional arithmetic theorems and four
concrete regression checks. The geometric envelope has a constructive cutoff
for every positive rational tolerance. See
[`docs/ABSORPTION_LEAN_SCOPE.md`](../docs/ABSORPTION_LEAN_SCOPE.md).
The probability argument, ideal fresh-randomness assumptions and simulator
refinement boundary are explicitly separate: no almost-sure absorption theorem
about the executable PRNG or political ESS is claimed as Lean-verified.
The aggregate run is in `validation/v13-lean-absorption.log`; exact arithmetic
regressions also run via `validation/check_absorption_exact.py`.

## Heterogeneous feasible exit (2026-11-01)

`ExitDiscipline.lean` adds 16 audited conditional theorems connecting a finite,
jointly feasible incremental-exit set to lower/upper lost-owner-value bounds,
strict/weak incentive comparisons, and moving-cost/set monotonicity. Ten
regressions cover favorable and failure cases. The required behavioral,
allocation, payoff and empirical-transfer assumptions are explicit in
[`EXIT_DISCIPLINE_FORMAL_SCOPE.md`](../docs/EXIT_DISCIPLINE_FORMAL_SCOPE.md).
No savings statistic is treated as an observed exit response or owner loss.

## Signed incremental exit losses

`SignedExitLoss.lean` adds nine conditional theorems allowing negative net
owner losses, exact-count signed bounds, and the precise sign condition for
exit-set expansion to strengthen discipline. Checked counterexamples show why
more feasible departures need not lower extraction incentives.
See [signed exit-loss scope](../docs/SIGNED_EXIT_LOSS.md).

`AdmissionInformation.lean` verifies finite weighted information-timing payoff
identities for an exogenous admission draw: nonnegative observation value,
strict mixed-support condition, zero-value common-action characterization and
an attaining draw-conditioned policy. Natural weights and signed integer payoff
totals require positive total weight for an expectation interpretation. See
`docs/ADMISSION_INFORMATION.md` for assumptions and the separate Python examples.

## Historical succession observability

`SuccessionDeposition.lean` establishes integer count bounds and a robust
descriptive ordering conditional on a whole-percent rounding model for the
authors' published Table 1. It also proves that two equal aggregate summaries
can hide different by-horizon deposition counts. See the
[empirical scope](../empirical/succession/DEPOSITION_TARGET.md) for source,
coding differences, and the separation from causal inference and simulation.

`SuccessionAssignment.lean` proves that requiring first-year survival in
confirmation guarantees zero first-year depositions in the confirmed subset.
See the [assignment audit](../empirical/succession/ASSIGNMENT_AUDIT.md) for
the distinct prospective and retrospective designs.

`SuccessionRetention.lean` proves the payoff threshold for a conditional succession
forecast, and its `SuccessionRequestAudit` namespace proves sharp count intervals
for total and unfulfilled applications with incomplete request records. The count
model assumes a fixed window, one request opportunity per household and complete
recording of departure. See [the residence assay and interpretation](../empirical/succession/RETENTION.md).

The `SuccessionChildLinkage` namespace of `SuccessionRetention.lean` proves a
sharp count interval under a stated necessary measurement implication for two
proxy flags. It does not assert that this implication holds for undocumented
historical cases.

`MobilityPairCount.lean` proves the Boolean history identity that connects
the unordered positive pair count to the second factorial count moment.
This is accounting only, not a claim about empirical move rates or the
independence of moves.

`MobilityMidpoint.lean` proves the exact midpoint boundaries for a middle
prediction to have strictly smaller absolute error than both ordered
neighbors. It does not certify a survey variance estimate or model validity.

`MobilityTripleCount.lean` proves the falling-factorial identity for the
chronological triple count of Boolean positives. It is counting only, not
a stochastic mobility model or a statement about survey data.

`MobilityAgreement.lean` proves the attainable agreement-count bounds
under arbitrary binary completions of unknown labels. This is not a
proof about feasible linked address histories or survey uncertainty.

`QueuePairing.lean` proves the crossing-count balance for a common cohort:
baseline plus gains equals reversed plus losses. Equal totals can mask
equal numbers of gained and lost crossing opportunities. The theorem
does not model a queue or establish an empirical order effect.
