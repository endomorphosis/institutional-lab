import SuccessionRetention

open SuccessionRetention

example : stay 4 1 2 3 6 false = false := by decide
example : stay 4 1 2 3 6 true = true := by decide
example : stay 4 1 2 4 6 true = false := by decide
example : stay 4 1 2 3 4 true = true := by decide

open SuccessionRequestAudit

-- Hide the request record for the single resident/heir in the two priority
-- branches. Office and residence are the same whether or not they requested.
def oneUnknown : Observation := ⟨0, 0, 0, 1⟩
example : oneUnknown.compatible 0 1 ∧ oneUnknown.compatible 1 0 := ⟨rfl, rfl⟩
example : oneUnknown.totalRequested 0 = 0 ∧ oneUnknown.totalRequested 1 = 1 := by decide
example : ¬ ∃ f : Observation → Nat, ∀ b s : Nat, oneUnknown.compatible b s →
    f oneUnknown = oneUnknown.totalBlocked b :=
  no_exact_blocked_estimator oneUnknown (by decide)

-- Every feasible value in a mixed cell is possible, and values past it are not.
def mixed : Observation := ⟨7, 8, 3, 5⟩
example : ∃ b s : Nat, mixed.compatible b s ∧ mixed.totalBlocked b = 6 :=
  (blocked_sharp mixed 6).2 (by decide)
example : ¬ ∃ b s : Nat, mixed.compatible b s ∧ mixed.totalRequested b = 16 :=
  fun h => (by decide : ¬ (mixed.departed + mixed.verifiedBlocked ≤ 16 ∧
    16 ≤ mixed.departed + mixed.verifiedBlocked + mixed.unknownResident)) ((requests_sharp mixed 16).1 h)
