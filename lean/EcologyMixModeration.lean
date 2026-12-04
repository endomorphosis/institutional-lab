import Std

namespace EcologyMixModeration

-- p of d equally scaled weight units go to the constrained stratum.
def mixNumerator (d p abundant constrained : Int) : Int :=
  (d - p) * abundant + p * constrained

theorem vote_meal_threshold (d p : Int) :
    0 < mixNumerator d p (-12) 5 ↔ 12*d < 17*p := by
  unfold mixNumerator
  omega

theorem hereditary_meal_threshold (d p : Int) :
    0 < mixNumerator d p (-13) 16 ↔ 13*d < 29*p := by
  unfold mixNumerator
  omega

theorem vote_survival_nonnegative_only_at_endpoint
    (d p : Int) (h : p ≤ d) :
    0 ≤ mixNumerator d p (-8) 0 ↔ p = d := by
  unfold mixNumerator
  omega

theorem negative_endpoints_stay_negative (d p a c : Int)
    (hd : 0 < d) (hp : 0 ≤ p) (hpd : p ≤ d) (ha : a < 0) (hc : c < 0) :
    mixNumerator d p a c < 0 := by
  unfold mixNumerator
  by_cases hen : p = d
  · subst p
    rw [Int.sub_self, Int.zero_mul, Int.zero_add]
    exact Int.mul_neg_of_pos_of_neg hd hc
  · have h1 : 0 < d - p := by omega
    have h2 := Int.mul_neg_of_pos_of_neg h1 ha
    have h3 := Int.mul_nonpos_of_nonneg_of_nonpos hp (Int.le_of_lt hc)
    omega

end EcologyMixModeration
