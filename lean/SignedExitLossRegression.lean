import SignedExitLoss
open SignedExitLoss

private def people : List Resident := [⟨5⟩, ⟨-10⟩]
private def small (r : Resident) : Bool := decide (0 < r.contribution)
private def large (_ : Resident) : Bool := true

-- Both entries are distinct; widening eligibility adds a negative net loss.
example : count small people = 1 ∧ count large people = 2 := by decide
example : loss small people = 5 ∧ loss large people = -5 := by decide
example : extractReturn 100 3 small people = 98 := by decide
example : extractReturn 100 3 large people = 108 := by decide
example : extractReturn 100 3 small people < 100 ∧
    100 < extractReturn 100 3 large people := by decide

-- An existing negative entry does not obstruct monotonicity when only a
-- positive entry is added.
example : loss (fun r => decide (r.contribution < 0)) people ≤ loss large people := by decide

-- Exact-count signed lower bound is valid; substituting a LOWER count is not
-- sound when its multiplier is negative.
example : (-20 : Int) ≤ loss large people := by decide
example : ¬ ((1 : Int) * (-10) ≤ loss (fun _ => true) [⟨-10⟩, ⟨-10⟩]) := by decide
