import WaitPlacementSensitivity

open WaitPlacementSensitivity

-- Feasible upper witness exactly at the threshold cannot strictly deter.
example : ¬ (31 * (10000*65079) < 35 * (9297*62000)) := by decide
example : ¬ (31 * (10000*100) < 35 * (9297*95)) := by decide
example : 31 * (10000*100) < 35 * (9297*96) := by decide

-- At 96% eventual placement, the rounded-moment law at the upper endpoint
-- crosses but a matching near-infimum law (whose exact CDF is below 1/3) does not.
example (n d : Nat) (hq : 3*n ≤ d) :
    35 * (96*n) ≤ 31 * (100*d) := by omega

-- No inference from the open-lower guarantee is made at zero placement.
example : ¬ (0 < 0*7) := by decide
example : 10 < 2*6 := open_lower_guarantees 2 5 6 10 (by decide) (by decide) (by decide)
