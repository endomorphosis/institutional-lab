import BilateralOriginBalance

open BilateralOriginBalance

example (a b : Int) (h : a+b=1) : ¬ (a=0 ∧ b=0) :=
  shared_total_excludes_dual_min a b 0 0 1 h (by decide)

example (x y : Int) (hx : -2 ≤ x ∧ x ≤ 1) (hy : 2 ≤ y ∧ y ≤ 3) :
    2 ≤ 2*x + 3*y ∧ 2*x + 3*y ≤ 11 := by
  have h := outer_enclosure [⟨2, -2, x, 1⟩, ⟨3, 2, y, 3⟩]
    (show -2 ≤ x ∧ x ≤ 1 ∧ 2 ≤ y ∧ y ≤ 3 ∧ True from ⟨hx.1, hx.2, hy.1, hy.2, trivial⟩)
  simp [weighted] at h
  omega
