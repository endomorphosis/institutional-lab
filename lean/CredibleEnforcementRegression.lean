import CredibleEnforcement
open CredibleEnforcement

example : Available failure false := by decide
example : Available failure true := by decide
example : ¬ Available {failure with reserve := 2} true := by decide
example : succeeds {failure with executorForce := 1} true = false := by decide
example : sanction {failure with assets := 1} true = 1 := by decide
example : executorUtility failure true true = -1 := by decide
example : executorUtility {failure with executorForce := 1} true true = -3 := by decide
example : rulerUtility functioning true true = -1 := by decide
example : rulerUtility {functioning with officeValue := 5} false false = 5 := by decide
example : rulerUtility {functioning with officeValue := 5} true true = -1 := by decide
example : sanction abusive true = 2 := by decide
example : rulerUtility abusive false true = -2 := by decide
example : executorUtility abusive false true = 1 := by decide
example : SPE failure true (fun _ => false) := commitment_failure_harmful_spe
example : ¬ SPE failure false conditionalPlan := noncredible_threat_nash_not_spe.2
example (g : Game) (a : Bool) :
    rulerUtility g true a - rulerUtility g false a = g.temptation :=
  same_coercion_no_discipline g a
example (g : Game) (funded : g.cost ≤ g.reserve)
    (strong : g.incumbentForce < g.executorForce)
    (noAbuse : (collected g : Int) + g.successValue false - (g.cost : Int) ≤ 0)
    (credible : 0 ≤ (collected g : Int) + g.successValue true - (g.cost : Int))
    (deter : g.temptation ≤ (collected g : Int) + (g.officeValue : Int)) :
    SPE g false conditionalPlan :=
  (conditional_plan_spe_iff g funded strong).mpr ⟨noAbuse, credible, deter⟩

open CredibleEnforcement.Expanded in
example : capturePremium captureTemptation true = 2 := by decide
open CredibleEnforcement.Expanded in
example : executorPayoff captureTemptation true .captureOffice = 3 := by decide
open CredibleEnforcement.Expanded in
example : executorPayoff captureTemptation false .captureOffice = 1 := by decide
open CredibleEnforcement.Expanded in
example : capturePremium lawfulPreferences true = -1 := by decide
open CredibleEnforcement.Expanded in
example : executorPayoff lawfulPreferences true .captureOffice = 0 := by decide
open CredibleEnforcement.Expanded in
example : executorPayoff lawfulPreferences true .executeOrder = 1 := by decide
example : CredibleEnforcement.Expanded.SPE
    CredibleEnforcement.Expanded.lawfulPreferences false
    CredibleEnforcement.Expanded.lawfulPlan :=
  CredibleEnforcement.Expanded.extended_functioning_spe
