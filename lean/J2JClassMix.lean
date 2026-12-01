import Std.Tactic

namespace J2JClassMix

/-- Rate numerators are on one positive common scale. The weight
    numerator must lie between zero and the weight denominator. -/
def mixed (w total continuous brief : Int) : Int :=
  w * continuous + (total - w) * brief

/-- Composition effect at fixed rates is weight shift times the rate gap. -/
theorem fixed_rate_mix_shift (w0 w1 total continuous brief : Int) :
    mixed w1 total continuous brief - mixed w0 total continuous brief =
      (w1 - w0) * (continuous - brief) := by
  unfold mixed
  simp only [Int.mul_sub, Int.sub_mul]
  omega

/-- A standardized gap between two classes lies between the two
    class-specific gaps, after clearing the common weight denominator. -/
theorem standardized_gap_envelope (w total a b : Int)
    (hw : 0 ≤ w) (ht : w ≤ total) (hab : a ≤ b) :
    total * a ≤ mixed w total a b ∧ mixed w total a b ≤ total * b := by
  unfold mixed
  have wl := Int.mul_le_mul_of_nonneg_left hab hw
  have wr := Int.mul_le_mul_of_nonneg_left hab (show 0 ≤ total - w by omega)
  simp only [Int.sub_mul] at wr ⊢
  omega

/-- Opposite class-specific signs have opposite feasible pure-mix
    signs. No unrestricted common-mix sign follows from the two rates. -/
theorem opposite_sign_extremes (total a b : Int)
    (ht : 0 < total) (ha : a < 0) (hb : 0 < b) :
    mixed total total a b < 0 ∧ 0 < mixed 0 total a b := by
  simp only [mixed, Int.sub_self, Int.zero_mul, Int.add_zero, Int.zero_add, Int.sub_zero]
  exact ⟨Int.mul_neg_of_pos_of_neg ht ha, Int.mul_pos ht hb⟩

end J2JClassMix
