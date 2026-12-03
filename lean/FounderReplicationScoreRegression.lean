import FounderReplicationScore

open FounderReplicationScore

-- A negative pooled numerator can coexist with a positive seed-block
-- numerator. These are illustrative integers, not simulation measurements.
example : pooled [-5, 2, 0] < 0 ∧ (2 : Int) ∈ ([-5, 2, 0] : List Int) := by decide

-- An exit-relative advantage can coexist with a worse exit-on level:
-- neo 8 → 9, rival 3 → 5, hence the difference in changes is negative.
example : (9 - 8 : Int) - (5 - 3) < 0 ∧ (9 : Int) > 5 := by decide
