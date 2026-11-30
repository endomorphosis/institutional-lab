import Std

namespace FounderDeprivation

theorem union_change (streakOnlyOff deathOnlyOff bothOff streakOnlyOn deathOnlyOn bothOn : Int) :
    (streakOnlyOn + deathOnlyOn + bothOn) - (streakOnlyOff + deathOnlyOff + bothOff) =
      ((deathOnlyOn + bothOn) - (deathOnlyOff + bothOff)) +
        ((streakOnlyOn + bothOn) - (streakOnlyOff + bothOff)) - (bothOn - bothOff) := by
  omega

def scaledHarm (scale weight deathChange streakChange : Int) : Int :=
  weight * deathChange + (scale - weight) * streakChange

theorem every_weight_nonnegative (scale deathChange streakChange : Int) (ht : 0 < scale) :
    (∀ w : Int, 0 ≤ w → w ≤ scale → 0 ≤ scaledHarm scale w deathChange streakChange) ↔
      0 ≤ deathChange ∧ 0 ≤ streakChange := by
  constructor
  · intro h
    have h₁ := h scale (Int.le_of_lt ht) (Int.le_refl scale)
    have h₂ := h 0 (Int.le_refl 0) (Int.le_of_lt ht)
    simp [scaledHarm] at h₁ h₂
    constructor
    · by_cases hn : 0 ≤ deathChange
      · exact hn
      · have bad := Int.mul_neg_of_pos_of_neg ht (show deathChange < 0 by omega)
        omega
    · by_cases hn : 0 ≤ streakChange
      · exact hn
      · have bad := Int.mul_neg_of_pos_of_neg ht (show streakChange < 0 by omega)
        omega
  · intro ⟨hd, hs⟩ w hw hws
    exact Int.add_nonneg (Int.mul_nonneg hw hd) (Int.mul_nonneg (by omega) hs)

end FounderDeprivation
