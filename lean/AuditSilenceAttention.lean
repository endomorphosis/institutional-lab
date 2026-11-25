import Std.Tactic

namespace AuditSilenceAttention

/-- Compare perceived silence risk 1/2 + (7/62)(n/d) with 11/20.
    Both sides of the inequality are multiplied by the same 620d. -/
def Applies (n d : Int) : Prop := 341 * d < 310 * d + 70 * n

/-- For passing-cohort mass q/k and a four-unit receipt hit on exit,
    scale lawful-minus-split payoff advantage by 155k. -/
def LawfulMargin (q k : Int) : Int := 140 * q - 124 * k

theorem attention_cutoff (n d : Int) : Applies n d ↔ 31 * d < 70 * n := by
  unfold Applies
  omega

theorem exact_attention_boundary : ¬ Applies 31 70 := by
  intro h
  have hh := (attention_cutoff 31 70).mp h
  omega

theorem deterrence_cutoff (q k : Int) :
    0 < LawfulMargin q k ↔ 31 * k < 35 * q := by
  unfold LawfulMargin
  omega

theorem tie_at_mass_boundary : LawfulMargin 31 35 = 0 := by decide

/-- Same mean attention 1/2, but whole cohorts at 1/2 all apply whereas
    half at 0 and half at 1 give an application chance of only 1/2. -/
theorem same_mean_opposite_choices :
    Applies 1 2 ∧ ¬ Applies 0 1 ∧ Applies 1 1 ∧
    0 < LawfulMargin 1 1 ∧ LawfulMargin 1 2 < 0 := by
  simp [Applies, LawfulMargin]

end AuditSilenceAttention
