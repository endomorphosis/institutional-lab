import Std

namespace BrierContrast

/-- d² times expected two-category Brier at p/d against changed share r/d.
The integer polynomial itself does not require probability-range assumptions. -/
def scaledScore (p r d : Int) : Int := 2 * (p*p - 2*p*r + r*d)

/-- d³ times the categorical score, explicitly summing both coordinates for
changed and unchanged outcomes. This definition keeps the factor two visible. -/
def categoricalNumerator (p r d : Int) : Int :=
  r*((d-p)*(d-p)+(p-d)*(p-d)) + (d-r)*(p*p+(-p)*(-p))

/-- Exact denominator-cleared connection to the two-coordinate score. -/
theorem categorical_identity (p r d : Int) :
    categoricalNumerator p r d = d * scaledScore p r d := by
  unfold categoricalNumerator scaledScore
  simp only [show (2 : Int) = 1 + 1 from rfl, Int.add_mul, Int.mul_add,
    Int.one_mul, Int.mul_one]
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul,
    Int.neg_mul, Int.mul_neg, Int.neg_neg]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

/-- Paired score contrast cancels the outcome-only term exactly. -/
theorem contrast_factorization (p q r d : Int) :
    scaledScore p r d - scaledScore q r d = 2*(p-q)*(p+q-2*r) := by
  unfold scaledScore
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul]
  simp only [Int.mul_assoc, Int.mul_comm q p]
  simp only [Int.mul_left_comm p 2, Int.mul_left_comm q 2]
  omega

/-- Identical predictions have zero paired contrast. -/
theorem equal_predictions (p r d : Int) :
    scaledScore p r d - scaledScore p r d = 0 := by omega

/-- The contrast is affine in the outcome numerator at fixed predictions. -/
theorem outcome_shift (p q r s d : Int) :
    (scaledScore p r d - scaledScore q r d) -
      (scaledScore p s d - scaledScore q s d) = -4*(p-q)*(r-s) := by
  unfold scaledScore
  simp only [show (2 : Int) = 1 + 1 from rfl,
    show (-4 : Int) = -1 + -1 + -1 + -1 from rfl,
    Int.add_mul, Int.mul_add, Int.one_mul, Int.mul_one, Int.neg_one_mul]
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul,
    Int.neg_mul, Int.mul_neg, Int.neg_neg]
  omega

end BrierContrast
