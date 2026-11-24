import Std

/-! A stipulated one-shot monetary accountability model. Audit placement is
action-independent. A precommitted binary decision is made on each audit
outcome. There is no executor game or equilibrium selection in this module. -/
namespace AuditSignalDiscipline

/-- Numerator of the conditional penalty probability difference. Both
conditional flag probabilities have the same denominator. -/
def differential (t f : Int) (penalizeFlag penalizeClean : Bool) : Int :=
  (if penalizeFlag then t - f else 0) +
    (if penalizeClean then f - t else 0)

/-- Payoff improvement from misconduct, multiplied by the common denominator
for the product of coverage and signal probabilities. NetGain is already
after any independently fixed exit penalty. -/
def deviation (netGain denominator audit penalty t f : Int) (flag clean : Bool) : Int :=
  netGain * denominator - (audit * penalty) * differential t f flag clean

theorem differential_bound (t f : Int) (flag clean : Bool) :
    differential t f flag clean ≤ max (t - f) (f - t) := by
  have ht : t - f ≤ max (t - f) (f - t) := Int.le_max_left _ _
  have hf : f - t ≤ max (t - f) (f - t) := Int.le_max_right _ _
  cases flag <;> cases clean <;> simp [differential] <;> omega

theorem differential_bound_attained (t f : Int) :
    ∃ flag clean, differential t f flag clean = max (t - f) (f - t) := by
  by_cases h : f ≤ t
  · refine ⟨true, false, ?_⟩
    have hh : f - t ≤ t - f := by omega
    simp [differential, Int.max_eq_left hh]
  · refine ⟨false, true, ?_⟩
    have hh : t - f ≤ f - t := by omega
    simp [differential, Int.max_eq_right hh]

theorem strict_deterrence_possible_iff (gain denom audit penalty t f : Int)
    (ha : 0 ≤ audit) (hp : 0 ≤ penalty) :
    (∃ flag clean, deviation gain denom audit penalty t f flag clean < 0) ↔
      gain * denom < (audit * penalty) * max (t - f) (f - t) := by
  constructor
  · rintro ⟨flag, clean, h⟩
    have hle := Int.mul_le_mul_of_nonneg_left (differential_bound t f flag clean)
      (Int.mul_nonneg ha hp)
    unfold deviation at h
    omega
  · intro h
    obtain ⟨flag, clean, he⟩ := differential_bound_attained t f
    refine ⟨flag, clean, ?_⟩
    unfold deviation
    rw [he]
    omega

theorem uninformative_signal (gain denom audit penalty t : Int) (flag clean : Bool) :
    deviation gain denom audit penalty t t flag clean = gain * denom := by
  cases flag <;> cases clean <;> simp [deviation, differential]

theorem reversed_flags_can_reward_misconduct (gain denom audit penalty t f : Int)
    (hg : 0 ≤ gain) (hd : 0 ≤ denom) (ha : 0 < audit) (hp : 0 < penalty)
    (h : t < f) : 0 < deviation gain denom audit penalty t f true false := by
  have hgain := Int.mul_nonneg hg hd
  have ht : t - f < 0 := by omega
  have hpen := Int.mul_neg_of_pos_of_neg (Int.mul_pos ha hp) ht
  simp [deviation, differential]
  omega

end AuditSignalDiscipline
