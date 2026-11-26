import Lean

namespace RecurringVoucherPayer

def hap : List (Nat × Bool) → Nat
  | [] => 0
  | (amount, _) :: rest => amount + hap rest

def reimbursement : List (Nat × Bool) → Nat
  | [] => 0
  | (amount, bills) :: rest => (if bills then amount else 0) + reimbursement rest

def absorbed : List (Nat × Bool) → Nat
  | [] => 0
  | (amount, bills) :: rest => (if bills then 0 else amount) + absorbed rest

theorem combined_net_eq_hap (periods : List (Nat × Bool)) :
    absorbed periods + reimbursement periods = hap periods := by
  induction periods with
  | nil => rfl
  | cons period rest ih =>
    rcases period with ⟨amount, bills⟩
    cases bills <;> simp [hap, reimbursement, absorbed] <;> omega

theorem host_cash_minus_transfer_eq_absorbed (periods : List (Nat × Bool)) :
    hap periods - reimbursement periods = absorbed periods := by
  have h := combined_net_eq_hap periods
  omega

theorem matched_hap (amounts : List Nat) (bills : Bool) :
    hap (amounts.map fun amount => (amount, bills)) = amounts.sum := by
  induction amounts with
  | nil => rfl
  | cons amount rest ih => simp [hap, ih]

theorem full_billing (amounts : List Nat) :
    reimbursement (amounts.map fun amount => (amount, true)) = amounts.sum := by
  induction amounts with
  | nil => rfl
  | cons amount rest ih => simp [reimbursement, ih]

theorem no_billing (amounts : List Nat) :
    reimbursement (amounts.map fun amount => (amount, false)) = 0 := by
  induction amounts with
  | nil => rfl
  | cons amount rest ih => simp [reimbursement, ih]

theorem host_burden_swap (amounts : List Nat) :
    absorbed (amounts.map fun amount => (amount, true)) = 0 ∧
    absorbed (amounts.map fun amount => (amount, false)) = amounts.sum := by
  have hb := host_cash_minus_transfer_eq_absorbed (amounts.map fun amount => (amount, true))
  have ha := host_cash_minus_transfer_eq_absorbed (amounts.map fun amount => (amount, false))
  rw [matched_hap, full_billing, Nat.sub_self] at hb
  rw [matched_hap, no_billing, Nat.sub_zero] at ha
  exact ⟨hb.symm, ha.symm⟩

end RecurringVoucherPayer
