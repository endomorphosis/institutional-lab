import Lean

namespace FundedCashBridge

def closeCash (opening receipts outlays netLoans : Int) : Int :=
  opening + receipts - outlays + netLoans

def closeDebt (opening netLoans : Int) : Int :=
  opening + netLoans

def endpointGap (opening receipts outlays : Int) : Int :=
  max 0 (-closeCash opening receipts outlays 0)

theorem signed_rollforward (c d r₁ r₂ e₁ e₂ l₁ l₂ : Int) :
    closeCash (closeCash c r₁ e₁ l₁) r₂ e₂ l₂ =
      closeCash c (r₁ + r₂) (e₁ + e₂) (l₁ + l₂) ∧
    closeDebt (closeDebt d l₁) l₂ = closeDebt d (l₁ + l₂) := by
  unfold closeCash closeDebt
  omega

theorem borrowing_cancels_in_cash_less_debt (c d r e l : Int) :
    closeCash c r e l - closeDebt d l = closeCash c r e 0 - d := by
  unfold closeCash closeDebt
  omega

theorem endpoint_gap_eq_debt_when_cash_zero (c r e l : Int)
    (hc : closeCash c r e l = 0) (hl : 0 ≤ l) :
    endpointGap c r e = closeDebt 0 l := by
  simp only [endpointGap, closeCash, closeDebt] at *
  omega

theorem endpoint_gap_le_debt (c r e l : Int)
    (hc : 0 ≤ closeCash c r e l) (hl : 0 ≤ l) :
    endpointGap c r e ≤ closeDebt 0 l := by
  simp only [endpointGap, closeCash, closeDebt] at *
  omega

end FundedCashBridge
