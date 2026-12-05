import AdmissionOnlyCeiling

namespace DestinationAdmission

open AdmissionOnlyCeiling

def fitsAt (destination : Fin 3) (policy : Fin 3 → Nat)
    (occupied incoming physical : Nat) : Prop :=
  fits occupied incoming physical (policy destination)

theorem quote_local_at_fixed_load (destination : Fin 3) (left right : Fin 3 → Nat)
    (occupied incoming physical : Nat) (same : left destination = right destination) :
    fitsAt destination left occupied incoming physical ↔
      fitsAt destination right occupied incoming physical := by
  unfold fitsAt
  rw [same]

theorem equal_sum_can_change_both_routes :
    let left : Fin 3 → Nat := fun d => if d.val = 0 then 16 else if d.val = 1 then 10 else 11
    let right : Fin 3 → Nat := fun d => if d.val = 0 then 16 else if d.val = 1 then 11 else 10
    left 0 + left 1 + left 2 = right 0 + right 1 + right 2 ∧
      ¬ fitsAt 1 left 10 1 16 ∧ fitsAt 1 right 10 1 16 ∧
      fitsAt 2 left 10 1 16 ∧ ¬ fitsAt 2 right 10 1 16 := by
  simp [fitsAt, fits] <;> decide

end DestinationAdmission
