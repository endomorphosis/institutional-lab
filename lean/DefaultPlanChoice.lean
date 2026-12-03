import Std

/-! Finite accounting for plan IDs. A prior plan, a no-action default and
the selected plan are three distinct fields, not necessarily distinct IDs. -/
namespace DefaultPlanChoice

structure Choice where
  prior : Nat
  defaultPlan : Nat
  selected : Nat

def changes (x y : Nat) : Nat :=
  if x = y then 0 else 1

def countChanges (fromPlan toPlan : Choice → Nat) : List Choice → Nat
  | [] => 0
  | r :: rs => changes (fromPlan r) (toPlan r) + countChanges fromPlan toPlan rs

def actualChanges := countChanges Choice.prior Choice.selected
def defaultChanges := countChanges Choice.prior Choice.defaultPlan
def offDefault := countChanges Choice.defaultPlan Choice.selected

private theorem triangle (a b c : Nat) :
    changes a c ≤ changes a b + changes b c := by
  by_cases hab : a = b
  · subst b
    simp [changes]
  · by_cases hbc : b = c
    · subst c
      simp [changes, hab]
    · by_cases hac : a = c <;> simp [changes, hab, hbc, hac]

private theorem symm (a b : Nat) : changes a b = changes b a := by
  simp [changes, eq_comm]

/-- If all three comparisons refer to the same population, no single type
    of change can exceed the sum of the other two. -/
theorem count_triangle (rows : List Choice) :
    actualChanges rows ≤ defaultChanges rows + offDefault rows ∧
    defaultChanges rows ≤ actualChanges rows + offDefault rows ∧
    offDefault rows ≤ actualChanges rows + defaultChanges rows := by
  induction rows with
  | nil => decide
  | cons r rs ih =>
    have h₁ := triangle r.prior r.defaultPlan r.selected
    have h₂ := triangle r.prior r.selected r.defaultPlan
    have h₃ := triangle r.defaultPlan r.prior r.selected
    rw [symm r.selected r.defaultPlan] at h₂
    rw [symm r.defaultPlan r.prior] at h₃
    rcases ih with ⟨i₁, i₂, i₃⟩
    unfold actualChanges defaultChanges offDefault at *
    simp only [countChanges]
    omega

/-- Even observing both prospective IDs rather than just a margin does not
    identify actual changes from prior plans if the prior field is absent. -/
theorem same_prospective_choices_different_actual :
    ∃ a b : List Choice,
      a.map (fun r => (r.defaultPlan, r.selected)) =
        b.map (fun r => (r.defaultPlan, r.selected)) ∧
      offDefault a = 1 ∧ offDefault b = 1 ∧
      actualChanges a = 0 ∧ actualChanges b = 2 := by
  refine ⟨[⟨1, 0, 1⟩, ⟨0, 0, 0⟩], [⟨0, 0, 1⟩, ⟨1, 0, 0⟩], ?_⟩
  decide

end DefaultPlanChoice
