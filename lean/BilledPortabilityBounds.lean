import Lean

namespace BilledPortabilityBounds

def adjustedGap (displayGap absorbedT absorbedC errorT errorC : Int) : Int :=
  displayGap + absorbedT - absorbedC + errorT - errorC

/-- Separate display errors give the conservative signed gap band. -/
theorem rounding_band (gap aT aC errorT errorC half : Int)
    (ht0 : -half ≤ errorT) (ht1 : errorT ≤ half)
    (hc0 : -half ≤ errorC) (hc1 : errorC ≤ half) :
    gap + aT - aC - 2 * half ≤ adjustedGap gap aT aC errorT errorC ∧
    adjustedGap gap aT aC errorT errorC ≤ gap + aT - aC + 2 * half := by
  unfold adjustedGap
  omega

/-- Strict signs are identified exactly when the corresponding corner clears zero. -/
theorem positive_iff (gap aT aC half : Int) (hh : 0 ≤ half) :
    (∀ eT eC : Int, -half ≤ eT → eT ≤ half → -half ≤ eC → eC ≤ half →
      0 < adjustedGap gap aT aC eT eC) ↔ 2 * half - gap < aT - aC := by
  constructor
  · intro h
    have corner := h (-half) half (by omega) (by omega) (by omega) (by omega)
    unfold adjustedGap at corner
    omega
  · intro h eT eC ht0 ht1 hc0 hc1
    unfold adjustedGap
    omega

theorem negative_iff (gap aT aC half : Int) (hh : 0 ≤ half) :
    (∀ eT eC : Int, -half ≤ eT → eT ≤ half → -half ≤ eC → eC ≤ half →
      adjustedGap gap aT aC eT eC < 0) ↔ aT - aC < -gap - 2 * half := by
  constructor
  · intro h
    have corner := h half (-half) (by omega) (by omega) (by omega) (by omega)
    unfold adjustedGap at corner
    omega
  · intro h eT eC ht0 ht1 hc0 hc1
    unfold adjustedGap
    omega

end BilledPortabilityBounds
