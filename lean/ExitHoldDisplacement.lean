import Std
set_option autoImplicit false

namespace ExitHoldDisplacement

def canFill (release lag deadline : Nat) : Prop := release + lag ≤ deadline

theorem late_reoffer_implies_early (lag deadline : Nat)
    (late : canFill 1 lag deadline) : canFill 0 lag deadline := by
  simp only [canFill] at *
  omega

theorem early_only_boundary (lag deadline : Nat) :
    (canFill 0 lag deadline ∧ ¬ canFill 1 lag deadline) ↔ deadline = lag := by
  simp only [canFill]
  omega

-- Condition on X waiting in the short arm and holding in the new arm.
-- s late offers, f failures. Y can use the early release in this comparison.
def shortDepartures (s f : Nat) : Nat := s+(s+f)
def holdDepartures (s f : Nat) (lateUsable : Bool) : Nat :=
  s+f + if lateUsable then s else 0

theorem y_can_refill_same_total (s f : Nat) :
    holdDepartures s f true = shortDepartures s f := by
  simp [holdDepartures, shortDepartures] <;> omega

theorem early_only_strictly_displaces (s f : Nat) :
    holdDepartures s f false < shortDepartures s f ↔ 0 < s := by
  simp [holdDepartures, shortDepartures] <;> omega

-- With all early releases missed too, holding restores the f X exits
-- even when no Y exits can occur in either arm.
theorem no_reoffer_in_either_arm (s f : Nat) :
    holdDepartures s f false - s = f := by
  simp [holdDepartures]; omega

def shortLoss (s f xC yB : Int) : Int := s*xC+(s+f)*yB
def holdLoss (s f xB xC yB : Int) (lateUsable : Bool) : Int :=
  s*xC+f*xB+(if lateUsable then s*yB else 0)

theorem loss_delta_if_refilled (s f xB xC yB : Int) :
    holdLoss s f xB xC yB true - shortLoss s f xC yB = f*(xB-yB) := by
  simp only [holdLoss, shortLoss, if_true, Int.add_mul, Int.mul_sub]
  omega

theorem loss_delta_if_expired (s f xB xC yB : Int) :
    holdLoss s f xB xC yB false - shortLoss s f xC yB = f*xB-(s+f)*yB := by
  simp [holdLoss, shortLoss]
  omega

end ExitHoldDisplacement
