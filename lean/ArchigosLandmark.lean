import Std.Tactic

namespace ArchigosLandmark

/-- With no reentry within a spell, late exits and continuing
    spells partition the risk set; early exits complete the start cohort. -/
def atRisk (lateExit continuing : Nat) : Nat := lateExit + continuing

def starts (earlyExit lateExit continuing : Nat) : Nat :=
  earlyExit + atRisk lateExit continuing

/-- All-start dilution moves early-exit mass into the continuation numerator. -/
theorem diluted_continuing_mass (e x c : Nat) :
    starts e x c - x = e + c := by
  unfold starts atRisk
  omega

/-- Dilution inflates continuation strictly when both early and late
    exits occur. Products compare fractions without division. -/
theorem diluted_continuing_strict_iff (e x c : Nat) :
    c * starts e x c < (e + c) * atRisk x c ↔ 0 < e * x := by
  unfold starts atRisk
  simp only [Nat.add_mul, Nat.mul_add]
  rw [Nat.mul_comm c e]
  omega

/-- For a homogeneous optional class and a fixed attained per-spell score
    `score`, adding its members cannot push the completed mean below the
    base mean exactly when its score is no lower than the base mean.
    State this with positive counts and denominator-cleared comparisons. -/
theorem optional_direction (total score n k : Int) (hk : 0 < k) :
    total * (n + k) ≤ (total + k * score) * n ↔ total ≤ score * n := by
  rw [Int.mul_add, Int.add_mul]
  have h : k * score * n = score * n * k := by ac_rfl
  rw [h, Int.add_le_add_iff_left]
  exact ⟨fun h => Int.le_of_mul_le_mul_right h hk,
         fun h => Int.mul_le_mul_of_nonneg_right h (Int.le_of_lt hk)⟩

end ArchigosLandmark
