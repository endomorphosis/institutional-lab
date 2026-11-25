import CmtoDestination

open CmtoDestination

example : 246 ≤ 246 ∧ 246 ≤ 532 := cmto_other_to_high_bounds 246 468 286 0
  (by decide) (by decide) (by decide)
example : 246 ≤ 532 ∧ 532 ≤ 532 := cmto_other_to_high_bounds 532 182 0 286
  (by decide) (by decide) (by decide)
example : ¬ (245 + 469 + 287 + (0 : Nat) ≤ 1000) := by decide
