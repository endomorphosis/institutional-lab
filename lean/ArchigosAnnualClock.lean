import Std.Tactic

/-! An integer-scaled constant annual survival clock. s/(s+x) is the
one-year continuation probability when s+x is positive. This proves
conservation of spell mass, not constant hazards in historical data. -/
namespace ArchigosAnnualClock

def exited (s x : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => x * s^n + (s+x) * exited s x n

/-- After n years the denominator is (s+x)^n and the number of units
still in the spell is s^n. Exit mass is absorbing. -/
theorem mass_conserved (s x n : Nat) :
    s^n + exited s x n = (s+x)^n := by
  induction n with
  | zero => simp [exited]
  | succ n ih =>
    calc
      s^(n+1) + exited s x (n+1) = (s+x) * (s^n + exited s x n) := by
        simp only [exited, Nat.pow_succ, Nat.mul_add, Nat.add_mul]
        ac_rfl
      _ = (s+x)^(n+1) := by rw [ih, Nat.pow_succ, Nat.mul_comm (s+x)]

/-- A cause with zero annual entry into its absorbing state stays absent. -/
theorem no_exits_when_zero (s n : Nat) : exited s 0 n = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [exited, ih]

/-- Tracking two terminal causes separately or together gives the same
terminal mass when the same survival probability is used. -/
def cause (d s x : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => x * s^n + d * cause d s x n

theorem causes_add (d s x y n : Nat) :
    cause d s (x+y) n = cause d s x n + cause d s y n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [cause, Nat.add_mul, ih, Nat.mul_add]
    ac_rfl

end ArchigosAnnualClock
