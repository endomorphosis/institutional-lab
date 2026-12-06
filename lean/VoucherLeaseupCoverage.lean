import Std

namespace VoucherLeaseupCoverage

/-- If hidden searches can fill to U, the lowest rate assigns zero successes
    to all hidden searches. Division by positive denominators is external. -/
theorem all_rows_lower (n lo good hidden success u : Nat)
    (hlo : lo ≤ good) (hu : hidden ≤ u) :
    lo * (n + hidden) ≤ (good + success) * (n + u) := by
  exact Nat.mul_le_mul (by omega) (by omega)

/-- The largest rate gives every hidden search a success at maximum size.
    Apply the lower inequality to failures and take the complement. -/
theorem all_rows_upper (n hi good hidden success u : Nat)
    (hhi : hi ≤ n) (hg : good ≤ hi) (hs : success ≤ hidden) (hu : hidden ≤ u) :
    (good + success) * (n + u) ≤ (hi + u) * (n + hidden) := by
  have f := all_rows_lower n (n-hi) (n-good) hidden (hidden-success) u (by omega) hu
  have h1 : n-hi + (hi+u) = n+u := by omega
  have h2 : (n-good) + (hidden-success) + (good+success) = n+hidden := by omega
  have eq1 : (n-hi)*(n+hidden) + (hi+u)*(n+hidden) = (n+u)*(n+hidden) := by
    rw [← Nat.add_mul, h1]
  have eq2 : ((n-good)+(hidden-success))*(n+u) + (good+success)*(n+u) =
      (n+hidden)*(n+u) := by
    rw [← Nat.add_mul, h2]
  rw [Nat.mul_comm (n+hidden) (n+u)] at eq2
  omega

/-- The two extreme assignments attain the displayed cleared endpoints. -/
theorem endpoint_witnesses (lo hi u : Nat) (h : lo ≤ hi) :
    ∃ x y : Nat, lo ≤ x ∧ x ≤ hi ∧ y ≤ u ∧ x+y = lo ∧
      ∃ a b : Nat, lo ≤ a ∧ a ≤ hi ∧ b ≤ u ∧ a+b = hi+u := by
  exact ⟨lo, 0, by omega, h, by omega, by omega, hi, u, h, by omega, by omega, rfl⟩

/-- Doubled common-support weight/rate attribution, with offsets at both dates.
    Inputs are the four standardized means, scaled onto a common integer grid. -/
theorem two_order_decomposition (aa ab ba bb fullA fullB : Int) :
    2 * (fullB - fullA) =
      ((ab-aa) + (bb-ba)) + ((ba-aa) + (bb-ab)) +
      2 * ((fullB-bb) - (fullA-aa)) := by
  omega

end VoucherLeaseupCoverage
