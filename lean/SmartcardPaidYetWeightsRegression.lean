import SmartcardPaidYetWeights
open SmartcardPaidYetWeights
example : (1 : Int) + 1 ≤ 2 * 1 ∧ (82 : Int) * 1 ≤ 81 * (1 + 1) :=
  ratio_nine_central_count_bounds 1 1 9 1 (by decide) (by decide) (by decide)
example : 17 * (17+27 : Int) = 44*17 ∧ 17*(17*9+27*1 : Int) = 20*(17*9) := by decide
