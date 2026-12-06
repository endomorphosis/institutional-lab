import MixedExitRegret

open MixedExitRegret

example : worst 1 3 3 1 = 3 := by decide
example : worst 1 3 19 0 = 19 := by decide
example : 19 * 3 ≤ 4 * worst 1 3 14 5 := by
  exact any_denominator 1 3 14 5 19 (by decide)
example : worst 0 3 3 0 = 0 := by decide
example : worst 0 0 10 10 = 0 := by decide
