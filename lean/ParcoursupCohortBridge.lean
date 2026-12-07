import Std
set_option autoImplicit false

namespace ParcoursupCohortBridge

def gap (offered accepted : Int) : Int := max 0 (accepted-offered)

theorem no_capacity_violation_iff (o a : Int) :
    gap o a = 0 ↔ a ≤ o := by
  simp only [gap]
  omega

theorem necessary_off_diagonal (offered accepted same cross : Int)
    (hcap : same ≤ offered) (hs : 0 ≤ cross) (ht : same+cross = accepted) :
    gap offered accepted ≤ cross := by
  simp only [gap]
  omega

theorem diagonal_witness (offered accepted : Int)
    (ho : 0 ≤ offered) (ha : 0 ≤ accepted) :
    let same := min offered accepted
    same ≤ offered ∧ same ≤ accepted ∧ 0 ≤ same ∧
    same + gap offered accepted = accepted := by
  simp only [gap]
  omega

theorem pooling_can_only_reduce_lower_bound (o₁ o₂ a₁ a₂ : Int) :
    gap (o₁+o₂) (a₁+a₂) ≤ gap o₁ a₁ + gap o₂ a₂ := by
  simp only [gap]
  omega

theorem residual_capacity (totalO totalA diagonal : Int)
    (h : totalA ≤ totalO) (hd : diagonal ≤ totalA) :
    0 ≤ totalA-diagonal ∧ totalA-diagonal ≤ totalO-diagonal := by
  omega

-- Rows are offers and columns are acceptances. Both assignments fit the
-- same offered-by-label (2 each) and accepted-by-label (1 each) margins.
def twoByTwoFits (m11 m12 m21 m22 : Int) : Prop :=
  0 ≤ m11 ∧ 0 ≤ m12 ∧ 0 ≤ m21 ∧ 0 ≤ m22 ∧
  m11+m12 ≤ 2 ∧ m21+m22 ≤ 2 ∧ m11+m21 = 1 ∧ m12+m22 = 1

theorem equal_margins_distinct_assignments :
    twoByTwoFits 1 0 0 1 ∧ twoByTwoFits 0 1 1 0 ∧ gap 2 1 = 0 := by
  unfold twoByTwoFits gap
  decide

end ParcoursupCohortBridge
