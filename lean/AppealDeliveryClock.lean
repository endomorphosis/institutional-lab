import Std.Tactic

namespace AppealDeliveryClock

/-- On total weight n, p successful branches; early chooses service on success,
    exit on failure. Late can instead choose certain exit or await. -/
theorem outcome_partition (n p : Int) :
    p + (n-p) = n := by omega

theorem early_resident_advantage (n p : Int) (hp : 0 ≤ p) (hn : p ≤ n) :
    10*p + 4*(n-p) ≥ 4*n ∧ 10*p + 4*(n-p) ≥ 10*p := by omega

theorem early_resident_strict_interior (n p : Int) (hp : 0 < p) (hn : p < n) :
    4*n < 10*p + 4*(n-p) ∧ 10*p < 10*p + 4*(n-p) := by omega

theorem late_first_tie (n p : Int) :
    (10*p = 4*n) ↔ 5*p = 2*n := by omega

theorem late_exit_change (n p l r : Int) :
    (p*r + (n-p)*l) - n*l = p*(r-l) := by
  rw [Int.sub_mul, Int.mul_sub]
  omega

theorem late_await_change (n p l r : Int) :
    (p*r + (n-p)*l) - p*r = (n-p)*l := by omega

theorem discipline_reversal (g early late : Int) :
    (0 < g-early ∧ g-late < 0 ↔ early < g ∧ g < late) ∧
    (g-early < 0 ∧ 0 < g-late ↔ late < g ∧ g < early) := by omega

end AppealDeliveryClock
