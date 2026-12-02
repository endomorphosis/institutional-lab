import RemovalRetainedClaim

open RemovalRetainedClaim

-- Equal removal weights, gain and office return; only claim terms vary.
example : gap 4 0 0 3 4 0 4 0 = 12 ∧ gap 4 0 4 3 4 0 4 0 = -4 := by decide
example : gap 4 0 0 3 16 12 12 16 = -4 ∧ gap 4 0 4 3 16 12 12 16 = 12 := by decide
example : gap 4 0 3 3 4 0 4 0 = 0 ∧ gap 4 0 1 3 16 12 12 16 = 0 := by decide

-- Same stay share but forfeiture on exit; no claim compensation.
example : gap 4 0 4 3 16 0 12 0 = -52 := by decide

-- Merely restoring the restraint dividend pays no more than diversion stay.
example (p : Int) : gap 4 0 p 3 16 12 12 12 = -4 := by
  simp only [gap, weighted, Int.sub_zero, Int.zero_mul, Int.add_zero, Int.sub_mul]
  omega

-- At one eighth compliance replacement, exact ties move in opposite directions.
example : gap 8 1 7 3 4 0 4 0 = 0 ∧ gap 8 1 1 3 16 12 12 16 = 0 := by decide
