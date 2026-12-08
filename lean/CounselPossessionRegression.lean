import CounselPossession

-- District Court judgment versus coded possession, in percentage points.
example : ((17 : Int) - 75) - (34 - 62) = -30 := by decide

-- Housing Court complaint-only point contrasts. The writ gap's
-- four-rate rounding band reaches zero, unlike the judgment gap.
example : ((32 : Int) - 27) - (74 - 66) = -3 ∧
          ((29 : Int) - 23) - (74 - 66) = -2 := by decide

example : (0 : Int) ≤ -4 + 4 :=
  (CounselPossession.touching_zero_does_not_certify_strict (-4) rfl).2
