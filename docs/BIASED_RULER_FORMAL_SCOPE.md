# Actor-specific preference thresholds: formal scope

## Conditional result, not a regime verdict

`lean/BiasedRuler.lean` extends, rather than weakens, the financial-only
`ExitDiscipline` model. It is an exact accounting and best-response result under
stipulated payoffs. It is not a novel general agency theorem, an empirical
estimate of preferences, or evidence that a political system does or does not
satisfy these payoff premises.

For a particular available harmful policy relative to restraint, let:

- `G` be the incremental enterprise pecuniary gain before the exit effect;
- `L` be the **signed** incremental discounted enterprise loss from the entire
  induced exit response, net of replacement, avoided costs, and offsets;
- `alpha` be the acting decision-maker's internalized fraction of those enterprise
  effects, between zero and one;
- `b` be their additional incremental utility from private benefits, assistance to
  relatives, tag/group favoritism, relative advantage in competition, or approval
  of particular departures; these are stipulated utility increments, not genetic
  or ethnographic measurements;
- `s` be additional credible expected personal sanctions, including removal and
  lost future compensation where appropriate.

Every effect is counted **once**. For example, a payment already in enterprise
`G` cannot also be counted as an independent personal benefit without allocating
its two incidences explicitly; a sanction already netted into `L` cannot be
charged again in `s`. Continuation compensation losses cannot appear twice.
Group favoritism, kinship, and competitive advantage may overlap; their labels
do not establish disjointness. No biological process guarantees the signs of
these increments. Ethnicity is not a genetic coefficient, and inclusive fitness
is not interchangeable with utility or ethnic identification.

The actor-specific payoff difference is

`Delta = alpha*(G-L) + b-s`.

Restraint is weakly optimal against this deviation iff
`b <= alpha*(L-G)+s`. Strict inequality strictly favors restraint; equality
allows both choices. For alpha>0 the equivalent exit-loss threshold is
`L >= G+(b-s)/alpha`. For alpha=0, exit losses alone are irrelevant to this
comparison, but credible sanctions can still strictly deter harm. A full policy
menu requires this comparison for **every** available harmful deviation; a
single binary comparison is not a proof of general benevolence.

## Exact representation

An `Actor` stores natural numerator `n` and positive denominator `d`, with
`n<=d`. Lean multiplies the utility comparison by positive `d`, using exact
common-denominator integer units:

`deviation = n*(G-L) + B-S`, where `B=d*b` and `S=d*s`.

Thus `deterrent = n*(L-G)+S`. Integers can represent any finite rational scenario
by common rescaling; no claim of coverage of arbitrary real-valued parameters is
made. Payoff terms are allowed signed values. The additional sanction can be
restricted to nonnegative values in an application; the algebra does not need
that restriction. Runtime and Lean are separate implementations, not a verified
refinement of one another.

## Limit theorem and quantifiers

For any fixed finite integer cap `K`, there exists one admissible preference
bonus `B=K+1` such that **every** actor/mechanism configuration expressed with
one common positive denominator `d` and with total
`deterrent <= K` has a strictly profitable harmful deviation. The same unscaled
type is then `b=(K+1)/d`; varying denominators without a common rescaling would
not establish one fixed unscaled type. The harmful action
must remain available. The type domain must allow that bonus while the proposed
uniform bound remains valid. Therefore no family of such bounded-deterrent
mechanisms can guarantee restraint uniformly over unrestricted additive types.

This is not a statement that every actual ruler chooses harm. It is not a claim
against removing a harmful action from the feasible set, unbounded/otherwise
stronger enforcement, or a verified bounded preference domain. In fact,
`robust_restraint_iff` proves the complementary positive result: for a type class
containing every `B<=Bmax` including `Bmax`, uniform weak restraint against this
policy is equivalent to `Bmax<=deterrent`. If parameters co-vary, the common cap
must still hold over that domain; marginal bounds do not supply it automatically.

The game-theoretic bridge is explicit: if the stipulated payoff difference is a
strictly positive unilateral deviation, the candidate restraint action is not a
best response. Resident responses, policy feasibility, other players' strategies,
and the actual payoff bridge still have to be established in an external game.
No equilibrium-existence theorem or simulator correspondence is claimed.

## Signed exit and agency

The earlier module assumes each exiting resident has nonnegative net financial
value. This extension does not. If departures save more than lost revenue,
`L<0`, increasing those departures can *reward* the acting owner. The verified
exit-comparison theorem makes the sign condition explicit. Approval of out-group
exit is a separate nonpecuniary `B` effect, not an assumption that `L<0`.

A shareholder and an executive have different exposure, private benefits, and
sanctions. The checked example has `G=2,L=10,b=3,s=0`: the full owner restrains
but an executive with zero equity exposure prefers harm. Another checked example
has `s=4>b=3`, which strictly deters that executive regardless of exit loss.
Ownership and delegation do not by themselves establish a common objective.

## Fixed finite departure-feedback limit

A stronger counterexample does not require an unbounded preference class. Let
`m` be incremental exits, `v>=0` the enterprise PV lost per departure, and `b`
the actor's utility benefit per departure. With other private benefit `P` and
sanction `S` fixed, in unscaled units:

`D(m) = alpha*G + P-S + (b-alpha*v)*m`.

If `b>alpha*v`, increasing exit mass **strictly increases** the incentive for the
harmful policy. If `b>=alpha*v` and `alpha*G+P-S>0`, **no nonnegative exit mass**
can deter it. Lean proves this over natural resident counts, with a bridge to
its exact scaled payoff and with every coefficient fixed. For example,
`alpha=1,G=1,P=S=0,v=2,b=3` gives `D(m)=1+m`. The zero-slope case `b=2` also
fails; `b=0` instead lets one departure deter. These are synthetic examples.
For a finite population the impossibility still holds on its feasible subset;
total preference benefits are then bounded as well. We do not infer that a ruler
in fact welcomes any group's departure. In-group assistance and out-group harm
are distinct, and competition could also favor restraint. An endogenous change
in sanctions, private benefits, replacement, or per-person value requires a new
comparison; the constant-coefficient model does not prove invariance of those.

## Illustrative v23 numbers and continuation boundary

With hypothetical `G=1000,L in [1360,1390],s=0`, the unscaled extra-benefit
threshold is `[360,390]` for alpha=1 and `[36,39]` for alpha=1/10. These are
scenario arithmetic, **not measured tolerances for prejudice or kin preference**.
The interval alone does not identify the realized response or individual type.

The continuation lemmas take `continuationGap` as a separately established,
already discounted and scaled payoff difference. If it is bounded by `K` and
immediate temptation exceeds `K`, the deviation remains profitable. Conversely,
sequential restraint requires immediate temptation at most `K`. No discounted
series bound, strategy construction, punishment credibility, or repeated-game
equilibrium is formalized. Do not describe this as a proved folk theorem or a
computed repeated-game threshold.

## Validation

`BiasedRulerAudit.lean` prints axioms for all 19 theorems. Compilation and the
regressions use Lean 4.19.0 and `Std`, without `sorry`, `admit`, custom axioms,
`native_decide`, or external theorem admissions. Dependencies reported are at
most Lean's standard `propext`, `Classical.choice`, and `Quot.sound`. The module is
included in the default Lake build. Shared hypothetical regression values do
not certify a runtime-to-Lean refinement or any real-world payoff equation.
