import Lean

namespace RiskMassDirection

-- The common probability denominator is 4*s; only the two route coordinates change.
def routePart (s p₁ p₂ y₁ y₂ : Int) : Int :=
  (p₁ - 4*s*y₁)*(p₁ - 4*s*y₁) + (p₂ - 4*s*y₂)*(p₂ - 4*s*y₂)

theorem tilt_hit_delta (s q : Int) :
    routePart s (3*q) q 1 0 - routePart s (2*q) (2*q) 1 0 =
      2*(q*q) - 8*(s*q) := by
  unfold routePart
  simp only [show (2 : Int) = 1 + 1 by decide,
    show (3 : Int) = 1 + 1 + 1 by decide, show (4 : Int) = 1 + 1 + 1 + 1 by decide,
    Int.mul_zero, Int.sub_zero, Int.mul_one, Int.one_mul, Int.mul_add, Int.add_mul,
    Int.sub_mul, Int.mul_sub]
  simp only [Int.mul_comm q s]
  omega

theorem tilt_miss_delta (s q : Int) :
    routePart s (3*q) q 0 1 - routePart s (2*q) (2*q) 0 1 =
      2*(q*q) + 8*(s*q) := by
  unfold routePart
  simp only [show (2 : Int) = 1 + 1 by decide,
    show (3 : Int) = 1 + 1 + 1 by decide, show (4 : Int) = 1 + 1 + 1 + 1 by decide,
    Int.mul_zero, Int.sub_zero, Int.mul_one, Int.one_mul, Int.mul_add, Int.add_mul,
    Int.sub_mul, Int.mul_sub]
  simp only [Int.mul_comm q s]
  omega

theorem tilt_noncross_delta (s q : Int) :
    routePart s (3*q) q 0 0 - routePart s (2*q) (2*q) 0 0 = 2*(q*q) := by
  unfold routePart
  simp only [show (2 : Int) = 1 + 1 by decide,
    show (3 : Int) = 1 + 1 + 1 by decide, show (4 : Int) = 1 + 1 + 1 + 1 by decide,
    Int.mul_zero, Int.sub_zero, Int.mul_one, Int.one_mul, Int.mul_add, Int.add_mul,
    Int.sub_mul, Int.mul_sub]
  omega

end RiskMassDirection
