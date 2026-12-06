import AdmissionCeilingChurn

open AdmissionCeilingChurn

-- Integer rows supplied by the replay, not established by this proof.
example : net ⟨215, 2, 10, 253⟩ - net ⟨265, 4, 2, 209⟩ = 10 := by decide
example : net ⟨215, 2, 10, 253⟩ - net ⟨130, 1, 2, 347⟩ = 7 := by decide

example :
    0 ≤ (2 : Int) ∧ 0 ≤ (255 : Int) - 2 ∧ 0 ≤ (263 : Int) - 255 + 2 ∧ 0 ≤ (480 : Int) - 263 - 2 :=
  (losing_count_feasible 480 255 263 2).2 (by decide)
