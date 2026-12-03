import DeprivationWeightRobustness

/-! Algebra for transport of a scoring-weight crossover, not a proof of
the Python partition or of simulator behavior. Weights use a common integer
scale; any finite collection of rational weights has such a representation. -/
namespace DeprivationWeightTransfer

open DeprivationWeightRobustness (blend)

theorem blend_shift (s w r a b : Int) :
    blend s w a b - blend s r a b = (w - r) * (b - a) := by
  simp only [blend, Int.sub_mul, Int.mul_sub]
  omega

theorem descending_sign (s w r a b : Int)
    (hSlope : b < a) (hRoot : blend s r a b = 0) :
    (0 < blend s w a b ↔ w < r) ∧ (blend s w a b < 0 ↔ r < w) := by
  have he := blend_shift s w r a b
  rw [hRoot, Int.sub_zero] at he
  have hn : b - a < 0 := by omega
  rcases (show w < r ∨ w = r ∨ r < w by omega) with hw | hw | hw
  · have hp := Int.mul_pos_of_neg_of_neg (show w - r < 0 by omega) hn
    omega
  · subst w
    omega
  · have hp := Int.mul_neg_of_pos_of_neg (show 0 < w - r by omega) hn
    omega

/-- Two decreasing scores disagree strictly exactly between their distinct
tie weights. Ties are not opposing decisions. -/
theorem opposed_between_roots (s w r t a b c d : Int)
    (hAB : b < a) (hCD : d < c)
    (hr : blend s r a b = 0) (ht : blend s t c d = 0) :
    ((0 < blend s w a b ∧ blend s w c d < 0) ∨
      (blend s w a b < 0 ∧ 0 < blend s w c d)) ↔
    (t < w ∧ w < r) ∨ (r < w ∧ w < t) := by
  obtain ⟨hp, hn⟩ := descending_sign s w r a b hAB hr
  obtain ⟨hp', hn'⟩ := descending_sign s w t c d hCD ht
  rw [hp, hn, hp', hn']
  omega

end DeprivationWeightTransfer
