import Std

namespace StandbyExitNotice

-- Each count is weighted by the same ticket mass. X's priority is fixed.
abbrev RouteCounts := Int × Int × Int

def exclusive (xOnly yOnly both : Int) (openC : Bool) : RouteCounts :=
  (xOnly + both, 0, if openC then yOnly + both else 0)

def standby (xOnly yOnly both : Int) (openC : Bool) (notice cutoff : Nat) :
    RouteCounts :=
  (xOnly + both, yOnly, if openC && decide (notice ≤ cutoff) then both else 0)

def bUse (r : RouteCounts) : Int := r.1 + r.2.1

def exits (r : RouteCounts) : Int := bUse r + r.2.2

def yScore (r : RouteCounts) : Int := 10 * r.2.1 + 4 * r.2.2

def margin (gain xLoss yBLoss yCLoss : Int) (r : RouteCounts) : Int :=
  gain - xLoss * r.1 - yBLoss * r.2.1 - yCLoss * r.2.2

theorem standby_adds_b_use (x y xy : Int) (openC : Bool) (notice cutoff : Nat) :
    bUse (standby x y xy openC notice cutoff) -
      bUse (exclusive x y xy openC) = y := by
  simp [bUse, standby, exclusive]
  omega

theorem timely_preserves_exits (x y xy : Int) {notice cutoff : Nat}
    (h : notice ≤ cutoff) :
    exits (standby x y xy true notice cutoff) = exits (exclusive x y xy true) := by
  simp [exits, bUse, standby, exclusive, h]
  omega

theorem late_loses_joint_ready_exits (x y xy : Int) {notice cutoff : Nat}
    (h : cutoff < notice) :
    exits (exclusive x y xy true) - exits (standby x y xy true notice cutoff) = xy := by
  simp [exits, bUse, standby, exclusive, Nat.not_le.mpr h]
  omega

theorem closed_c_standby_adds_exits (x y xy : Int) (notice cutoff : Nat) :
    exits (standby x y xy false notice cutoff) -
      exits (exclusive x y xy false) = y := by
  simp [exits, bUse, standby, exclusive]
  omega

theorem late_standby_can_win_privately (x y xy : Int) {notice cutoff : Nat}
    (late : cutoff < notice) (tradeoff : 2 * xy < 3 * y) (positive : 0 < y) :
    yScore (exclusive x y xy true) < yScore (standby x y xy true notice cutoff) ∧
      0 < yScore (standby x y xy true notice cutoff) := by
  simp [yScore, standby, exclusive, Nat.not_le.mpr late]
  omega

-- Two equiprobable tickets: Y is ready in both, X in one. Gains
-- are scaled to two tickets. The formal witness has no floating point.
theorem two_ticket_witness :
    (yScore (exclusive 0 1 1 true), yScore (standby 0 1 1 true 2 1)) = (8, 10) ∧
    (bUse (exclusive 0 1 1 true), bUse (standby 0 1 1 true 2 1)) = (1, 2) ∧
    (exits (exclusive 0 1 1 true), exits (standby 0 1 1 true 2 1)) = (3, 2) ∧
    (margin 12 4 6 6 (exclusive 0 1 1 true),
      margin 12 4 6 6 (standby 0 1 1 true 2 1),
      margin 12 4 6 6 (standby 0 1 1 true 1 1)) = (-4, 2, -4) := by
  decide

end StandbyExitNotice
