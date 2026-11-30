import Std

/-! Symmetric binary signal, with probabilities represented as integer
mass over a positive denominator. This is an exact model identity. -/

namespace ExecutiveCapacitySignal

def signalCost (correct total low high : Int) : Int :=
  correct * low + (total - correct) * high

theorem strict_selective_iff (correct total gainMass : Int) :
    (signalCost correct total 200 800 < gainMass ∧
      gainMass < signalCost correct total 800 200) ↔
    (800 * total - gainMass < 600 * correct ∧ gainMass - 200 * total < 600 * correct) := by
  unfold signalCost
  omega

theorem central_band_iff (correct total : Int) :
    (signalCost correct total 200 800 < 500 * total ∧
      500 * total < signalCost correct total 800 200) ↔ total < 2 * correct := by
  unfold signalCost
  omega

theorem shifted_band_iff (correct total : Int) (h : 0 < total) :
    ((signalCost correct total 200 800 < 450 * total ∧ 450 * total < signalCost correct total 800 200) ∧
      (signalCost correct total 200 800 < 550 * total ∧ 550 * total < signalCost correct total 800 200)) ↔
    7 * total < 12 * correct := by
  unfold signalCost
  omega

theorem selective_loss_gap (correct total tightLoss roomyLoss : Int) :
    (correct * tightLoss + (total - correct) * roomyLoss) -
      ((total - correct) * tightLoss + correct * roomyLoss) =
    (2 * correct - total) * (tightLoss - roomyLoss) := by
  simp only [Int.sub_mul, Int.mul_sub, Int.mul_assoc, Int.add_mul]
  omega

end ExecutiveCapacitySignal
