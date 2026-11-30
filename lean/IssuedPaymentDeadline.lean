import Std

namespace IssuedPaymentDeadline

-- Guaranteed and possible late counts partition the ambiguity in straddling bins.
theorem tail_bounds (guaranteed ambiguous actual : Nat)
    (h : actual ≤ ambiguous) :
    guaranteed ≤ guaranteed + actual ∧ guaranteed + actual ≤ guaranteed + ambiguous := by
  omega

theorem tail_every_integer_attainable (guaranteed ambiguous target : Nat)
    (hlo : guaranteed ≤ target) (hhi : target ≤ guaranteed+ambiguous) :
    ∃ actual : Nat, actual ≤ ambiguous ∧ target = guaranteed+actual := by
  exact ⟨target-guaranteed, by omega, by omega⟩

theorem disjoint_intervals_imply_increase (baseUpper newLower baseNow newNow : Int)
    (hb : baseNow ≤ baseUpper) (hn : newLower ≤ newNow)
    (sep : baseUpper < newLower) : baseNow < newNow := by omega

theorem difference_interval (lo₁ x hi₁ lo₂ y hi₂ : Int)
    (hx : lo₁ ≤ x ∧ x ≤ hi₁) (hy : lo₂ ≤ y ∧ y ≤ hi₂) :
    lo₁-hi₂ ≤ x-y ∧ x-y ≤ hi₁-lo₂ := by omega

end IssuedPaymentDeadline
