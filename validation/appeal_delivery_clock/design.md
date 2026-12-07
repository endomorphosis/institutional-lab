# Locked design: favorable order, late implementation

This finite matched assay separates an already favorable order from actual service
restoration and from jurisdictional exit. It compares early versus late delivery
of the same local-only remedy. No new empirical observations, world runs or
calibration parameters enter. Keep all rights, payoffs, approval, underlying
chance of delivery, and the outside offer unchanged across arms.

One resident in A receives a favorable order conditional on extraction at tick 0.
The outside jurisdiction B offers utility 4 and must be accepted at tick 1.
The ordered service gives utility 10 if successfully implemented while still in A.
Remaining with neither service nor accepted B gives utility 0. No other offer,
time discount, cost of waiting, exit option after the deadline, or risk aversion.
One Bernoulli chance p is common to both arms. With early delivery its outcome
is observed before the tick-1 decision; with late delivery it is observed only at
tick 2. At tick 1 in the late arm, take B or irrevocably stay and await outcome.
The order is not portable: leaving foregoes it and the incumbent pays no remedy
outlay for that person. There is no separate appeal or processing cost.
Interpretation depends on this contract, not all remedies.

The incumbent decides before any result, with private extraction gain G.
If the resident exits the owner incurs signed net loss L. If the resident stays
and actually obtains service the owner incurs nonnegative outlay R. Failed or
forgone delivery produces no outlay. No extraction, appeal, move, incremental
utilities, or incremental owner cash in the restraint baseline. Report owner
ties without selection and distinguish conditional-on-extraction outcomes from
what an optimizing owner would choose. Preserve zero-probability branches.

Grid: p in [0,1/4,1/3,2/5,1/2,1], L in [-2,0,6], R in [0,2,6,10],
G in [0,5,6,7,9], late resident tie [exit,await]. Include exact strict reverse
examples (p=1/3,L=6,R=2,G=5; p=1/3,L=6,R=10,G=7), equal cost and p=0
controls, and 2/5 tie. Report both branch decisions, timely/late obtained
service, total achieved remedy, actual exit, expected resident value, and net
owner margin. Favorable order is common in every extraction branch and not
scored as actual service. No invented measurements or policy directives.

Formal target: when late arm opts to take B, expected discipline changes by
p(R-L), with both directions and tie equality derived on a common scale.
When late awaits, expected discipline instead changes by (1-p)L; document
separate sign and identical remedy mass. Prove bounded resident option shift
and exclusive terminal outcomes when expressible. Independent event-level
oracle required; proof is not a Python refinement or welfare theorem.
