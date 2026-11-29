import QueueBlockDeletion

open QueueBlockDeletion

example : (∀ d ∈ [1, 3, 4], 0 < (8 : Int) - d) :=
  (all_omissions_positive 8 [1, 3, 4]).mpr (by simp)

example : ¬ (∀ d ∈ [1, 3, -1], 0 < (3 : Int) - d) := by
  intro h
  have h₃ := (all_omissions_positive 3 [1, 3, -1]).mp h 3 (by simp)
  omega
