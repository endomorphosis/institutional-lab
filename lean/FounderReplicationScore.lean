import DeprivationWeightRobustness

/-! Integer sign scoring for a frozen simulation design with equal founder
denominators. This does not check any world or source data. -/
namespace FounderReplicationScore

open DeprivationWeightRobustness (blend)

def primary (deathGap streakGap : Int) : Int := deathGap + streakGap

/-- A positive common scale for the one-half weighting changes no sign. -/
theorem half_weight_sign (scale deathGap streakGap : Int)
    (h : 0 < scale) :
    (blend (2 * scale) scale streakGap deathGap < 0 ↔ primary deathGap streakGap < 0) ∧
    (blend (2 * scale) scale streakGap deathGap = 0 ↔ primary deathGap streakGap = 0) := by
  have hs : 2 * scale - scale = scale := by omega
  have he : blend (2 * scale) scale streakGap deathGap =
      scale * primary deathGap streakGap := by
    simp only [blend, hs, primary, Int.mul_add, Int.add_comm]
  rw [he]
  constructor
  · constructor
    · intro hh
      by_cases hn : 0 ≤ primary deathGap streakGap
      · have hp := Int.mul_nonneg (show 0 ≤ scale by omega) hn
        omega
      · omega
    · intro hh
      exact Int.mul_neg_of_pos_of_neg h hh
  · simp [Int.mul_eq_zero, (show scale ≠ 0 by omega)]

/-- The relative response is a contrast of two changes, not a comparison
of exit-on levels alone. -/
theorem paired_contrast_identity (neoOff neoOn rivalOff rivalOn : Int) :
    (neoOn - neoOff) - (rivalOn - rivalOff) =
      (neoOn - rivalOn) - (neoOff - rivalOff) := by omega

def pooled : List Int → Int
  | [] => 0
  | x :: xs => x + pooled xs

theorem pooled_nonpositive (xs : List Int) (h : ∀ x ∈ xs, x ≤ 0) :
    pooled xs ≤ 0 := by
  induction xs with
  | nil => exact Int.le_refl 0
  | cons x xs ih =>
    have hx := h x (by simp)
    have ht := ih (fun y hy => h y (by simp [hy]))
    simp only [pooled]
    omega

theorem pooled_strict_of_no_reversal (xs : List Int)
    (h : ∀ x ∈ xs, x ≤ 0) (hh : ∃ x ∈ xs, x < 0) : pooled xs < 0 := by
  induction xs with
  | nil =>
    obtain ⟨x, hx, _⟩ := hh
    simp at hx
  | cons x xs ih =>
    have hx := h x (by simp)
    have ht : ∀ y ∈ xs, y ≤ 0 := fun y hy => h y (by simp [hy])
    have ht₀ := pooled_nonpositive xs ht
    obtain ⟨y, hy, hy'⟩ := hh
    simp only [List.mem_cons] at hy
    simp only [pooled]
    rcases hy with he | hmem
    · omega
    · have ht₁ := ih ht ⟨y, hmem, hy'⟩
      omega

end FounderReplicationScore
