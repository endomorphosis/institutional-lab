# Reproductive ecology: conditional formal results

## Scope and proof status

`lean/ReproductiveEcology.lean` introduces exact analytical models, with an axiom
audit and executable regression cases. These are conditional mathematical results,
not an assertion that the full simulation implements a demographic theorem, that
any human population has a particular genotype, or that a government is an ESS.

The models use integer-scaled probabilities or payoffs. Comparing two numerators
requires a common positive denominator. A payoff unit must have the same meaning
on both sides of an inequality. Food, money, subjective preference, survival,
number of births, mature offspring, and long-run allele growth are **not**
interchangeable quantities.

## 1. What evolutionary stability means here

For a symmetric two-strategy game, write:

- RR: resident payoff against a resident.
- MR: mutant payoff against a resident.
- RM: resident payoff against a mutant.
- MM: mutant payoff against a mutant.

A resident resists the specified mutant in the standard ESS sense if:

**RR > MR, or RR = MR and RM > MM.**

`PairESS` implements both conditions. Ignoring the second condition would
misclassify first-order ties. Complete ties are neutral, not strict ESS. In a
population with mutant mass m out of scale s, the exact resident-minus-mutant
payoff numerator is:

**(s − m)(RR − MR) + m(RM − MM).**

`mixtureGapDecomposition` proves the identity. The theorem
`secondConditionGivesPositiveMixtureGap` handles the first-order tie correctly.
`strictGapSurvivesBoundedMutantMass` gives the exact finite-invasion bound. A rare
mutant can fail even when a sufficiently large coordinated invasion succeeds.

`RestrictedESS` quantifies over a declared strategy set. A strict symmetric Nash
resident satisfies this restricted condition. When every represented pure alternative has strictly lower payoff against the
resident in a complete finite matrix, linearity also rules out a profitable
mixture of those alternatives. Pairwise ESS checks involving first-order ties
need additional care for mixtures. Neither check covers unrepresented strategies,
conditional policies, co-invading coalitions, changing environments or mutations
in the rules themselves. A fixed pairwise payoff matrix is a deliberately small
analytical surrogate; ecological resource feedback and age-structured genetic
transmission require additional invasion analysis.

Regression matrices include coordination (two pure stable states),
anti-coordination (mutual invasion, no pure ESS), dominance, neutral ties, and the
strict second-condition case. The interior-composition theorems also verify the zero-payoff-gap mixture for
mutual invasion, with mutant fraction −firstGap/(secondGap−firstGap).
Anti-coordination may admit a mixed ESS; absence of a pure ESS is not absence of
every stable composition. This identity alone is not a stochastic convergence proof.

## Parameterized ecological-restraint game

A concrete analytical game connects ecological externalities to invasion. Let R
restrain harvest and D overharvest. Each R produces shared ecological benefit b
and pays reproductive-value cost c. D receives private gain g. Against R, D loses
penalty p and R pays enforcement cost k. A common baseline u gives the matrix:

| Actor / partner | R | D |
|---|---:|---:|
| R | u + 2b − c | u + b − c − k |
| D | u + b + g − p | u + g |

All quantities are in the **same hypothetical reproductive-value units**.
Environmental benefits have already been translated into that payoff unit by
assumption. This is not a fitted transformation of simulation food into fitness.
There is no assumption that actual authorities supply costless or universal
penalties: k is paid only in the interaction where enforcement occurs. The
penalty p is an effective fitness loss, not a fine transferred to R; a transfer
would need to appear in R’s payoff. There is no standing monitoring cost in this
small game. Detection probability can be absorbed into expected p and k only
under an explicitly specified expectation model. A common
baseline can keep all payoffs nonnegative without changing their differences.
If an implementation instead clips negative fitness, applies a nonlinear
food-to-fertility map, or pays enforcement costs through third parties, this
particular threshold need not remain valid.

The derived first invasion gap is b − c − g + p. The second ESS gap is
b − c − g − k. For nonnegative penalties and enforcement costs, restraint is an
ESS against D **exactly when b + p > c + g**. Equality fails the second condition,
so weak non-invasion at first order is insufficient.

Three checked parameter changes demonstrate different outcomes:

- b=3, c=2, g=2, p=0, k=0: overharvesting invades restraint.
- Same b,c,g with p=2,k=1: both pure states are ESS (bistability). Enforcement
  supports a restraint resident but does not let a rare restrainer invade an
  overharvesting resident.
- b=6,c=2,g=2,p=0,k=0: ecological return is sufficient for restraint without
  enforcement, and the overharvesting pure resident is invadable.

The first two are not evidence that enforcement guarantees a sustainable society.
Real ecological benefits, who bears enforcement costs, state capacity, resource
stocks, and reproduction can change the assumed payoffs over time. The game
makes those needed conditions visible rather than assuming a political winner.

## 2. Assortment and costly cooperation

The explicit linear approximation is:

**advantage numerator = association × benefit − scale × cost.**

The positive threshold is therefore association × benefit > scale × cost.
Zero association and a positive cost give a negative advantage in this stated
approximation. The association parameter is an interaction correlation, not an
ethnic category or mere equality of a visible tag. This result does not assert
that all inclusive-fitness effects are described by this linear expression, or
that state policies inherit like biological organisms.

## 3. Fertility, investment and mate choice

The one-cohort mature-offspring numerator is births × survival probability
numerator. More births need not produce more mature offspring: 8 births at 0.2
survival yield 1.6 expected mature offspring, while 3 at 0.8 yield 2.4. Holding
birth count fixed, increasing survival cannot reduce this expectation.

This is an **accounting threshold**, not an optimal life-history theorem. It does
not include age at reproduction, reproductive value, future reproduction,
intergenerational environmental effects or density feedback. Faster reproduction
can have a growth-rate advantage even at equal lifetime offspring counts. These
omissions prevent labeling a fertility phenotype an ESS from birth count alone.

An additional concurrent pair bond has an explicit net reproductive-value gain:

**mature-offspring benefit − displaced care − search cost − maintenance cost.**

It is favorable only if its benefit exceeds the combined costs, in common units.
This does not assume that all people seek multiple partners or that status yields
unlimited partner availability. The acceptance × offspring-value counterexample
shows why a higher-value partner preference can lose if acceptance becomes too
unlikely. Mutual consent, matching, finite resources and capacity must still be
implemented in the simulation; this algebra cannot substitute for those rules.

The terms r/K, hypergamy and bigamy are not human genetic types in these proofs.
The formal objects are explicit fertility/survival quantities, conditional mate
choice, and the marginal cost and benefit of concurrent bonds.

## 4. Renewable and exhaustible resources

The uncapped accounting transition is:

**next stock = stock + realized regeneration − harvest − loss.**

`renewableLedger` proves conservation. Stock is nondecreasing exactly when harvest
plus loss does not exceed realized regeneration. Nonnegative next stock requires
harvest plus loss no greater than stock plus regeneration. Overharvest depletes
stock. When regeneration is capped by carrying capacity or depends on stock, the
quantity in these equations must be **realized regeneration after those rules**,
not an unconstrained nominal growth rate.

For a finite resource, next stock = stock − extraction. With nonnegative
extraction the resource cannot regenerate. The cumulative ledger implies total
extraction cannot exceed initial stock while remaining stock is nonnegative.
Constant positive extraction cannot persist beyond that finite budget. This is
not a theorem that every extracting society collapses: substitution, trade,
recycling, migration, technology or a transition to renewable inputs can alter
its dependence on that resource. Such mechanisms must be stated separately.

## 5. Levels of selection and failure

An individual lineage can gain while kin persistence and social resources decline.
`multilevelObjectivesCanConflict` supplies a concrete logically consistent
counterexample. No aggregation theorem converts individual reproductive success
into socially sustainable outcomes.

`ViableResident` is only a one-period mature-births-at-least-adult-deaths check.
It is not a full demographic viability certificate. The extinction regression
emphasizes that equal failure of resident and mutant does not establish a viable
stable strategy. In stochastic finite populations, non-detection of invasion is
also not a proof of neutrality or ESS.

## Runtime arithmetic boundary

`boundedRegrowth` formalizes min(rate, capacity − stock, floor(stock × fraction))
with an exact rational numerator and denominator. Its bounds prove that stock
cannot exceed capacity, growth cannot exceed the rate cap, and zero stock or
full-capacity stock has no growth. `protectedHarvest` formalizes the runtime
minimum of requested harvest and stock above a reserve, proving no overdraft and
a remaining stock of at least min(previous stock, reserve).

Python converts the configured fractional value through `Fraction(str(value))`
and floors the resulting exact rational product. This matches the explicit
decimal-rational semantics used by the verification assay. The audit covers zero,
full capacity, no growth, rate and capacity caps, and fractions 0, 0.1, 0.125,
0.2, 0.25, 0.3, 0.5 and 1. It also checks the actual Python payoff classifier
against independent rational arithmetic and the resource-restraint threshold.
The bridge covers these equations and tested cases, not the entire kernel.

## Verification

The new source, audit and regressions are wired into `lean/check.sh` and the
pinned Lean 4.19.0 Lake build. All named statements have individual axiom audits.
No new axioms, admitted proofs, native-decide escape hatch or whole-program
refinement claim is introduced. See the release validation record for final
counts and results after integration.
