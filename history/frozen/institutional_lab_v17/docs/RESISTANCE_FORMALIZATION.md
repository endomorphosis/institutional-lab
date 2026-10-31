# Internal resistance: conditional participation, coalitions and paid coercion

`lean/Resistance.lean` adds **32 named, kernel-checked theorems** for v0.8,
bringing the project to **200 named theorems**. Ten new exact regression
examples bring the regression total to **22**. The formalization separates:

1. A person's **marginal utility** from joining rather than abstaining.
2. No profitable **unilateral** participation at a fixed profile.
3. Jointly profitable coordination and subsequent free-riding incentives.
4. Resource transfers, affordability and genuinely consumed enforcement costs.
5. Utility preference from reproductive success, cultural persistence and regime
   survival, none of which follows from the participation comparison alone.

These are small, conditional models. No government label occurs in their
payoff rules; neither neomonarchy nor any alternative wins by definition.

## 1. Joining must be compared with abstaining in the same context

A `Participation` value contains a positive probability denominator `q=scale`,
two probability numerators `pJoin,pAbstain`, a signed utility value `B` of public
success,
incremental selective and expressive utility `S,E`, an opportunity cost `C`,
and action-conditional expected sanction losses `L_join,L_abstain`.

**Hold all other participants' actions fixed in both probability estimates.**
The two scaled utilities are:

```
U_join numerator    = pJoin*B + q*(S+E-C-L_join)
U_abstain numerator = pAbstain*B - q*L_abstain

marginalUtility = (pJoin-pAbstain)*B
                  + q*(S+E-C-(L_join-L_abstain))
```

Dividing each by the same positive `q` gives utility values. The identity
`exactMarginalParticipationPayoff` proves that the last expression is exactly
`joinUtility-abstainUtility`, not an approximation. `Int` avoids truncated
subtraction; probabilities are represented exactly by their numerators, without
integer division, floating-point rounding or sampled success outcomes.

`ValidParticipation` requires `q>0`, both probability numerators in `[0,q]`,
and nonnegative opportunity cost and sanction losses. Public-success value,
selective and expressive terms may be signed: someone expecting to lose rents
or other advantages can value reform negatively. Validity does **not** require that adding a
participant increases the success probability; the regression suite includes a
negative probability difference and a negative public-success value. The algebraic identities themselves hold for
arbitrary integers, but a probability/expected-utility interpretation requires
these additional validity and common-unit assumptions.

The sanction fields are **expected utility losses conditional on the chosen
action**, not raw material fines or punishment probabilities. A model using
punishment probabilities and fine sizes must compute those expected losses
first. Common sanctions cancel: `L_join=L_abstain` gives zero incremental
sanction even if both losses are large. An additional sanction for abstention
can instead favor joining. Costs include the forgone alternative, not just an
out-of-pocket payment. All terms must be in comparable utility units; material
resource changes are a separate ledger below.

`profitableParticipationIffBenefitsExceedIncrementalCosts` proves the exact
strict threshold:

```
q*(C+L_join-L_abstain) < (pJoin-pAbstain)*B + q*(S+E)
```

The reversed weak inequality is precisely nonprofitable participation.
Equality is indifference, not strictly profitable participation. At fixed
probabilities and other terms, raising the joining sanction weakly reduces
participation utility; raising the selective benefit weakly increases it.
These are **all-else-equal** comparative statics, not claims that changing real
repression cannot change beliefs, solidarity, recruitment or counter-mobilization.

### Exact witnesses in both directions

| Conditions | Marginal utility numerator | What the example establishes |
|---|---:|---|
| `q=10`, success certain with or without joining, `B=100,C=1`, no other terms | `-10` | A large public benefit and high success probability are not an individual marginal benefit. |
| Same success probabilities, `S=3,C=1,L_join=1,L_abstain=0` | `10` | Selective benefits can support nonpivotal participation. |
| Success probability zero under either action, `E=3,C=1,L_join=1,L_abstain=0` | `10` | Expressive utility can support participation despite no instrumental success benefit. |
| Success probability zero, `C=1,L_join=1,L_abstain=3` | `10` | The incremental sanction, not the joining sanction alone, matters. |
| `q=10,pJoin=2,pAbstain=1,B=10,C=2` | `-10` | Positive pivotality need not be sufficient to cover costs. |

The positive selective/expressive examples are not evidence that these
incentives are common, costless to finance or genetically inherited. They are
explicit conditions under which a universal claim of irrational participation
would fail. Conversely, their omission is a substantive restriction, not a
neutral theorem that all action is purely material.

## 2. The no-participation Nash result is conditional and unilateral

`Nash u profile` means that every person's two possible unilateral actions
(join/abstain) give no greater utility than the current action. A deviation
changes **only that person's action**. The player type is arbitrary with
decidable equality; the general result is not restricted to three players.

`noParticipationNashIffNoProfitableUnilateralJoin` proves:

```
all-abstain is Nash
iff every person's unilateral joining payoff <= their all-abstain payoff
```

`conditionalNoParticipationNashIffEveryMarginalNonpositive` connects this game
to the participation formula, **requiring both payoff correspondences** for
each person: the game payoff at all-abstain must equal the specified abstention
utility numerator, and its payoff after that person's unilateral joining must
equal the specified joining numerator. Under those hypotheses:

```
all-abstain is Nash iff every person's marginalUtility <= 0
```

`positiveMarginalParticipationRefutesNoParticipationNash` gives the strict
countercase: one person with positive marginal utility refutes that particular
Nash claim. Numerator scales may differ across people, because only each
person's own action payoffs are compared; an expected-utility interpretation
requires a positive scale for each person.

A subjective belief-based payoff specification describes **subjective** best
responses. It does not establish an objective equilibrium unless beliefs and
actual action-contingent consequences agree in the required way. Public
observations, private information and estimation error must be modeled
explicitly in any executable decision procedure; they are not derived here.
Nor is this a theorem that people find, learn or converge to a Nash equilibrium.

## 3. Nash does not eliminate profitable coalitions

The exact threshold game has three players. Success produces each person's
specified public benefit when participant count reaches `K`; only participants
pay their specified individual costs. The public benefit also reaches
nonparticipants. `StrictCoalitionImprovement` requires a nonempty set of
changed actions and a strict utility improvement for **every person whose
action changes**. It does not require improvements or consent from outsiders.

For `K=2`, benefit `6` and cost `2` for every person:

| Profile | Individual utilities | Stability interpretation |
|---|---|---|
| Nobody joins | `(0,0,0)` | Nash: one isolated joiner would receive `-2`. |
| First two join | `(4,4,6)` | Each joiner improves over all-abstain; this profile is also Nash. |
| All three join | `(4,4,4)` | Not Nash: any participant can abstain and receive `6`. |

Thus `noParticipationNashCanHaveProfitableCoordinatedThreshold` establishes a
jointly profitable deviation even though no isolated joiner benefits. It
refutes the inference “no profitable unilateral deviation, therefore no
coalitional vulnerability.” It does **not** establish that coordination will
occur: communication, trust, recruitment, joint deviation availability,
commitment and organization costs are additional mechanisms.

`minimumWinningCoalitionCanBeNash` supplies a favorable stable-participation
case. `redundantParticipationCanInviteFreeRiding` supplies the adverse case.
More generally, `nonpivotalParticipantWithPositiveCostPrefersWithdrawal` proves
that a participating person who pays a positive cost strictly prefers withdrawal
if public success continues after that withdrawal, with other terms held fixed.
The exactly sufficient coalition is pivotal in this **deterministic threshold
game**; an arbitrary simulator's stochastic coalition success function need not
have the same marginal effect or pivotality structure.

`positiveAggregateSurplusNeedNotMakeCoalitionIndividuallyProfitable` varies
benefits/costs. First-person benefit/cost is `8/1`, and the other two receive
benefit `1` and face participation cost `3`. A two-person coalition produces
utilities `(7,-2,1)`, compared with `(0,0,0)` at all-abstain. The total rises by
`6`, but the second participant loses `2`; it is not a strictly beneficial
coalition for both members. Positive aggregate surplus does not itself supply
an acceptable transfer scheme, credible promises or unanimous participation.

These examples concern ordinary unilateral Nash and one specified joint
improvement, not coalition-proof Nash, strong Nash or a general theorem about
all possible organizations. No regime collapse event is defined in this game.

## 4. Utility, reproduction and institutions are different outcomes

`Outcome` keeps utility and expected offspring separate.
`utilityPreferenceNeedNotRankExpectedOffspring` gives an explicit comparison:
joining utility/offspring `(3,1)`, versus abstaining `(1,2)`. Both reproductive
weights are positive, but the rankings disagree. These are independent model
inputs, not an empirical biological mechanism or measured human behavior.

`strictlyIncreasingUtilityFitnessMapPreservesPreference` states a sufficient
bridge: **if** reproductive fitness is a strictly increasing function of this
utility under the compared conditions, utility preference preserves the
fitness ranking. It assumes that bridge rather than deriving it. Even that
ranking alone does not establish fixation, an ESS, institutional persistence,
or a long-run demographic advantage. Cultural transmission, inherited states,
resource conversion, survival and reproductive opportunities require their own
models. A one-shot deviation criterion does not substitute for those models.

No theorem maps political preference to a human genotype or treats ancestry,
a group marker, or a binary inherited state as honesty or moral worth.

## 5. Extraction and fines transfer resources; consumed costs destroy them

The independent resource ledger has stocks for residents `R`, ruler `U`, and
enforcers `F`. For extraction `x`, fine `f`, wages `w`, consumed enforcement
operations `k`, and consumed participation resources `c`:

```
R_after = R-x-f-c
U_after = U+x+f-w
F_after = F+w-k

TOTAL_after = TOTAL_before-(k+c)
```

`internalExtractionFinesAndWagesAreTransfers` and
`paidResistanceResourceLedger` prove these identities. In this ledger a wage
is received by enforcers and is not also booked as a disappearance of food.
If an implementation instead consumes a public enforcement budget directly,
that is a different recipient/boundary convention and needs its own explicit
accounting test. The ledger does not assert that every resource payment yields
force or that force guarantees deterrence or victory.

`FeasibleSettlement` requires nonnegative stocks and flow amounts, plus:

- `x+f+c <= R`;
- `w <= U+x+f`;
- `k <= F+w`.

These bounds guarantee nonnegative final stocks. They are bounds for this net
settlement, **not proof that an arbitrary ordering of payments is affordable**.
For example, incoming extraction can finance a wage only if it is available at
the payment time in an implementation. `noTreasuryOrReceiptsCannotFundPositivePayroll`
shows that with empty initial ruler stock and no extraction or fine receipts,
feasible positive wages are impossible. A regression shows that merely applying
the arithmetic update without its feasibility precondition can make the ruler
stock negative. Nonnegative consumed costs cannot increase the aggregate total.

Utility opportunity costs and sanctions are not automatically equal to these
material resource outflows. Transfers may change welfare and power despite
conserving the material total. A transfer can reduce one person's utility while increasing another's; neither
utility nor welfare is identified by the stock-conservation identity.

## 6. Relationship to the executable resistance extension

The executable `participation_incentive` in `institutional_lab/resistance.py`
uses a belief distribution over other eligible adults' simultaneous decisions
and computes `p_join-p_abstain`. Its expected success value combines perceived
reform benefit with foregone political rents; learned norms contribute an
expressive term, and expected failure fines are included only when funded
loyal security exists. Those choices can be described using the abstract
marginal-utility equation, but their correctness is **not proved by this file**.

In particular, the executable contest is smooth/stochastic rather than the
three-person deterministic threshold witness. Its beliefs, local observations,
learning, realized costs, security purchases and subsequent political effects
require executable tests. The formal resource ledger also names an enforcer
recipient, whereas a direct consumed-budget implementation may use a different
accounting boundary. Sharing a payoff expression does not make these models
implementation-equivalent. No new inherited resistance trait is needed for the
one-shot utility statements.

## Verification and boundaries

Run the complete checker with the pinned Lean 4.19.0 toolchain:

```sh
PATH=/tmp/lean-4.19.0-linux/bin:$PATH bash lean/check.sh
```

The v0.8 extension compiles as an eighth library. `ResistanceAudit.lean` prints
the proof dependencies for every new named theorem, and `ResistanceRegression.lean`
contains ten additional exact examples. The complete checker passes all **200
named-theorem audit entries** and **22 regressions**, rejecting source proof
escape hatches and dependencies outside the existing standard Lean allowlist
(`propext`, `Classical.choice`, `Quot.sound`). No new custom axioms or
compiler-trust proof dependencies were introduced.

An independent exact-arithmetic interpretation check additionally passed
10,000 `Fraction` participation cases, 1,400 enumerated three-person threshold
profiles and 10,000 feasible resource settlements with fixed seed `8082026`.
Those checks compare the intended arithmetic meanings; they do not execute or
verify the simulator's stochastic resistance mechanism.

A separate executable check, `validation/v08_participation_semantics.py`, does
inspect the resistance forecast implementation. It passes 1,120 exact
Bernoulli-vector/binomial expectation comparisons (`n=0..7` and seven belief
values including 0, 1/2 and 1), 660 contest-function cases, and 423 valid-actor
forecasts with unchanged complete world/RNG snapshots. Additional checks cover
signed success values, fine/affordability bounds, 78 guard-offer counterfactuals
(including 30 unavailable but positive raw joining options), 12 forecasts with
actually funded guards, and 11 rejected invalid inputs. Maximum floating-point
difference from the independent `Fraction` reference is below `2e-15`; the
comparison tolerance is `1e-12`. Its JSON records the checked engine source hash.

This latter check establishes finite tested agreement of the own-action payoff
difference with the abstract expression (selective increment and abstention
sanction zero), not a universal refinement proof. The guard-response heuristic
uses contest probability **at mean support**, which is generally different from
**mean contest probability** under a support distribution; it is not proved to
be an exact joint best response. Its separate forgone joining option is zero
when participation is unaffordable. Paid actors are held fixed in the tested
participation counterfactuals, and those fixtures explicitly remove guard
identities from the supplied peer lists. The public forecast API receives only
a guard count: it cannot infer or filter guard identities itself, and these
checks do not establish a guarantee for arbitrary callers or inputs. The
script's symbol `q` denotes Bernoulli belief, not the positive probability
denominator `scale` in Lean.

The formal statements establish their written propositions under their stated
inputs and definitions. They do **not** certify Python equivalence, probability
calibration, rational expectations, endogenous coalition formation, credible
recruitment promises, successful coercion, regime collapse, invasion resistance,
fixation, an unrestricted ESS, or a real-world institutional ranking. The
supportive and adverse examples are deliberately both retained, so the model
can fairly test conditional claims rather than encode a political conclusion.
