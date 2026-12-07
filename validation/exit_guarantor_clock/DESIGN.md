# Timely exit bridge with matched liquidity margins (Run459)
One origin A; two residents each with a separate noncompeting admission
to B (resident 1) or C (resident 2). Following extraction at t0, moves yield
each resident a strictly larger private payoff than staying if feasible.
Without extraction both stay by assumption. Resident 1 can fund a deposit
at t1 exactly when liquid. C closes at t2 inclusive. Resident 2 pays by C's
deadline if liquid; a center at B can send a fully prefunded, precommitted
deposit bridge only after resident 1 actually completes the move. The
bridge is directed to C, activated only for an otherwise unfunded resident,
and entirely outside A's accounts. Same offers, no capacity displacement,
and no feedback of future C moves onto B. Compare arrival t2 vs t3; a late
authorization expires unused and does not change A's payoff. Explicit event
order: B payment t1, bridge received at the relevant time, C pays at t2.
This isolates eligibility tied to a first completed move; it does not model
first mover altruism, guarantor costs or enforcement failures.

Only the joint pre-bridge liquidity distribution changes. Grid p1,p2 in
{1/4,1/2,3/4} and low, independent, high joint liquid mass (Fréchet bounds
with exact rational probabilities; duplicates, if any, are labeled).
Signed net incumbent loss per departure L1 in {2,4}, L2 in {-4,0,4}; gain
from extraction G in {1/4,3/4,1,3/2,2,5/2,3}. No subtraction of deposits
or double count of generated authorizations in the incumbent's ledger.
Predefine G minus expected net departure loss as extraction margin; strict
positive extracts, strict negative restrains, equality explicitly a tie.
Keep both margins and signed per-resident losses when comparing.
Report early-vs-late determined departures and strict behavior switches,
including adverse/zero effects and robust/ambiguous signs over admissible
dependence at fixed marginals. The extra departure is possible only in the
first-liquid/second-illiquid cell. Test all four states even when mass zero.
Every probability, cost and timing premise is synthetic. No real benefit,
migration, or institutional calibration claim. For a real comparison,
joint verified funds, completion triggers, receipt-ready bridge availability
and the actual recipient-specific net revenue effects must be measured.
