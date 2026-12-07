import FedrampReusePanel
open FedrampReusePanel

example : witness true true (some 6) 6 := equality_witnesses _
example : ¬ witness true true none 6 := blank_never_witnesses _ _ _
example : ¬ witness true true (some 6) 7 := by simp [witness]
example : (821 : Int) - 826 = -6 + 1 := net_fall_can_have_addition.1
