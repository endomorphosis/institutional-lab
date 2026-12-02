import Std

namespace SuccessorDelaySurvival

/-- A common integer scale represents the expected value per nominal unit at
    a collection date (discount times survival-to-date). -/
def datedBill (reached : Bool) (units dateWeight : Nat) : Nat :=
  if reached then units * dateWeight else 0

/-- The catch-up bill and on-date bill share one survival-to-collection weight. -/
theorem shared_collection (reached : Bool) (arrears current dateWeight : Nat) :
    datedBill reached (arrears + current) dateWeight =
      datedBill reached arrears dateWeight + datedBill reached current dateWeight := by
  cases reached <;> simp [datedBill, Nat.add_mul]

/-- Moving one complete catch-up block to a later collection date cannot
    increase its value when later reach implies earlier reach and weights
    do not increase. All other cash dates are held fixed. -/
theorem later_collection_le (early late : Bool) (units oldWeight newWeight : Nat)
    (reach : late = true → early = true) (weight : newWeight ≤ oldWeight) :
    datedBill late units newWeight ≤ datedBill early units oldWeight := by
  cases late with
  | false => simp [datedBill]
  | true =>
    rw [reach rfl]
    simpa [datedBill] using Nat.mul_le_mul_left units weight

/-- At a fixed reached date, the same number of bills cannot be worth less
    at a larger assumed survival factor. The common discount is fixed. -/
theorem survival_factor_monotone (reached : Bool) (units discount p q : Nat)
    (h : p ≤ q) :
    datedBill reached units (discount * p) ≤ datedBill reached units (discount * q) := by
  cases reached
  · simp [datedBill]
  · simpa [datedBill] using Nat.mul_le_mul_left units (Nat.mul_le_mul_left discount h)

end SuccessorDelaySurvival
