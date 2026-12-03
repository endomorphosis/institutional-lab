import Std

/-! A pair's coincident-incident null can depend on how security or
reliability observations are stratified. These integer identities do
not certify a historical dataset or any independence assumption. -/
namespace IncidentOverlapMoments

/-- For two strata of equal duration L, multiplying the two nulls by
4 L² gives these numerators. Each input is a stratum incident duration. -/
def conditioned (a₁ a₂ b₁ b₂ : Int) : Int :=
  2 * (a₁ * b₁ + a₂ * b₂)

def pooled (a₁ a₂ b₁ b₂ : Int) : Int :=
  (a₁ + a₂) * (b₁ + b₂)

theorem stratification_delta (a₁ a₂ b₁ b₂ : Int) :
    conditioned a₁ a₂ b₁ b₂ - pooled a₁ a₂ b₁ b₂ =
      (a₁ - a₂) * (b₁ - b₂) := by
  simp only [conditioned, pooled, Int.add_mul, Int.mul_add, Int.sub_mul, Int.mul_sub]
  omega

theorem matching_direction_raises_baseline (a₁ a₂ b₁ b₂ : Int)
    (a : a₂ < a₁) (b : b₂ < b₁) :
    pooled a₁ a₂ b₁ b₂ < conditioned a₁ a₂ b₁ b₂ := by
  have h := stratification_delta a₁ a₂ b₁ b₂
  have hp := Int.mul_pos (show 0 < a₁ - a₂ by omega) (show 0 < b₁ - b₂ by omega)
  omega

theorem opposite_direction_lowers_baseline (a₁ a₂ b₁ b₂ : Int)
    (a : a₂ < a₁) (b : b₁ < b₂) :
    conditioned a₁ a₂ b₁ b₂ < pooled a₁ a₂ b₁ b₂ := by
  have h := stratification_delta a₁ a₂ b₁ b₂
  have hn := Int.mul_neg_of_pos_of_neg
    (show 0 < a₁ - a₂ by omega) (show b₁ - b₂ < 0 by omega)
  omega

/-- Two incident counts have identical pooled marginal exposures in these
opposite examples. Pooling yields the same pair null, while conditioning
can move it strictly in either direction. Durations are 2 in each stratum. -/
theorem equal_marginals_opposite_conditioned :
    pooled 2 0 2 0 = pooled 2 0 0 2 ∧
    pooled 2 0 2 0 < conditioned 2 0 2 0 ∧
    conditioned 2 0 0 2 < pooled 2 0 0 2 := by decide

end IncidentOverlapMoments
