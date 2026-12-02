import Std

/-! A unit-quota fixture. F accepts A then B; R accepts only A.
All listed edges rank above remaining at origin. The Boolean priority
indicates whether destination A strictly prefers F to R. -/
namespace StableExitAdmission

inductive Slot where
  | origin | a | b
  deriving DecidableEq, Repr

open Slot

def feasible (f r : Slot) : Bool :=
  r != b && (f == origin || r == origin || f != r)

-- F–A can block an empty A or displace R when A prioritizes F.
-- F–B can block only when F remains at origin (R cannot use B).
-- R–A can block an empty A or displace F when A prioritizes R.
def stable (fFirst : Bool) (f r : Slot) : Bool :=
  feasible f r &&
  !(f != a && (r != a || fFirst)) &&
  !(f == origin) &&
  !(r != a && (f != a || !fFirst))

def payoffGap (gain flexLoss restrictedLoss : Int) (f r : Slot) : Int :=
  gain - ((if f == origin then 0 else flexLoss) +
          (if r == origin then 0 else restrictedLoss))

theorem full_feasible_unique (f r : Slot) :
    (feasible f r = true ∧ f ≠ origin ∧ r ≠ origin) ↔ (f = b ∧ r = a) := by
  cases f <;> cases r <;> decide

theorem flexible_priority_unique (f r : Slot) :
    stable true f r = true ↔ (f = a ∧ r = origin) := by
  cases f <;> cases r <;> decide

theorem restricted_priority_unique (f r : Slot) :
    stable false f r = true ↔ (f = b ∧ r = a) := by
  cases f <;> cases r <;> decide

theorem strict_payoff_reversal (g lF lR : Int) (hF : lF < g)
    (hBoth : g < lF + lR) (f₁ r₁ f₂ r₂ : Slot)
    (h₁ : stable true f₁ r₁ = true) (h₂ : stable false f₂ r₂ = true) :
    0 < payoffGap g lF lR f₁ r₁ ∧ payoffGap g lF lR f₂ r₂ < 0 := by
  obtain ⟨rfl, rfl⟩ := (flexible_priority_unique _ _).mp h₁
  obtain ⟨rfl, rfl⟩ := (restricted_priority_unique _ _).mp h₂
  simp [payoffGap]
  omega

end StableExitAdmission
