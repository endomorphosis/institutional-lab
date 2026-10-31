# V18 separate certified stability boundaries

This new package leaves `institutional_lab_v17` unchanged. Run `bash check.sh`
(or `bash v18_formal/check.sh` from its parent). Lean 4.19.0 + Std; no mathlib.

## Verified output

* **37 named Lean theorems** (35 distinct new-layer results plus two
  explicitly reused v17 arithmetic lemmas), every one audited in `Audit.lean`/`audit.log`.
* **17 Lean regression examples**, including a generic bounded-tail instantiation.
* **16 Python tests**, including **8,484** finite-tail checks
  (1,524 fixed-envelope, 6,096 linear-envelope, 864 constructive-cutoff tails),
  plus 218 cutoff, 48 survival-modulus and 160 coefficient-split checks.
* No added axioms, `sorry`, proof bypass or floating-point certificate arithmetic.
  Standard logical axioms shown by Lean: propext, Quot.sound, Classical.choice.

## What this adds

### Finite unilateral regret, Nash and ESS

`regret` computes the maximum of zero and all listed payoff improvements.
`regret_bound_iff` proves the computed result bounds every listed improvement;
`zero_regret_iff` establishes the exact zero criterion. Full-action Nash requires
an **explicit completeness premise**: every admissible action's payoff must occur
in the checked list. For a multiplayer game this condition must hold for each
player with opponents fixed. A neutral symmetric game is Nash but not ESS.
A numerical counterexample proves an omitted profitable move can defeat an
otherwise zero-regret screen. These results do not certify stochastic sample
means as true expected payoffs or certify arbitrary policy search as complete.

### Discounted deviation certificate

Let two arms' period rewards both lie in a common interval [lo,hi], whose width
is `cap` in integer reward units. Let discount = a/b, 0 <= a < b, and the already
established prefix gain be g/q. Tail begins at period H. The check

```
q*b*cap*a^H < g*b^H*(b-a)
```

is exactly `prefix gain > cap * discount^H / (1-discount)`.
The geometric identity and list-weight bound prove this margin defeats **every
finite continuation** of bounded adverse rewards, not just sampled tails.
`discounted_profitable_all_finite_tails` is the denominator-cleared theorem.
No infinite real series, convergence theorem, or probability space is silently
imported. Passing to an infinite discounted sum still requires the standard
convergence/limit bridge, not formalized here. Expected payoff claims additionally
need a validated expected-prefix calculation or statistical error allowance.

`certificate_bridge.py` uses Fraction, scales prefix and reward width to common
integer units, and emits the theorem's parameters. This Python-to-Lean parameter
mapping is tested, **not itself formally verified**. Positive q, positive b and
strict a<b are needed for the intended rational interpretation. Runtime q=1
because the common reward-unit scaling clears the prefix denominator.

**Crucial refusal:** absent explicit bounds the runtime emits `not_certified`.
It always reports `reward_contract_verified_against_simulator: false`.
A bound observed in a finite run is not a bound on future execution. In
particular this module does **not** assume unbounded bank balances, capital
gains or owner terminal payoffs are bounded. Use bounded physical per-period
flows with a proved cap, a separately stipulated bounded utility, or prove a
growth-rate bound strong enough for discounting before applying this result.
Clipping utility changes the objective and must be disclosed, never hidden.

### Conditional viability

The actual transition here is explicit:
`food' = food+harvest-cost`, `population' = population+births-deaths`.
Nonnegative food budget and births >= deaths preserve positive population and
nonnegative food, and induction extends this to all times **if the rules ensure
those inequalities at every step**. Resource abundance alone does not prevent
extinction. This neither proves the current ABM satisfies replacement nor repairs
its stochastic closed-population extinction mechanism.

### Endogenous barrier choice

In the declared toy owner choice, open extraction loses exit value E; blocking
pays barrier cost C plus separately counted sanction S. Blocking is strictly
preferred iff E > C+S. Larger credible-exit losses can therefore create stronger
incentives to block exit unless costs/sanctions offset them. This is a specified
one-period incentive game, not a derived political equilibrium or empirical
estimate. Legality, enforcement credibility, resident counteraction, coalitions,
asset pricing and long-run rule commitment remain missing mechanisms.

### Absorption versus survivor conditioning

For the exact two-state killed chain (live -> live a/b, live -> dead (b-a)/b,
dead absorbing), mass balance is verified; stationary live mass must be zero
when a<b. With 0<a<b, finite survival is positive and strictly contracts at
every step. The conditional live-state distribution is trivially concentrated
on the single live state; that interpretation is described, not a general QSD
existence theorem. These results **do not formalize almost-sure absorption** or
map the ABM to a finite Markov kernel. They prevent confusing persistent
survivor composition with positive unconditional stationary population.

## Integration contract

Keep this layer separate from the frozen historical model. Import/copy into a
new version, retain the explicit conditional labels, and run both old and new
checks. The new counts supplement, not replace, the v17 theorem/test counts.
No assertion that an institutional regime is ESS, socially desirable, or stable
against all political innovations follows from these narrowly scoped proofs.


## Linear-growth extension (owner-flow candidate bound)

`LinearTail.lean` removes the need for a **constant** reward cap. For an adverse
reward-difference envelope `A+B*t` with nonnegative A,B and discount δ=a/b<1,
the exact all-finite-tail bound beginning at H is

```
δ^H * ((A+B*H)/(1-δ) + B*δ/(1-δ)^2).
```

The numerator theorem `linear_weighted_bound` is proved by induction using an
exact coefficient identity. `linear_discounted_profitable_all_finite_tails`
then establishes a positive margin against every linearly bounded finite list.
The runtime `linear_discounted_certificate` emits the cleared integer check:

```
q*b*a^H*((b-a)*(A+B*H)+a*B) < g*b^H*(b-a)^2.
```

The width is the **adverse difference between arms**. If each arm's signed flow
is within `±(I+G*t)`, the safe difference width is `A=2I, B=2G`, not I,G.
If gross credit and debit flows are instead bounded by `M*(I+G*t)`, use
`A=2*M*I, B=2*M*G` (plus any separately bounded external or nonphysical flows).
A bounded period operation/receipt multiplicity M must be proved, not inferred
from aggregate conservation alone: the same conserved unit can circulate
repeatedly and contribute multiple gross receipts in one tick.

### Required runtime obligations—not discharged by this package

1. Define an aggregate physical inventory including every relevant compartment;
   establish initial inventory <= I and each tick's net additions <= G.
   Internal transfers cancel; production, regrowth and external inflows require
   proved bounds. `inventory_linear_bound` proves the resulting `I+G*t` bound
   **conditional on these exact premises**.
2. Establish nonnegative physical stores and feasibility of all debits; account
   for creation/destruction, resource conversion units and update order.
3. Enumerate repeated gross receipts, payouts, financing, issuance, refinancing,
   taxes, bond/service payments and capital transactions counted by the owner
   objective. Prove an actual per-period multiplicity bound or a separate
   envelope for each category. Conservation of net inventory by itself does
   **not** bound notional receipts or arbitrary capital gains.
4. Show the measured owner reward equals the bounded signed flows, or bound
   all omitted objective terms. A terminal asset valuation requires its own
   bound and discount timing; do not silently replace the objective or clip it.
5. Establish the prefix payoff gap under the same timing, units and objective.
   Sampled mean gaps require their own statistical uncertainty treatment.

Only after these bridges are independently audited may a conditional envelope
be promoted to an executable-model certificate. The runtime always leaves
`reward_contract_verified_against_simulator` false; this function cannot verify
source-level ledger invariants.

Linear growth is mathematically compatible with discount summability, so
unbounded bank stocks alone do not make the task impossible. **Lean here still
proves all finite continuations, not real-series convergence.** A theorem
passing the uniform finite bound to an actual infinite discounted value remains
outside this Std-only formalization.

One deliberately illustrative test uses H=12, δ=9/10, prefix gain 100,
A=2000,B=20: it correctly returns `not_certified`. Those are test parameters,
not audited v17 physical caps or empirical owner returns. The criterion can
remain inconclusive at a short horizon even when the envelope is valid.


## Constructive rational tail decay (additional limit boundary)

`RationalTailDecay.lean` now proves the following exact quantified result:
for natural A,B,K and 0 <= a < b, **there exists H such that every finite
adverse-reward tail starting at H, bounded by A+B*t, is strictly below 1/K**
when K>0. No observed cutoff or floating-point search is used in this proof.
Writing D=b-a, the explicit conservative witness is

```
C = D*A + a*B + 2*D*B*(a+1)
m = (a+1)*(K*b*C+1)
H = 2*m.
```

The proof splits the geometric factor into two halves, absorbs linear growth
using a Bernoulli-type bound, and applies a constructive rational geometric
cutoff. `uniform_finite_linear_tail_small` proves the denominator-cleared bound
`K*b*a^H*weighted a b rs < b^(H+length(rs))` for **every** admissible finite
list. Zero discount and zero envelope are covered. The bound may be extremely
conservative and is not intended as a practical simulation horizon estimate.

This is a uniform rational epsilon-tail / Cauchy-type certificate. It does not
construct real numbers, prove their completeness, construct an infinite series
value, or formalize a probability space. The standard passage from such bounds
to a real infinite discounted limit is now isolated at that representation/
completeness bridge, rather than left at an unsupported assertion that linear
rewards decay under discounting. Mapping an actual owner reward to this envelope
still requires every runtime obligation above.

`survival_rational_tends_zero` separately proves `∀ K, ∃ n, K*a^n < b^n`.
For positive K this gives a constructive rational tendency to zero for a killed
chain's stipulated survival ratio. It is **not** almost-sure extinction of the
ABM: probability continuity, the survival recurrence and executable semantics
remain separate obligations.

Seven genuinely new named theorems are added by this extension. Two supporting
lemmas in `GeometricCutoff.lean` are copied from frozen v17
`lean/AbsorptionBounds.lean` with namespace changes and provenance comments;
they are audited here but **not counted as new mathematical results**. No
unpackaged v17 import, mathlib installation or preexisting `.olean` file is
required. `check.sh` rebuilds all four source modules from `.lean` files.
