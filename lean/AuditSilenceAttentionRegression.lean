import AuditSilenceAttention

open AuditSilenceAttention

example : ¬ Applies 11 25 := by
  intro h
  have hh := (attention_cutoff 11 25).mp h
  omega

example : Applies 9 20 := by
  apply (attention_cutoff 9 20).mpr
  omega

example : LawfulMargin 1 1 = 16 ∧ LawfulMargin 1 2 = -108 := by
  simp [LawfulMargin]
