import ExitHoldDisplacement
open ExitHoldDisplacement

example : canFill 0 1 1 ∧ ¬ canFill 1 1 1 := by unfold canFill; decide
example : canFill 0 1 2 ∧ canFill 1 1 2 := by unfold canFill; decide
example : shortDepartures 1 1 = 3 ∧ holdDepartures 1 1 false = 2 ∧
    holdDepartures 1 1 true = 3 := by decide

-- Four times the expected margin (payment totals are twice expected costs).
example : (27-2*shortLoss 1 1 8 3 = -1) ∧
    (27-2*holdLoss 1 1 4 8 3 false = 3) ∧
    (27-2*holdLoss 1 1 4 8 3 true = -3) := by decide

example : holdLoss 1 1 4 8 (-3) false - shortLoss 1 1 8 (-3) = 10 := by decide
