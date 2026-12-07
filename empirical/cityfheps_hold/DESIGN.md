# CityFHEPS landlord hold clock | frozen design

Study historical official records before this synthetic test. Freeze before
computing model outputs. The historical HRA-145 voucher pays at lease signing
if conditions are met, not up front. It distinguishes signing from actual
move-in and requires refund after a signed non-move. The OSC audit and DSS
corrective plan address improper incentive payments and recoupment procedures,
a separate trigger. Do not equate the triggers, infer repayment from procedure,
or divide case flags by landlords. Record paper/form coding dispute and dates.

Abstract one unit and one prospective occupant. Compare two timing arms with
the same incentive I: signing payment and hypothetical advance. Landlord
opens with W, pays carrying cost K at a hard cutoff iff cash suffices, then
signs iff the unit is still held and the fixed branch permits signing. Only
signed holders enter the move branch. Signing pays I if signed; advance has
already transferred I. If no move follows, all incentive paid is owed back.
For an advance that never signs this is an expressly counterfactual unwind
term, not an interpretation of the original form. The parties see no
future cash at the hold cutoff. Exogenous cash X arrives afterwards in both
arms. A matched early/late collection opportunity determines whether cash
is actually returned by the reporting cutoff. Collection is capped by
outstanding face and then-spendable cash, assuming no fees, priorities,
other creditors, or secured reserves. Funding a hold here is automatic
if possible, not a landlord optimization or contract take-up model.

Integer ticks: W in 0,1,2,4,8; K in 0,1,2,4,8; I in 0,1,3,6; X in 0,1,2,5;
fixed potential branch no_sign, no_move, move; eligible collection clock
by_cutoff, after_cutoff. Enumerate the Cartesian grid and both timing
arms, retain the zero-cost/incentive, ample-cash, exactly funded and
shortfall controls. Publish discrete paired counts and four worked rows;
retain all adverse and zero results. Verify independently with a chronological
ledger, and independently extract the PDF claims. Do not link the simulated
inputs to microdata or the voucher label to an estimated placement rate.

Prediction: an advance enables an extra hold precisely when W<K<=W+I.
In that band it creates a realized incremental move only on the move
branch. On a failure, with timely collection, the unresolved principal
is max(0,K-W-X). With sufficient X but late collection, no principal is
recovered by cutoff despite full liquidity. Where both arms can hold
and sign, moving payment forward leaves the post-signing wallet and
same-clock outcomes unchanged. Nothing about the headline incentive,
a recorded claim, or referrals alone measures cash recovered.
