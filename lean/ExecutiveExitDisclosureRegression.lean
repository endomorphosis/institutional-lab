import ExecutiveExitDisclosure

open ExecutiveExitDisclosure

example : DollarDisplay 5799664 (127102 * 4563) := by
  unfold DollarDisplay
  decide

example (n : Int) (h : DollarDisplay 5799664 (n * 4563)) : n = 127102 := by
  apply display_unique_count 4563 5799664 n 127102 (by decide) h
  unfold DollarDisplay
  decide

example (u : Int) (h : MillionDisplay 10 u) :
    4081651 < 14581651 - u ∧ 14581651 - u ≤ 5081651 :=
  different_scales_bound 14581651 10 u h

-- Under these conventional display intervals the printed amounts cannot
-- be two roundings of the same number of dollars.
example : ¬ MillionDisplay 10 14581651 := by
  unfold MillionDisplay
  decide
