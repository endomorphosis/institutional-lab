import ExitDiscipline

/-! Actor-specific incentives, in exact common-denominator utility units.
For share alpha = numerator/denominator, multiply the actor's entire utility
comparison by positive denominator: `benefit` and `sanction` below are already
scaled by that denominator. They must not contain pecuniary effects already in
`gain` or `exitLoss`. `exitLoss` is SIGNED incremental present-value loss, net of
replacement, savings, and all other monetary offsets. Its sign is not assumed.
`benefit` is a reduced-form incremental nonpecuniary/private payoff; components
may overlap in reality and must be assigned disjoint accounting here.
These are stipulated payoff laws, not biological or institutional predictions.
-/
namespace BiasedRuler

structure Actor where
  numerator : Nat
  denominator : Nat
  denominatorPositive : 0 < denominator
  shareBound : numerator ≤ denominator

/-- Scaled payoff of a harmful deviation minus restraint. -/
def deviation (a : Actor) (gain exitLoss benefit sanction : Int) : Int :=
  (a.numerator : Int) * (gain - exitLoss) + benefit - sanction

/-- Maximum scaled nonpecuniary gain compatible with weak restraint. -/
def deterrent (a : Actor) (gain exitLoss sanction : Int) : Int :=
  (a.numerator : Int) * (exitLoss - gain) + sanction

theorem deviation_eq_benefit_sub_deterrent (a : Actor)
    (gain exitLoss benefit sanction : Int) :
    deviation a gain exitLoss benefit sanction =
      benefit - deterrent a gain exitLoss sanction := by
  simp [deviation, deterrent, Int.mul_sub]; omega

/-- Equality permits both actions; it does not force restraint. -/
theorem restraint_iff (a : Actor) (gain exitLoss benefit sanction : Int) :
    deviation a gain exitLoss benefit sanction ≤ 0 ↔
      benefit ≤ deterrent a gain exitLoss sanction := by
  rw [deviation_eq_benefit_sub_deterrent]; omega

theorem strict_harm_iff (a : Actor) (gain exitLoss benefit sanction : Int) :
    0 < deviation a gain exitLoss benefit sanction ↔
      deterrent a gain exitLoss sanction < benefit := by
  rw [deviation_eq_benefit_sub_deterrent]; omega

theorem tie_iff (a : Actor) (gain exitLoss benefit sanction : Int) :
    deviation a gain exitLoss benefit sanction = 0 ↔
      benefit = deterrent a gain exitLoss sanction := by
  rw [deviation_eq_benefit_sub_deterrent]; omega

theorem strict_restraint_iff (a : Actor) (gain exitLoss benefit sanction : Int) :
    deviation a gain exitLoss benefit sanction < 0 ↔
      benefit < deterrent a gain exitLoss sanction := by
  rw [deviation_eq_benefit_sub_deterrent]; omega

/-- Necessary AND sufficient robust threshold when the closed type class contains
all bonuses ≤ cap, including its upper endpoint. Not an empirical bound on types. -/
theorem robust_restraint_iff (a : Actor) (gain exitLoss sanction cap : Int) :
    (∀ benefit : Int, benefit ≤ cap →
      deviation a gain exitLoss benefit sanction ≤ 0) ↔
    cap ≤ deterrent a gain exitLoss sanction := by
  constructor
  · intro h; exact (restraint_iff a gain exitLoss cap sanction).mp (h cap (by omega))
  · intro h benefit hb
    exact (restraint_iff a gain exitLoss benefit sanction).mpr (by omega)

/-- Quantifier order matters: one type defeats EVERY deterrent in a bounded
family, not just a different type for each mechanism. The harmful action remains
available; prohibition removing it is outside this game family. -/
theorem bounded_deterrence_no_uniform_guarantee (cap : Int) :
    ∃ benefit : Int, ∀ penalty : Int, penalty ≤ cap → 0 < benefit - penalty := by
  exact ⟨cap + 1, by intro penalty hp; omega⟩

/-- The shared denominator is essential if the witness is to denote one fixed
 unscaled utility type across actors, rather than differently scaled types. -/
theorem actor_family_no_uniform_guarantee (cap : Int) (commonDenominator : Nat)
    (_positive : 0 < commonDenominator) :
    ∃ benefit : Int, ∀ (a : Actor) (gain exitLoss sanction : Int),
      a.denominator = commonDenominator →
      deterrent a gain exitLoss sanction ≤ cap →
      0 < deviation a gain exitLoss benefit sanction := by
  refine ⟨cap + 1, ?_⟩
  intro a gain exitLoss sanction _sameDenominator h
  exact (strict_harm_iff a gain exitLoss (cap + 1) sanction).mpr (by omega)

/-- Comparing two exit responses: more exit need not help. It helps exactly when
its change in signed financial loss, weighted by exposure, is nonnegative. -/
theorem exit_change_iff (a : Actor) (gain loss₁ loss₂ benefit sanction : Int) :
    deviation a gain loss₂ benefit sanction ≤ deviation a gain loss₁ benefit sanction ↔
      (a.numerator : Int) * (loss₂ - loss₁) ≥ 0 := by
  simp [deviation, Int.mul_sub]; omega

/-- Incremental exit response with a stipulated constant signed utility gain per
 departure. `perExitBenefit` is already denominator-scaled, `value` is enterprise
 PV per departure, and `privateBenefit` excludes that departure benefit. -/
def exitFeedback (a : Actor) (gain privateBenefit sanction value perExitBenefit : Int)
    (mass : Nat) : Int :=
  (a.numerator : Int) * gain + privateBenefit - sanction +
    (perExitBenefit - (a.numerator : Int) * value) * (mass : Int)

theorem exit_feedback_bridge (a : Actor)
    (gain privateBenefit sanction value perExitBenefit : Int) (mass : Nat) :
    exitFeedback a gain privateBenefit sanction value perExitBenefit mass =
      deviation a gain (value * (mass : Int))
        (privateBenefit + perExitBenefit * (mass : Int)) sanction := by
  simp [exitFeedback, deviation, Int.mul_sub, Int.sub_mul, Int.mul_assoc]; omega

/-- More exits strictly reward the harmful policy when departure approval exceeds
 the internalized per-person financial cost. No unbounded preference is needed. -/
theorem exit_feedback_strict_reversal (a : Actor)
    (gain privateBenefit sanction value perExitBenefit : Int) (m₁ m₂ : Nat)
    (more : m₁ < m₂)
    (slope : (a.numerator : Int) * value < perExitBenefit) :
    exitFeedback a gain privateBenefit sanction value perExitBenefit m₁ <
      exitFeedback a gain privateBenefit sanction value perExitBenefit m₂ := by
  have hm : (0 : Int) < (m₂ : Int) - (m₁ : Int) := by omega
  have hs : 0 < perExitBenefit - (a.numerator : Int) * value := by omega
  have hp := Int.mul_pos hs hm
  simp only [Int.mul_sub] at hp
  unfold exitFeedback; omega

/-- With nonnegative feedback slope and a strictly profitable baseline, no
nonnegative exit mass can deter. All coefficients may be fixed finite constants.
Nonnegative financial `value` is compatible with, but not required by, the proof. -/
theorem no_exit_mass_can_deter (a : Actor)
    (gain privateBenefit sanction value perExitBenefit : Int)
    (base : 0 < (a.numerator : Int) * gain + privateBenefit - sanction)
    (slope : (a.numerator : Int) * value ≤ perExitBenefit) :
    ∀ mass : Nat, 0 < exitFeedback a gain privateBenefit sanction value perExitBenefit mass := by
  intro mass
  have hs : 0 ≤ perExitBenefit - (a.numerator : Int) * value := by omega
  have hm : (0 : Int) ≤ (mass : Int) := by omega
  have hp := Int.mul_nonneg hs hm
  unfold exitFeedback; omega

/-- A continuation-value necessary constraint in already-scaled PV utility units.
`continuationGap` is delta*(V_after_restraint - V_after_deviation), after the
resident response and other continuation play. Bounding it is an ASSUMPTION,
not a theorem that a punishment is feasible, credible, or equilibrium play. -/
def continuationAdjustedDeviation (immediate continuationGap : Int) : Int :=
  immediate - continuationGap

theorem bounded_continuation_cannot_deter (immediate continuationGap cap : Int)
    (bounded : continuationGap ≤ cap) (temptation : cap < immediate) :
    0 < continuationAdjustedDeviation immediate continuationGap := by
  unfold continuationAdjustedDeviation; omega

/-- If restraint is sequentially optimal, its immediate temptation cannot exceed
an independently established upper bound on continuation discipline. Necessary
only; no equilibrium existence or sufficiency is claimed. -/
theorem sequential_restraint_necessary (immediate continuationGap cap : Int)
    (bounded : continuationGap ≤ cap)
    (optimal : continuationAdjustedDeviation immediate continuationGap ≤ 0) : immediate ≤ cap := by
  unfold continuationAdjustedDeviation at optimal; omega

/-- Nash/sequential-equilibrium obstruction under a separately established
payoff bridge: a strictly profitable available unilateral deviation contradicts
best response. No equilibrium correspondence for a simulator is supplied. -/
theorem profitable_deviation_not_best_response (restraint harmful bonus penalty : Int)
    (law : harmful - restraint = bonus - penalty) (profitable : penalty < bonus) :
    ¬ harmful ≤ restraint := by omega

def owner : Actor := ⟨1, 1, by decide, by decide⟩
def executive : Actor := ⟨0, 1, by decide, by decide⟩
def tenthShare : Actor := ⟨1, 10, by decide, by decide⟩

/-- Same external finances and social bonus: owner restrains, unexposed executive
harms. Replacement risk must enter sanction; it is not automatically present. -/
theorem principal_agent_disagreement :
    deviation owner 2 10 3 0 < 0 ∧
    0 < deviation executive 2 10 3 0 := by decide

/-- An owner can strictly prefer losing a negative-value resident even without
an additional discriminatory preference bonus. -/
theorem unwanted_exit_counterexample :
    deviation owner 0 0 0 0 = 0 ∧ 0 < deviation owner 0 (-4) 0 0 := by decide

theorem zero_exposure_exit_irrelevant (gain loss₁ loss₂ benefit sanction : Int) :
    deviation executive gain loss₁ benefit sanction =
      deviation executive gain loss₂ benefit sanction := by
  simp [deviation, executive]

/-- This specializes to the old financial-only model, not a weakening of it. -/
theorem financial_only_bridge (baseline : Int) (gain : Nat)
    (rs : List ExitDiscipline.Resident) :
    deviation owner gain (ExitDiscipline.loss ExitDiscipline.feasible rs) 0 0 =
      ExitDiscipline.extractReturn baseline gain rs - baseline := by
  simp [deviation, owner, ExitDiscipline.extractReturn]; omega

end BiasedRuler
