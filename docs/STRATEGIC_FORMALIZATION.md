# Strategic choice and credible commitments: exact bounds

`lean/Strategic.lean` adds **34 kernel-checked named theorems** for v0.6,
bringing the project's total to 134. The central result is conditional:
a pact is credible against a specified material deviation when its forfeited
collateral and lost continuation value cover that deviation's advantage over
peaceful production. Credibility is not inferred from the name of an institution,
a positive joint surplus, an approving majority, or an intention to cooperate.

These are exact accounting and incentive propositions over integers, not a
proof of the Python transition system, calibration to human behavior, an
unrestricted ESS, or dynamic optimality. A proved inequality is only as relevant
as its explicitly supplied payoff, information and enforcement assumptions.

## 1. Escrow is locked wealth, not newly created or destroyed wealth

An `Escrow` state records two liquid treasuries `A,B` and two collateral accounts
`EA,EB`. The accounting boundary is

```
T = A + B + EA + EB
```

A deposit of `a,b` changes this state to
`(A-a, B-b, EA+a, EB+b)`. `depositConservesEscrowInclusiveResources` proves that
`T` is unchanged. `affordableDepositPreservesNonnegativeStocks` separately
requires initially nonnegative stocks, nonnegative deposits, and deposits no
larger than their respective liquid treasuries. Conservation alone does not
imply affordability. `positiveDepositReducesLiquidButNotTotalResources` proves
that a positive combined deposit lowers liquid resources while preserving `T`.
Locked resources can have an opportunity cost without being consumed.

Honoring/expiring the pact refunds `(A+EA, B+EB, 0, 0)`. If A breaches, the
specified settlement is `(A, B+EA+EB, 0, 0)`: B recovers its own deposit and
receives A's deposit as compensation. Theorems prove that both settlements
conserve total resources and preserve nonnegativity. Relative to honoring,
A loses exactly `EA` and B gains exactly `EA`; B's own deposit is not extra
compensation. Returning a fresh deposit exactly restores the initial state
when the initial collateral accounts were zero.

`settledCollateralCannotBePaidTwice` proves that applying either settlement
again to its own settled state makes no further change. It does **not** prove
that executable event processing cannot schedule a stale or duplicated
settlement: that requires state-machine/property tests. No proof assumes that
arbitrary amounts can be collected from an insolvent treasury, or that an
unenforced promise is equivalent to prepaid collateral.

## 2. Opportunity cost changes the raid threshold

The module reuses `Conflict.Raid`. Let `q>0` be a probability scale, `p/q` the
success probability, `L` loot, `c` the attempt cost, and `f` the additional
failure loss. `Conflict.ValidRaid` states `0 <= p <= q` and nonnegative amounts.
The expected material return numerator is

```
R = p*L - q*c - (q-p)*f
```

If peaceful production would yield `P` over the **same decision interval**, the
relative raid advantage is

```
D = R - q*P
```

`raidBeatsProductionIffExpectedLootCoversAllCosts` proves

```
D > 0  iff  p*L > q*(c+P) + (q-p)*f
```

A higher peaceful return weakly reduces this advantage when `q >= 0`.
`profitableRaidCanLoseToPeacefulProduction` supplies an exact valid witness:
`q=p=10, L=5, c=2, f=0` gives `R=30` (return 3), yet peaceful production 4 gives
`D=-10`. Thus a positive raid return against doing nothing is insufficient.

The forgone production term is a **counterfactual comparison**, not another
physical outflow to subtract from the realized resource ledger. It must not be
charged twice if the chosen action already replaces productive activity.

## 3. Material commitment, subjective motivation and bilateral acceptance

Let `b` be A's forfeitable collateral and `F` the expected lost continuation
value expressed as a numerator over `q`. The breach advantage is

```
M = D - q*b - F
```

The exact results are:

- `materialHonorIffBondAndContinuationCoverRaidAdvantage`:
  material honoring is weakly preferred iff `D <= q*b+F`.
- `materialBreachIffRaidAdvantageExceedsBondAndContinuation`:
  breach is strictly preferred iff `q*b+F < D`.
- `increasingBondCannotIncreaseMaterialBreachAdvantage`: with all other inputs
  fixed and nonnegative scale, increasing collectible collateral cannot increase
  the material incentive to breach.
- `bondCannotDeterArbitrarilyLargeRaidAdvantage`: a specified bond does not deter
  a deviation whose advantage exceeds the bond-plus-continuation bound.

The model counts the full posted bond as forfeited on breach and fully recovered
on honor. Enforcement probability, collection limits or discounting must be
incorporated in the inputs or modeled separately; the proofs do not silently
assume such mechanisms work. The algebra permits a signed `F`. Treating it as a
nonnegative deterrent additionally requires an argument that future cooperation
is actually valuable to the potential breacher.

A subjective action score is modeled separately:

```
S = M + preference + beliefError
```

Preferences are nonmaterial values such as restraint or aggression, in comparable
utility units. `beliefError` is an error in the decision-relevant payoff gap, not
an extra resource. The subjective breach threshold is exactly
`preference+beliefError > -M`. Exact witnesses show both directions of divergence:
material disadvantage `-3` plus preference `5` makes breach attractive; material
advantage `3` plus restraint `-5` makes it unattractive. A materially deterred
pact is not guaranteed to deter every subjective motive or misbelief.

For forming a pact, `agreementAdvantage = protectionBenefit-liquidityCost`.
`bilateralAgreementIffBothParticipationConstraints` says both parties weakly
accept on material grounds exactly when each party's own benefit covers its
own cost. A positive *combined* surplus does not suffice: gains `7` and `-2`
leave one party worse off. A transfer could change that comparison, but no
transfer is assumed. Subjective acceptance can differ from material acceptance.

Finally, `initialParticipationDoesNotEnsureLaterCompliance` gives a constructed
witness where both initial participation constraints hold but a later breach
pays. Acceptance and sequential compliance are different constraints. The
example does not establish a subgame-perfect equilibrium, and these inequalities
do not prove that anyone correctly forecasts future behavior.

## 4. What bounded uncertainty can and cannot change

`ErrorWithin truth estimate radius` requires

```
0 <= radius
truth-radius <= estimate <= truth+radius
```

If the estimated advantage is **strictly greater** than the radius, the true
advantage is positive. If the estimate is at most the negative radius, the true
advantage is nonpositive. Therefore:

- A positive estimated advantage with nonpositive truth must lie in
  `0 < estimate <= radius`.
- A nonpositive estimated advantage with positive truth must lie in
  `-radius < estimate <= 0`.

The strict/weak endpoints matter because the decision rule uses `advantage > 0`.
The exact example `truth=-1, estimate=1, radius=2` shows sign reversal inside the
margin. No theorem says a noisy point estimate is correct near the threshold.

`twoPayoffErrorBoundsAddForTheirDifference` proves that separate bounds `rA,rB`
on two action values imply a bound `rA+rB` on their difference. Using only one
payoff's error bound for a comparison is not generally justified. These are
**deterministic bounds**: an estimator variance, standard error, confidence
interval or unbounded noise distribution is not automatically such a bound.
The module proves no coverage, learning or calibration guarantee.

## 5. Immediate incentives do not prove dynamic optimality

The simple finite-horizon comparison is
`horizonAdvantage = immediateAdvantage+continuationAdvantage`. An exact witness
has immediate gain 3 and continuation loss 5: the immediate winner loses over
the horizon. If continuation advantage is known to be at least `-bound`, an
immediate advantage strictly greater than `bound` does remain positive over the
horizon. Without that bound, a greedy decision or the highest point estimate is
not a proof of optimal policy, strategic foresight or best response in an
adaptive society. No unrestricted strategy space or equilibrium is formalized.

## 6. Authorization is not unanimity

The explicit voting model has three Boolean votes and a strict majority rule
requiring at least two approvals. Unanimity implies majority authorization;
two approvals and one dissent authorize the proposal without unanimous consent;
one approval does not authorize it. These are procedural facts, not evidence
of welfare maximization or consent by the losing voter. They are not a complete
formalization of the executable shareholder/resident/controller voting rules.

## Relation to the executable strategic layer

The formal module supplies deliberately small reasoning targets for opportunity
costs, prepaid bilateral bonds, subjective decision motives, imperfect estimates
and authorization. The executable `StrategicWorld.forecast_raid` currently uses
this distinct float-valued forecast (write `pHat,LHat` for perceived odds and
loot, `n` for party size, and `N` for observed outcomes):

```
private_work_i = opportunity_cost_weight * expected_work_components(soldier_i).private
public_work = opportunity_cost_weight * sum(expected_work_components(soldier).public)
work = sum(private_work_i) + public_work
risk = casualty_probability * (1 - 0.75*pHat) * n * casualty_aversion
material_forecast = pHat*LHat - raid_cost - risk - work - own_posted_bond
uncertainty_penalty = uncertainty_aversion * LHat * sqrt(pHat*(1-pHat)/(N+2))
decision_net = material_forecast - uncertainty_penalty + learned_return_bias
```

Despite the output key `expected_material_net`, `material_forecast` is a
**risk-valued forecast**, not known true expected physical food: it uses perceived
odds/loot, casualty aversion and a social opportunity-cost valuation. The common-
pool harvest forecast is not a promised private wage. `expected_work_components`
uses a neutral prior for hidden alleles plus public culture/contribution history;
the decision policy does not inspect each person's actual inherited allele.
Rationing is forecast from expected resource demand, not solved future allocation.
Actual raids resolve using physical odds, not these perceived odds. The square-root
uncertainty penalty is neither a proved confidence interval nor the deterministic payoff-gap radius in
`ErrorWithin`. The learned bias tracks observed loot prediction errors, not the
unobserved productive alternative or a full future-value function. The formal
continuation term `F` is an explicit analysis extension, not an implemented
optimal discounted-value solver.

Individual utilities distinguish who loses private output from who values
public output. Let `m` be the number of living residents of the attacking society:

- Each soldier receives an equal expected loot share, pays its actual sequential
  raid-fee share, and loses **its own private** work forecast `private_work_i`,
  not its entire private-plus-public output. Per-soldier casualty/uncertainty
  valuations and learned loot bias are also included.
- Each adult resident's score, including a nonfighter's, subtracts
  `(public_work + own_posted_bond)/m`. This is an explicit uniform expected
  resident claim on public output and escrow, **not** a solved forecast of the
  inherited allocator's actual policy or a redeemable entitlement. The denominator
  counts all living residents, although only eligible adults cast ballots.
- Nonresident owners receive no automatic public-output or escrow share. They
  can value society outcomes through their declared solidarity preference; share
  ownership alone does not invent a private harvest or loot dividend.
- Every scored adult adds `solidarity*decision_net/m + raid_preference`, and
  subtracts its promise cost when a pact is active. These are declared subjective
  motives, not additional physical resources.

Thus `work` in the aggregate material forecast remains the **total** foregone
production; it must not be mistaken for the private cost paid by each soldier.
The abstract Lean opportunity cost can represent a specified comparable total or
private alternative, but it does not prove that these heterogeneous utilities
aggregate to a welfare objective or reproduce the Python ballots.

Institutional approval requires a strict weighted majority of positive individual
scores. A separate check requires **every soldier** to have positive utility;
neither condition means every affected resident consented. Owner votes use adult
holdings, resident votes use adult equal weights, and hereditary authorization
uses the current eligible controller. The formal three-person example proves the
narrower logical distinction between authorization and unanimous consent.

The executable escrow has the same aggregate deposit/refund/breach pattern, but
funding can combine public bank food and private resident levies. Expiry refunds
to the **public bank**, not necessarily the original contributors. Thus mapping
`A,B` to society aggregates must include all relevant private liquid stocks;
aggregate conservation and refund do not establish unchanged individual wealth.
Negotiation costs are genuine outflows and must be added to the wider ledger;
the no-cost `deposit` identity isolates collateral movement alone.

The simulator also has stochastic events, finite resources, heterogeneous agents,
policy updates, and additional timing or payoff components. In particular:

- a bound using a fixed success probability does not validate how that probability
  is estimated, how a target is chosen, or how beliefs change;
- a proof over an expected material payoff is not a claim about every realized
  conflict outcome or observed sample mean;
- the continuation term is supplied, not derived from the simulator's future
  interactions or a learning algorithm;
- collateral is included in the formal stock boundary; executable reporting must
  include its actual escrow account, rather than count deposits as consumption;
- fixed-population voting examples do not establish democratic representation,
  universal voluntary consent, or institutional superiority;
- treaty incentives do not establish credit-market stability, lender solvency,
  debt enforceability or a theorem about adaptation.

Python accounting/property tests, fixed-seed comparisons, sensitivity sweeps and
empirical calibration remain separate obligations. No Lean/Python refinement
or real-society predictive validity is claimed.

## Reproduction and proof trust

From the repository root, put the pinned Lean 4.19.0 binaries on `PATH`, then run:

```sh
bash lean/check.sh
```

The script builds six theorem modules, checks that every named theorem has its
corresponding audit entry, prints dependencies for all 134 theorems, rejects
source-level proof escape hatches, permits only standard Lean logical dependencies
(`propext`, `Classical.choice`, `Quot.sound`), and runs the existing regression
examples. Multiline dependency lists are joined before checking. It rejects custom
and compiler-trust dependencies; finite witnesses use kernel-checked `decide`.

Evidence for v0.6 is in `validation/v06-lean.log` and `lean/audit.log`.
`validation/v06-lean-audit-negative-tests.log` records checks that the dependency
validator accepts standard inline/wrapped/no-dependency records and rejects
custom inline/wrapped axioms and compiler trust. Compilation establishes the
written propositions under their definitions, not their unmodeled interpretation.
