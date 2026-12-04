import RemovalDividendCoupling
open RemovalDividendCoupling

-- Denominator 12 represents both endpoints, the tie, and independence exactly.
example : JointLaw 12 6 6 0 ∧ JointLaw 12 6 6 6 := by
  exact endpoints_attainable 12 6 6 (by decide) (by decide)

example : gap (-24) 12 0 = -24 ∧ gap (-24) 12 6 = 48 := by decide

example : JointLaw 12 6 6 2 ∧ gap (-24) 12 2 = 0 := by
  constructor
  · exact (joint_law_iff_bounds 12 6 6 2).mpr (by decide)
  · decide

example : JointLaw 12 6 6 3 ∧ gap (-24) 12 3 = 12 := by
  constructor
  · exact (joint_law_iff_bounds 12 6 6 3).mpr (by decide)
  · decide
