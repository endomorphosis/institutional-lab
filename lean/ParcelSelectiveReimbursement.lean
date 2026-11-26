import Std

/-! Cash accounting for several local options sharing one capped tax category.
Rows record nonnegative losses after compression and internal payments from the
initiating fund. All amounts use one exact common-denominator unit. -/
namespace ParcelSelectiveReimbursement

structure Rival where
  loss : Nat
  paid : Nat

def loss (rs : List Rival) : Nat := (rs.map Rival.loss).sum
def paid (rs : List Rival) : Nat := (rs.map Rival.paid).sum
def residual (rs : List Rival) : Nat := (rs.map (fun r => r.loss - r.paid)).sum
def withinLoss (rs : List Rival) : Prop := ∀ r ∈ rs, r.paid ≤ r.loss
def initiatorNet (gross : Int) (rs : List Rival) : Int := gross - paid rs
def combinedTax (gross : Int) (rs : List Rival) : Int := gross - loss rs

/-- Payouts plus remaining losses equal original losses if no row is overpaid. -/
theorem partition (rs : List Rival) (h : withinLoss rs) :
    paid rs + residual rs = loss rs := by
  induction rs with
  | nil => rfl
  | cons r tail ih =>
    have hr := h r (by simp)
    have ht : withinLoss tail := fun r' hm => h r' (by simp [hm])
    have he := ih ht
    simp only [paid, residual, loss, List.map_cons, List.sum_cons] at he ⊢
    omega

/-- A gain after transfers is new tax plus uncompensated displacement. -/
theorem net_equals_tax_plus_residual (gross : Int) (rs : List Rival) (h : withinLoss rs) :
    initiatorNet gross rs = combinedTax gross rs + (residual rs : Int) := by
  have hp := partition rs h
  unfold initiatorNet combinedTax
  omega

/-- Internal transfers cannot add cash to the category as a whole. -/
theorem posttransfer_conservation (gross : Int) (rs : List Rival) (h : withinLoss rs) :
    initiatorNet gross rs - (residual rs : Int) = combinedTax gross rs := by
  have hn := net_equals_tax_plus_residual gross rs h
  omega

/-- Zero residual requires every displaced fund to be made whole. -/
theorem residual_zero_iff_full (rs : List Rival) (h : withinLoss rs) :
    residual rs = 0 ↔ ∀ r ∈ rs, r.paid = r.loss := by
  induction rs with
  | nil => simp [residual]
  | cons r tail ih =>
    have hr := h r (by simp)
    have ht : withinLoss tail := fun r' hm => h r' (by simp [hm])
    have he := ih ht
    change (r.loss - r.paid + residual tail = 0) ↔ _
    simp only [List.mem_cons, forall_eq_or_imp]
    rw [← he]
    omega

/-- With zero new tax, a positive initiating gain means at least one fund was shortpaid. -/
theorem binding_gain_iff_shortpayment (gross : Int) (rs : List Rival) (h : withinLoss rs)
    (binding : combinedTax gross rs = 0) :
    0 < initiatorNet gross rs ↔ ∃ r ∈ rs, r.paid < r.loss := by
  rw [net_equals_tax_plus_residual gross rs h, binding, Int.zero_add]
  constructor
  · intro hp
    by_cases hn : ∃ r ∈ rs, r.paid < r.loss
    · exact hn
    · exfalso
      have hf : ∀ r ∈ rs, r.paid = r.loss := by
        intro r hm
        have hle := h r hm
        have hge : ¬ r.paid < r.loss := fun hs => hn ⟨r, hm, hs⟩
        omega
      have hz := (residual_zero_iff_full rs h).mpr hf
      omega
  · rintro ⟨r, hm, hs⟩
    have hn : residual rs ≠ 0 := fun hz => by
      have he := (residual_zero_iff_full rs h).mp hz r hm
      omega
    omega

end ParcelSelectiveReimbursement
