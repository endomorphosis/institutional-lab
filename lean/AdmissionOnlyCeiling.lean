import Std

namespace AdmissionOnlyCeiling

def fits (occupied incoming physical policy : Nat) : Prop :=
  occupied + incoming ≤ min physical policy

theorem fits_iff_both (o n h p : Nat) :
    fits o n h p ↔ o+n ≤ h ∧ o+n ≤ p := by
  unfold fits
  omega

theorem policy_at_physical_is_neutral (o n h : Nat) :
    fits o n h h ↔ o+n ≤ h := by
  rw [fits_iff_both]
  omega

theorem widening_only_capacity_predicate (o n h p q : Nat) (hpq : p ≤ q)
    (admitted : fits o n h p) :
    fits o n h q := by
  rw [fits_iff_both] at admitted ⊢
  omega

theorem over_policy_cannot_add_household (o n h p : Nat) (hpo : p ≤ o) (hn : 0 < n) :
    ¬ fits o n h p := by
  rw [fits_iff_both]
  omega

end AdmissionOnlyCeiling
