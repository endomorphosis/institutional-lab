import Std
set_option autoImplicit false

namespace MedicaidAppealRemedy

def lower (n t f : Int) : Int := max 0 (t+f-n)
def upper (t f : Int) : Int := min t f
def feasible (n t f x : Int) : Prop :=
  0 ≤ x ∧ 0 ≤ t-x ∧ 0 ≤ f-x ∧ 0 ≤ n-t-f+x

theorem overlap_iff (n t f x : Int) :
    feasible n t f x ↔ lower n t f ≤ x ∧ x ≤ upper t f := by
  simp only [feasible, lower, upper]
  omega

theorem both_edges_feasible (n t f : Int)
    (ht : 0 ≤ t ∧ t ≤ n) (hf : 0 ≤ f ∧ f ≤ n) :
    feasible n t f (lower n t f) ∧ feasible n t f (upper t f) := by
  simp only [feasible, lower, upper]
  omega

theorem complements (n t f : Int) :
    lower n t (n-f) = t-upper t f ∧ upper t (n-f) = t-lower n t f := by
  simp only [lower, upper]
  omega

theorem pooled_interval_contains_two (n₁ n₂ t₁ t₂ f₁ f₂ : Int) :
    lower (n₁+n₂) (t₁+t₂) (f₁+f₂) ≤ lower n₁ t₁ f₁ + lower n₂ t₂ f₂ ∧
    upper t₁ f₁ + upper t₂ f₂ ≤ upper (t₁+t₂) (f₁+f₂) := by
  simp only [lower, upper]
  omega

theorem reconciled_counts_can_hide_both_discrepancies :
    (9 : Int) + 11 = 10 + 10 ∧ (9 : Int) ≠ 10 ∧ (11 : Int) ≠ 10 := by decide

end MedicaidAppealRemedy
