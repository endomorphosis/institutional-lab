import CaseListEvidence

open CaseListEvidence

-- Same August complement, different hidden service assignments.
example : completion (529 - 83) 0 0 := (completion_iff _ _ _).2 (by decide)
example : completion (529 - 83) 446 0 := (completion_iff _ _ _).2 (by decide)
example : completion (529 - 83) 446 446 := (completion_iff _ _ _).2 (by decide)
example : ¬ completion (529 - 83) 446 447 := by rw [completion_iff]; decide

example : (2296 : Int) - 2165 = 135 + (2177 - 2172) - (16 - 7) := by
  exact vintage_bridge 2172 2165 2177 135 2296
