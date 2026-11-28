import ClaimEventClocks

open ClaimEventClocks

-- Opposite ordering for the two recorded Stumpf actions on one clock,
-- with implementation represented as an inclusive interval where needed.
example : lag (-15) 0 < 0 ∧ (∀ d : Int, 177 ≤ d → d ≤ 200 → 0 < lag d 0) := by
  constructor
  · decide
  · exact (after_all_iff 177 200 0 (by decide)).mpr (by decide)

-- The two Tolstedt clocks are 58 days apart.
example : lag 58 0 = 58 ∧ lag 58 58 = 0 := by
  decide
