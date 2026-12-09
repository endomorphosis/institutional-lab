import Std

namespace DispatchAuthority

def reserveDelta4 (tickets privateValue reserveCost : Int) : Int :=
  tickets * privateValue - 4 * reserveCost

def callDelta4 (tickets privateValue callCost : Int) : Int :=
  tickets * (privateValue - callCost)

def canPay (treasury amount : Nat) : Bool := decide (amount ≤ treasury)

theorem reserve_vs_call (t g r c : Int) :
    callDelta4 t g c ≤ reserveDelta4 t g r ↔ 4 * r ≤ t * c := by
  simp only [reserveDelta4, callDelta4, Int.mul_sub]
  omega

theorem call_profitable_if_private_value_exceeds_cost
    {t g c : Int} (ht : 0 < t) (h : c < g) : 0 < callDelta4 t g c := by
  exact Int.mul_pos ht (by omega)

theorem source_with_positive_loss_dislikes_advance_staffing
    {t loss r : Int} (ht : 0 ≤ t) (hl : 0 ≤ loss) (hr : 0 < r) :
    reserveDelta4 t (-loss) r < 0 := by
  have hn : t * loss ≥ 0 := Int.mul_nonneg ht hl
  simp only [reserveDelta4, Int.mul_neg]
  omega

theorem positive_expected_return_does_not_make_call_affordable :
    0 < callDelta4 1 4 3 ∧ canPay 2 3 = false ∧ canPay 3 3 = true := by decide

theorem same_cash_opposite_response :
    reserveDelta4 2 (-5) 1 < 0 ∧ 0 < reserveDelta4 2 4 1 ∧
    canPay 1 1 = true ∧ canPay 1 3 = false := by decide

theorem staffing_cost_ties_are_possible :
    reserveDelta4 4 4 3 = callDelta4 4 4 3 ∧
    reserveDelta4 2 4 2 = 0 := by decide

theorem host_absorbs_cost_and_origin_margin_crosses :
    (9 : Int) > 0 ∧ (9 : Int) - 2*5 < 0 ∧ reserveDelta4 2 4 1 = 4 := by decide

end DispatchAuthority
