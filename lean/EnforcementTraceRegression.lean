import EnforcementTrace

open EnforcementTrace

-- The tracked lawful trajectory retains both roles through its sampled rows.
example : Retains 2 ⟨2, 2⟩ [⟨2, 2⟩, ⟨2, 2⟩, ⟨2, 2⟩] := by
  simp [Retains]

-- The captured trajectory had the same joint installation at the first row.
example : JointInstall 0 2 ⟨2, 2⟩ := by simp [JointInstall]

example : ¬ Retains 2 ⟨2, 2⟩ [⟨1, 1⟩, ⟨1, 1⟩, ⟨1, 1⟩] :=
  either_role_mismatch_breaks_retention 2 ⟨2, 2⟩ ⟨1, 1⟩ _ (by simp) (by decide)

-- Even if both roles return to the successor, a temporary custody loss counts.
example : ¬ Retains 2 ⟨2, 2⟩ [⟨2, 0⟩, ⟨2, 2⟩] :=
  either_role_mismatch_breaks_retention 2 ⟨2, 2⟩ ⟨2, 0⟩ _ (by simp) (by decide)
