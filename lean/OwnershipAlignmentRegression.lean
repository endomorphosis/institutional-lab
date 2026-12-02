import OwnershipAlignment

open OwnershipAlignment

-- Integer payoffs here are scaled by four.
example : -4 + aligned .cba 0 1 2 (-6) 2 10 = -14 := by decide
example : -4 + aligned .abc 0 1 2 (-6) 2 10 = 18 := by decide
example : ∀ p : Alignment, -14 ≤ -4 + aligned p 0 1 2 (-6) 2 10 ∧
    -4 + aligned p 0 1 2 (-6) 2 10 ≤ 18 := by
  intro p
  have h := sharp_sorted_bounds p 0 1 2 (-6) 2 10 (by decide) (by decide) (by decide) (by decide)
  change -10 ≤ aligned p 0 1 2 (-6) 2 10 ∧ aligned p 0 1 2 (-6) 2 10 ≤ 22 at h
  omega
