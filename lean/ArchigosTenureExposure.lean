import Std.Tactic

/-! Integer-scaled, nonnegative anniversary exposure. Fixed first and
last margins and freely varying monotone interior margins. -/
namespace ArchigosTenureExposure

def value (w1 w2 w3 w4 w5 s1 s2 s3 s4 s5 : Nat) : Nat :=
  w1*s1 + w2*s2 + w3*s3 + w4*s4 + w5*s5

def feasible (s1 s2 s3 s4 s5 : Nat) : Prop :=
  s5 ≤ s4 ∧ s4 ≤ s3 ∧ s3 ≤ s2 ∧ s2 ≤ s1

theorem bounds (w1 w2 w3 w4 w5 s1 s2 s3 s4 s5 : Nat)
    (h : feasible s1 s2 s3 s4 s5) :
    value w1 w2 w3 w4 w5 s1 s5 s5 s5 s5 ≤ value w1 w2 w3 w4 w5 s1 s2 s3 s4 s5 ∧
    value w1 w2 w3 w4 w5 s1 s2 s3 s4 s5 ≤ value w1 w2 w3 w4 w5 s1 s1 s1 s1 s5 := by
  unfold feasible at h
  have a := Nat.mul_le_mul_left w2 (show s5 ≤ s2 by omega)
  have b := Nat.mul_le_mul_left w3 (show s5 ≤ s3 by omega)
  have c := Nat.mul_le_mul_left w4 h.1
  have d := Nat.mul_le_mul_left w2 h.2.2.2
  have e := Nat.mul_le_mul_left w3 (show s3 ≤ s1 by omega)
  have f := Nat.mul_le_mul_left w4 (show s4 ≤ s1 by omega)
  unfold value
  omega

theorem witnesses (s1 s5 : Nat) (h : s5 ≤ s1) :
    feasible s1 s5 s5 s5 s5 ∧ feasible s1 s1 s1 s1 s5 := by
  unfold feasible
  omega

theorem strict_reversal (baseline low actual gain : Nat)
    (a : baseline < gain) (b : gain < low) (c : low ≤ actual) :
    (0 : Int) < (gain : Int) - baseline ∧ (gain : Int) - actual < 0 := by
  omega

/-- A disjoint archived exposure envelope below the gain and a training
envelope above it imply opposite signs, for any two admissible values. -/
theorem transfer_reversal (train actual trainLow archiveHigh gain : Int)
    (tar : actual ≤ archiveHigh) (now : archiveHigh < gain)
    (old : gain < trainLow) (fit : trainLow ≤ train) :
    gain - train < 0 ∧ 0 < gain - actual := by
  omega

end ArchigosTenureExposure
