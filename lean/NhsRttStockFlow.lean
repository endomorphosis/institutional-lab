import Std

/-! Signed accounting and observation bounds, not clinical or causal statements. -/
namespace NhsRttStockFlow

def residual (opening starts completed closing : Int) : Int :=
  opening + starts - completed - closing

theorem residual_equals_stock_decline_plus_start_excess (o s p c : Int) :
    residual o s p c = (o - c) + (s - p) := by
  unfold residual
  omega

theorem residual_adds_over_two_functions (oa sa pa ca ob sb pb cb : Int) :
    residual (oa + ob) (sa + sb) (pa + pb) (ca + cb) =
      residual oa sa pa ca + residual ob sb pb cb := by
  unfold residual
  omega

theorem signed_components_attain_minima (r : Int) :
    max r 0 - max (-r) 0 = r := by omega

theorem any_balancing_components_bound (r outflow inflow : Int)
    (ho : 0 ≤ outflow) (hi : 0 ≤ inflow) (h : outflow - inflow = r) :
    max r 0 ≤ outflow ∧ max (-r) 0 ≤ inflow := by omega

theorem common_cancellation_preserves_residual (outflow inflow k : Int) :
    (outflow + k) - (inflow + k) = outflow - inflow := by omega

theorem treated_within_reported_bounds (admitted nonAdmitted treatedNonAdmitted : Nat)
    (h : treatedNonAdmitted ≤ nonAdmitted) :
    admitted ≤ admitted + treatedNonAdmitted ∧
      admitted + treatedNonAdmitted ≤ admitted + nonAdmitted := by omega

theorem both_treatment_endpoints_respect_same_completion_split (admitted nonAdmitted : Nat) :
    admitted + (0 + nonAdmitted) = admitted + nonAdmitted ∧
      admitted + (nonAdmitted + 0) = admitted + nonAdmitted := by simp

end NhsRttStockFlow
