import Std.Tactic

/-! Integer accounting for two recipient categories and two other
categories. The universe and margins are supplied observations or assumptions. -/
namespace RecipientOverlap

def lower (n a b : Int) : Int := max 0 (a + b - n)

def upper (n a b r t : Int) : Int := min (min a b) (a + b + r + t - n)

/-- If two categories are subsets of a common universe, each joint count
in the stated interval has nonnegative cells, and conversely. -/
theorem two_category_cells (n a b x : Int) :
    (0 ≤ x ∧ 0 ≤ a - x ∧ 0 ≤ b - x ∧ 0 ≤ n - a - b + x) ↔
      lower n a b ≤ x ∧ x ≤ min a b := by
  simp only [lower, Int.max_le, Int.le_min]
  omega

/-- R and T can jointly cover the members outside A and B precisely when
their combined capacity suffices. Assign u of those members to R and
the rest to T. Unused category slots can overlap already covered members. -/
theorem cover_residual (d r t : Int) (hd : 0 ≤ d)
    (hr : 0 ≤ r) (ht : 0 ≤ t) :
    (∃ u : Int, 0 ≤ u ∧ u ≤ r ∧ 0 ≤ d - u ∧ d - u ≤ t) ↔ d ≤ r + t := by
  constructor
  · rintro ⟨u, hu, hur, hdu, hdut⟩
    omega
  · intro h
    refine ⟨min d r, ?_⟩
    by_cases hle : d ≤ r
    · rw [Int.min_eq_left hle]
      omega
    · have hge : r ≤ d := by omega
      rw [Int.min_eq_right hge]
      omega

/-- Adding exhaustive coverage tightens only the upper endpoint; this
proves an equivalence for integer cells plus a disjoint residual allocation. -/
theorem exhaustive_cells (n a b r t x : Int) (hr : 0 ≤ r) (ht : 0 ≤ t) :
    ((0 ≤ x ∧ 0 ≤ a - x ∧ 0 ≤ b - x ∧ 0 ≤ n - a - b + x) ∧
      (∃ u : Int, 0 ≤ u ∧ u ≤ r ∧
        0 ≤ n - a - b + x - u ∧ n - a - b + x - u ≤ t)) ↔
      lower n a b ≤ x ∧ x ≤ upper n a b r t := by
  constructor
  · intro ⟨h, hc⟩
    have ⟨hl, hu⟩ := (two_category_cells n a b x).mp h
    have hh := (cover_residual (n - a - b + x) r t h.2.2.2 hr ht).mp hc
    exact ⟨hl, Int.le_min.mpr ⟨hu, by omega⟩⟩
  · rintro ⟨hl, hu⟩
    have ⟨hmin, hsum⟩ := Int.le_min.mp hu
    have h := (two_category_cells n a b x).mpr ⟨hl, hmin⟩
    exact ⟨h, (cover_residual _ _ _ h.2.2.2 hr ht).mpr (by omega)⟩

end RecipientOverlap
