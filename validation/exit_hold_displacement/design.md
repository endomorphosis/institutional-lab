# Frozen design: fixed-capacity fallback hold and reoffer

Extend Run450 with two prospective leavers X and Y in incumbent A, one seat
each in B and C, and no departures under restraint. The risk-neutral incumbent
commits before the offers and private extraction gain is 27/4 in every row.
Under extraction X values B at 4 and C at 10 over staying. C is an exclusive
offer to X that arrives at tick 1 with known p in {0, 1/4, 2/5, 1/2, 3/4, 1}.
Y can only use B, gets positive benefit and accepts whenever the reoffer
is usable, with no second chance after their inclusive deadline d in {0,1,2}.
There is no downstream queue, price, deposit, discount, repeated migration,
or seat creation. Owner losses for X→B and X→C are 4 and 8. Vary Y→B loss
in {3,0,−3} retaining signed netting; none is a resident welfare value.

In the short arm X can accept B irreversibly at tick 0 or irrevocably decline
and wait for C. At p=2/5 use accept primarily and preserve alternate wait.
Declining releases B at tick 0. In the hold arm X has a binding fallback at
zero cost while staying eligible for C at tick 1. X chooses to hold at tick
0, retaining B when C does not arrive and switching to C otherwise, at
which instant B releases. If p=1 the hold is a weakly optimal tie against
waiting without a fallback and remains the primary rule; report the
wait-on-indifference variant so a valueless hold is not treated as necessary.
At p=0 waiting without a fallback is strictly worse than accepting/holding.

A release from either arm is offered to Y after the very same fixed lag
l ∈ {0,1}. Reoffer at d is feasible. A missed reoffer expires and the seat
is vacant at the end; it is not retroactively matched. Count X and Y once
each only after the outcome, never count a temporary hold as a second
departure. Record date of release, attempted reoffer time, routes, vacant
seat, owner margins, and exact expectations. Report all p/d/l/loss and both
ties (216 matched rows). Preserve p=.5,d=0/1,l=0 and the p=.5,d=1,l=1
contrast, Y-loss zero case and signed-loss reversal. A source may validate
a procedural hold-to-switch transition, not this model's inputs or impacts.
