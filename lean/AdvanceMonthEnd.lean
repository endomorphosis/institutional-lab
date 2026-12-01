import Std

namespace AdvanceMonthEnd

theorem sum_upper (sites : List Nat) (stock peak : Nat → Nat)
    (h : ∀ i ∈ sites, stock i ≤ peak i) :
    (sites.map stock).sum ≤ (sites.map peak).sum := by
  induction sites with
  | nil => simp
  | cons i tail ih =>
    simp only [List.map_cons, List.sum_cons]
    exact Nat.add_le_add (h i (by simp)) (ih (by
      intro j hj
      exact h j (List.mem_cons_of_mem i hj)))

/-- If all site peaks occur on the same observation date, their sum is attained
    and is an upper bound on every observed aggregate. -/
theorem simultaneous_peaks (sites : List Nat) (stock : Nat → Nat → Nat)
    (peak : Nat → Nat) (common : Nat)
    (bounds : ∀ t i, i ∈ sites → stock t i ≤ peak i)
    (atCommon : ∀ i, i ∈ sites → stock common i = peak i) :
    (∀ t, (sites.map (stock t)).sum ≤ (sites.map peak).sum) ∧
    (sites.map (stock common)).sum = (sites.map peak).sum := by
  refine ⟨fun t => sum_upper sites (stock t) peak (bounds t), ?_⟩
  have eq : sites.map (stock common) = sites.map peak := List.map_congr_left atCommon
  rw [eq]

/-- From zero, drawing twice before repayment can differ in peak debt from
    alternating the same draws and repayments, with identical endpoints. -/
theorem interleaved_debt_paths (x : Int) (hx : 0 < x) :
    x+x-x-x = 0 ∧ x-x+x-x = 0 ∧
    max (max x (x+x)) (max (x+x-x) (x+x-x-x)) = 2*x ∧
    max (max x (x-x)) (max (x-x+x) (x-x+x-x)) = x ∧ x < 2*x := by
  simp only [Int.max_def]
  repeat' first | split | omega

end AdvanceMonthEnd
