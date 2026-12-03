import Std.Tactic

/-! Exact order for a signed contrast of two binary harms. The input gaps
are contrasts of rates on a common scale, not claims about any regime. -/
namespace FounderHarmOrder

/-- Cost increments for death-only, streak-only and both,
with the neither-status cost subtracted. -/
def score (d s b x y z : Int) : Int :=
  x * (d - b) + y * (s - b) + z * b

/-- Every monotone score is a nonnegative combination of three of the
four upper-set contrasts. The choice of basis depends on the costs. -/
theorem split_score (d s b x y z : Int) :
    (x + y ≤ z →
      score d s b x y z = x * d + y * s + (z - x - y) * b) ∧
    (z ≤ x + y →
      score d s b x y z =
        (z - y) * d + (z - x) * s + (x + y - z) * (d + s - b)) := by
  constructor <;> intro _ <;>
    simp only [score, Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul] <;> omega

/-- Testing the four upper sets is necessary and sufficient for a weakly
nonpositive contrast for every integer-valued monotone harm score.
Positive common scaling gives the same criterion for rational scores. -/
theorem nonpositive_iff (d s b : Int) :
    (∀ x y z : Int, 0 ≤ x → 0 ≤ y → x ≤ z → y ≤ z →
       score d s b x y z ≤ 0) ↔
      d ≤ 0 ∧ s ≤ 0 ∧ d + s - b ≤ 0 ∧ b ≤ 0 := by
  constructor
  · intro h
    have hd := h 1 0 1 (by decide) (by decide) (by decide) (by decide)
    have hs := h 0 1 1 (by decide) (by decide) (by decide) (by decide)
    have he := h 1 1 1 (by decide) (by decide) (by decide) (by decide)
    have hb := h 0 0 1 (by decide) (by decide) (by decide) (by decide)
    simp [score] at hd hs he hb
    omega
  · rintro ⟨hd, hs, he, hb⟩ x y z hx hy hxz hyz
    by_cases h : x + y ≤ z
    · rw [(split_score d s b x y z).1 h]
      have hd' := Int.mul_nonpos_of_nonneg_of_nonpos hx hd
      have hs' := Int.mul_nonpos_of_nonneg_of_nonpos hy hs
      have hb' := Int.mul_nonpos_of_nonneg_of_nonpos
        (show 0 ≤ z - x - y by omega) hb
      omega
    · rw [(split_score d s b x y z).2 (by omega)]
      have hd' := Int.mul_nonpos_of_nonneg_of_nonpos
        (show 0 ≤ z - y by omega) hd
      have hs' := Int.mul_nonpos_of_nonneg_of_nonpos
        (show 0 ≤ z - x by omega) hs
      have he' := Int.mul_nonpos_of_nonneg_of_nonpos
        (show 0 ≤ x + y - z by omega) he
      omega

end FounderHarmOrder
