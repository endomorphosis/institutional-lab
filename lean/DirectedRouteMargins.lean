import Std.Tactic

namespace DirectedRouteMargins

/-- A cell and the other contributing cells partition each incidence margin. -/
theorem cell_bounded (cell rowRest colRest outbound inbound : Nat)
    (hr : cell + rowRest = outbound) (hc : cell + colRest = inbound) :
    cell ≤ min outbound inbound := by
  simp only [Nat.le_min]
  omega

/-- Pointwise restrictions, independent of how a feasible matrix is obtained. -/
theorem net_bounded (forward reverse forwardCap reverseCap : Nat)
    (hf : forward ≤ forwardCap) (hr : reverse ≤ reverseCap) :
    -(reverseCap : Int) ≤ (forward : Int) - (reverse : Int) ∧
      (forward : Int) - (reverse : Int) ≤ (forwardCap : Int) := by
  omega

/-- Conditional on two opposing corner witnesses, neither net bound can be tightened. -/
theorem net_extrema_attained (Feasible : Nat → Nat → Prop) (forwardCap reverseCap : Nat)
    (caps : ∀ a b, Feasible a b → a ≤ forwardCap ∧ b ≤ reverseCap)
    (low : Feasible 0 reverseCap) (high : Feasible forwardCap 0) :
    (∀ a b, Feasible a b → -(reverseCap : Int) ≤ (a : Int) - (b : Int) ∧
      (a : Int) - (b : Int) ≤ (forwardCap : Int)) ∧
    (∃ a b, Feasible a b ∧ (a : Int) - (b : Int) = -(reverseCap : Int)) ∧
    (∃ a b, Feasible a b ∧ (a : Int) - (b : Int) = (forwardCap : Int)) := by
  refine ⟨?_, ⟨0, reverseCap, low, by simp⟩, ⟨forwardCap, 0, high, by simp⟩⟩
  intro a b hab
  exact net_bounded a b forwardCap reverseCap (caps a b hab).1 (caps a b hab).2

end DirectedRouteMargins
