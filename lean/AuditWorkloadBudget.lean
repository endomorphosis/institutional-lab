import Std

namespace AuditWorkloadBudget

/-- One fixed setup charge per reviewed case, plus its comparison workload. -/
def totalCost (overhead : Nat) (work : List Nat) : Nat :=
  (work.map (fun w => overhead + w)).sum

theorem fixed_charge_separates (overhead : Nat) (work : List Nat) :
    totalCost overhead work = overhead * work.length + work.sum := by
  induction work with
  | nil => simp [totalCost]
  | cons x xs ih =>
    simp only [totalCost, List.map_cons, List.sum_cons, List.length_cons] at *
    rw [ih, Nat.mul_succ]
    omega

theorem equal_case_count_comparison {a b : List Nat} (h : a.length = b.length)
    (charge : Nat) : totalCost charge a ≤ totalCost charge b ↔ a.sum ≤ b.sum := by
  rw [fixed_charge_separates, fixed_charge_separates, h]
  omega

def lightFixture : List Nat := List.replicate 80 1 ++ List.replicate 20 2
def heavyFixture : List Nat := List.replicate 5 47 ++ List.replicate 83 48 ++
  List.replicate 10 49 ++ List.replicate 2 50

/-- Feasible size-100 workloads derived from the observed multiplicity
    histogram. Feasibility against the retained source is checked in Python. -/
theorem same_case_count_straddles_budget :
    lightFixture.length = 100 ∧ heavyFixture.length = 100 ∧
    totalCost 10 lightFixture = 1120 ∧ totalCost 10 heavyFixture = 5809 ∧
    totalCost 10 lightFixture ≤ 4450 ∧ 4450 < totalCost 10 heavyFixture := by decide

end AuditWorkloadBudget
