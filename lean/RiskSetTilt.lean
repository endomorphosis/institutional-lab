import Std

namespace RiskSetTilt

/-- Four-class Brier numerator with scale 32 and an individual one-hot outcome. -/
def loss (a b c d : Int) (outcome : Fin 4) : Int :=
  (a-(if outcome.val = 0 then 32 else 0))^2 +
  (b-(if outcome.val = 1 then 32 else 0))^2 +
  (c-(if outcome.val = 2 then 32 else 0))^2 +
  (d-(if outcome.val = 3 then 32 else 0))^2

/-- The preferred destination is first; only direction is reallocated.
These are numerators, on the scale 32², not estimated crossing hazards. -/
theorem paired_coordinates :
    loss 6 2 4 20 0 - loss 4 4 4 20 0 = -120 ∧
    loss 6 2 4 20 1 - loss 4 4 4 20 1 = 136 ∧
    loss 6 2 4 20 2 - loss 4 4 4 20 2 = 8 ∧
    loss 6 2 4 20 3 - loss 4 4 4 20 3 = 8 := by
  decide

theorem pooled_break_even (hits misses noncross : Int) :
    -120*hits + 136*misses + 8*noncross < 0 ↔
      17*misses + noncross < 15*hits := by
  omega

end RiskSetTilt
