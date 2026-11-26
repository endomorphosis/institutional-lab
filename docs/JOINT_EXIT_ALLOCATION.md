# Joint admission capacity and signed exit-loss certificates

An individually affordable, attractive destination is not enough if several
residents compete for the same admission slot. The signed-loss theorem also
requires a jointly feasible departure set. This bounded executable model makes
that allocation assumption inspectable before drawing an owner-incentive
conclusion.

Run `python3 -m institutional_lab.joint_exit_examples` to reproduce
`validation/joint_exit_allocation/report.json`. Five cases are **constructed
witnesses**, not a fitted population or new empirical findings. Earlier models,
theorems and reports are unchanged.

## Inputs and exact scope

Each resident has a unique ID, a signed integer net owner loss, and a list of
eligible destinations. Each destination has a nonnegative integer slot capacity.
A feasible allocation assigns each resident at most once, only to an eligible
destination, and never exceeds a destination's capacity. The API supports up
to64 residents and8 destinations, each with capacity at most64. Losses are exact
common-denominator units bounded in magnitude by one billion.

The eligibility graph must already encode affordability, preference, permission
and admission eligibility for the specific policy comparison. Slots must be
simultaneously available, not double-counted across destinations or policies.
The graph does not infer those facts. Unique IDs are checked, but whether IDs
refer to real distinct people remains a data responsibility.

This is unit-demand bipartite allocation. It does not handle all-or-nothing
households, pair complementarities, shared resources beyond destination slot
counts, destination-dependent owner losses, strategic admissions or changing
eligibility after other moves. A static edge cannot stand in for a conditional
promise that becomes unfunded when another resident moves.

## What is computed and certified

For every feasible exact exit count k, the output gives minimum and maximum
aggregate signed owner loss over all admissible assignments, plus attaining
assignments. It also finds the maximum feasible count K. All counts0..K are
feasible because deleting assignments preserves feasibility.

The solver uses integral min-cost flow:
source→resident capacity1 with signed loss as cost;
resident→eligible destination capacity1;
destination→sink with slot capacity.
Negating costs gives maximum loss. Successive shortest augmenting paths preserve
minimum cost at each count. The retained cases include a rerouting example that
cannot be solved by permanently fixing the first available slot.

Certificates can be checked **without running that optimizer**:
- primal assignments establish feasibility, exact count and attained loss;
- node potentials make every residual reduced cost nonnegative, ruling out a
  negative-cost circulation and certifying optimality at that fixed count;
- a source/sink cut with capacity K, together with a K-person assignment,
  certifies maximum cardinality.

The verifier reconstructs residual arcs from the supplied assignments and
original inputs. It checks minimum and maximum certificates separately, using
negated costs for the maximum. Potentials are exact integers, not tolerances or
floating optimization results. Malformed/tampered certificates are rejected.
This is a mathematically justified Python certificate scheme, **not** a Lean
refinement of the flow implementation or empirical validation of the inputs.

## Allocation can change the incentive conclusion

The owner payoff law remains baseline + extraction gain - incremental net loss.
At a specified exact exit count, minimum loss covering gain guarantees weak
restraint for every feasible allocation. Maximum loss below gain implies strict
extraction preference for every allocation. Intermediate cases require an
allocation rule or more information.

| Constructed case | Total slots | Maximum exits | Loss range at maximum count | Gain | Conclusion |
|---|---:|---:|---:|---:|---|
|Losses+5/-10, one shared slot|1|1|[-10,5]|3|Allocation-dependent|
|Same residents, two shared slots|2|2|[-5,-5]|3|Extraction strictly preferred|
|Three residents can only use A; A has1 slot, B has2|3|1|[4,9]|6|Allocation-dependent|
|Flexible A/B resident+4, A-only resident+7|2|2|[11,11]|10|Weak restraint for every maximum allocation|
|Losses4,7,9 with two jointly usable slots|2|2|[11,16]|10|Weak restraint for every maximum allocation|

The first case has the same exit count and capacity under both incentive
outcomes. It therefore cannot be resolved by observing a count alone. The
second connects to the signed-loss reversal: expanding capacity need not
strengthen discipline when additional departures save the owner money.
The third shows why summing destination capacities is not a joint-feasibility
test. The fourth requires rerouting the flexible resident to B.

## Maximum cardinality is not an observed response rule

K is an upper bound on feasible departures, not a prediction that K people
will leave. Even a rule that fills every immediately usable empty slot need
not maximize count: assigning the flexible resident to A can strand the A-only
resident while B stays empty. An exchange would be needed.

The example classifications explicitly **assume maximum-cardinality departure**.
For the fifth case, all maximum allocations discipline the owner, but a
one-person or zero-person response need not. If any feasible count is allowed,
k=0 is available and has loss0; positive extraction gain then cannot be
universally deterred solely by a capacity upper bound. The full count frontier
is retained precisely to avoid confusing available capacity with realized
incremental response.

This work does not choose an admission priority, lottery, matching preference
or strategic equilibrium. Those behavioral rules can select different points
inside the certified feasible ranges and need separate evidence.

## Toward a fair empirical test

An empirical adapter would need linked resident IDs, jointly measured admission
capacity/eligibility, a supported incremental-departure rule, and net owner-loss
estimates with replacement and avoided costs included. The current output
identifies which conclusions would be robust to allocation uncertainty **if**
those inputs and the specified exit count were justified. No real population
or empirical confidence set is supplied here.

Tests enumerate small eligibility graphs and all their assignments, compare
signed extrema, check larger randomized graphs and the maximum supported size,
verify input/order invariance, reject malformed inputs/certificates, and
reproduce the retained witnesses. No causal institutional effect, welfare
ranking or evolutionary stability claim is made.

[Explicit admission-policy comparison](JOINT_ADMISSION_POLICIES.md) applies
fixed serial priority and an exact uniform random-order lottery to the same
feasible graph. It shows why maximum feasible count and rule-produced departure
count can differ, without changing simulator admission behavior.

A separate [integer route diagnostic](INTEGER_ROUTE_CIRCULATION.md)
uses unlinked endpoint stocks and an exact total of movers. It shows
when a fractional route model can reverse a threshold conclusion
under synthetic direction-dependent weights.
