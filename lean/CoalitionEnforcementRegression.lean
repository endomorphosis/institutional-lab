import CoalitionEnforcement
open CoalitionEnforcement

-- Exact two-actor parameters match runtime coordination/rivalry examples.
example : winner coordination idle = .incumbent := by decide
example : winner coordination lawful = .lawful := by decide
example : winner coordination (change idle 0 .executeOrder) = .incumbent := by decide
example : payoff coordination true 0 idle = 0 := by decide
example : payoff coordination true 0 lawful = 2 := by decide
example : payoff coordination false 0 lawful = -1 := by decide
example : payoff coordination true 0 (change idle 0 .executeOrder) = -1 := by decide
example : payoff coordination true 0 (change lawful 0 .captureOffice) = -1 := by decide
example : winner coordination (fun _ => .captureOffice) = .capture := by decide
example : payoff coordination true 1 (fun _ => .captureOffice) = -4 := by decide
example : rulerPayoff coordination false idle = 2 := by decide
example : rulerPayoff coordination true idle = 3 := by decide
example : rulerPayoff coordination true lawful = 1 := by decide
example : ¬ Allowed {coordination with budget := fun _ => 0} 0 .executeOrder := by decide
example : Allowed {coordination with budget := fun _ => 0} 0 .standDown := by decide
-- Noncandidate capture support alone does NOT install an absent candidate.
example : winner rivalry (change idle 0 .captureOffice) = .incumbent := by decide
example : winner rivalry (change idle 1 .captureOffice) = .capture := by decide
example : winner rivalry stalemate = .incumbent := by decide
example : payoff rivalry true 0 (change stalemate 0 .standDown) = -3 := by decide
example : payoff rivalry true 0 (change stalemate 0 .captureOffice) = -4 := by decide
example : payoff rivalry true 1 (change stalemate 1 .standDown) = -3 := by decide
example : payoff rivalry true 1 (change stalemate 1 .executeOrder) = -4 := by decide
example : SPE coordination false conditionalPlan := coordination_compliant_spe
example : SPE coordination true refusalPlan := coordination_harmful_spe
example : ¬ RobustCompliance coordination := favorable_spe_not_robust_compliance.2
example : SPE rivalry true (fun _ => stalemate) := rival_stalemate_harmful_spe
