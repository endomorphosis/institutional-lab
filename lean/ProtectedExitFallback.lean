import Std

namespace ProtectedExitFallback

-- Only-Y and jointly-ready tickets are kept distinct. Each route field
-- is an integer count at one common scale, not a probability.
structure RouteCounts where
  xb : Int
  yb : Int
  yc : Int
  zc : Int

def reoffer (release lag cutoff : Nat) : Bool :=
  decide (release + lag ≤ cutoff)

def unprotected (neither yOnly xOnly both : Int) : RouteCounts :=
  ⟨xOnly + both, yOnly, 0, neither + yOnly + xOnly + both⟩

def reserved (neither yOnly xOnly both : Int) (lag : Nat) : RouteCounts :=
  ⟨xOnly + both, yOnly, both, neither + xOnly + if reoffer 1 lag 1 then yOnly else 0⟩

def exits (r : RouteCounts) : Int := r.xb + r.yb + r.yc + r.zc

def yScore (r : RouteCounts) : Int := 10 * r.yb + 4 * r.yc

def directYScore (yOnly both : Int) : Int := 4 * (yOnly + both)

def margin (gain yBLoss zLoss : Int) (r : RouteCounts) : Int :=
  gain - 4 * r.xb - yBLoss * r.yb - 6 * r.yc - zLoss * r.zc

theorem reoffer_at_deadline (lag : Nat) :
    reoffer 1 lag 1 = true ↔ lag = 0 := by
  simp [reoffer]
  omega

theorem on_time_transfers_fallback_without_losing_exits (n y x xy : Int) :
    (reserved n y x xy 0).yc - (unprotected n y x xy).yc = xy ∧
    (unprotected n y x xy).zc - (reserved n y x xy 0).zc = xy ∧
    exits (reserved n y x xy 0) = exits (unprotected n y x xy) := by
  simp [exits, reserved, unprotected, reoffer]
  omega

theorem late_release_loses_only_y_ticket_exits (n y x xy : Int) (k : Nat) :
    exits (unprotected n y x xy) - exits (reserved n y x xy (k + 1)) = y := by
  have h : ¬ 1 + (k + 1) ≤ 1 := by omega
  simp [exits, reserved, unprotected, reoffer, h]
  omega

theorem protection_beats_direct_iff (n y x xy : Int) (lag : Nat) :
    directYScore y xy < yScore (reserved n y x xy lag) ↔ 0 < y := by
  simp [directYScore, yScore, reserved]
  omega

theorem unprotected_beats_direct_iff (n y x xy : Int) :
    directYScore y xy < yScore (unprotected n y x xy) ↔ 2 * xy < 3 * y := by
  simp [directYScore, yScore, unprotected]
  omega

theorem late_reoffer_margin_change (n y x xy gain yLoss zLoss : Int) (k : Nat) :
    margin gain yLoss zLoss (reserved n y x xy (k + 1)) =
      margin gain yLoss zLoss (reserved n y x xy 0) + zLoss * y := by
  have h : ¬ 1 + (k + 1) ≤ 1 := by omega
  simp [margin, reserved, reoffer, h, Int.mul_add]
  omega

theorem four_ticket_witness :
    (exits (unprotected 0 2 0 2), exits (reserved 0 2 0 2 0),
      exits (reserved 0 2 0 2 1)) = (8, 8, 6) ∧
    (margin 41 6 5 (unprotected 0 2 0 2),
      margin 41 6 5 (reserved 0 2 0 2 0),
      margin 41 6 5 (reserved 0 2 0 2 1)) = (1, -1, 9) := by
  decide

end ProtectedExitFallback
