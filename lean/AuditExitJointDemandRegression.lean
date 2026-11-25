import AuditExitJointDemand

open AuditExitJointDemand

-- Equal 80% marginals, different overlaps.
example : Deters (3*4-3) 5 ∧ ¬ Deters (3*4-4) 5 ∧ ¬ Deters (3*20-16) 25 := by
  simp [Deters]

example : ¬ (∃ c : Int, Overlap 27 c 35 ∧ Deters (3*27-c) 35) := by
  rw [possible_deterrence 27 35 (by decide) (by decide) (by decide)]
  decide

example : ¬ (∀ c : Int, Overlap 31 c 35 → Deters (3*31-c) 35) := by
  rw [guaranteed_deterrence 31 35 (by decide) (by decide)]
  decide
