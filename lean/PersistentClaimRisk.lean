import Lean

namespace PersistentClaimRisk

/-- Geometric sum at common integer scale d, with x in the same scale. -/
def geom (x d : Int) : Nat → Int
  | 0 => 0
  | n + 1 => d^n + x * geom x d n

theorem geom_nonneg (x d : Int) (hx : 0 ≤ x) (hd : 0 ≤ d) (n : Nat) :
    0 ≤ geom x d n := by
  induction n with
  | zero => simp [geom]
  | succ n ih =>
    have hp : 0 ≤ d^n := Int.pow_nonneg hd
    have hm := Int.mul_nonneg hx ih
    simp only [geom]
    omega

theorem geom_mono (x y d : Int) (hx : 0 ≤ x) (hxy : x ≤ y) (hd : 0 ≤ d) (n : Nat) :
    geom x d n ≤ geom y d n := by
  induction n with
  | zero => simp [geom]
  | succ n ih =>
    have h1 := Int.mul_le_mul_of_nonneg_left ih hx
    have h2 := Int.mul_le_mul_of_nonneg_right hxy (geom_nonneg y d (by omega) hd n)
    simp only [geom]
    omega

theorem geom_telescopes (x d : Int) (n : Nat) :
    (d - x) * geom x d n = d^n - x^n := by
  induction n with
  | zero => simp [geom]
  | succ n ih =>
    simp only [geom, Int.pow_succ]
    calc
      (d-x) * (d^n + x * geom x d n) =
          (d-x) * d^n + x * ((d-x) * geom x d n) := by
            rw [Int.mul_add]
            congr 1
            ac_rfl
      _ = d^n * d - x^n * x := by
            rw [ih, Int.sub_mul, Int.mul_sub]
            rw [Int.mul_comm d (d^n), Int.mul_comm x (x^n)]
            omega

/-- After clearing denominators, standing risk has no more extinction mass
    than independent redraws at the same age-one mean, with robust type one. -/
theorem standing_loss_le (low mean scale : Int) (n : Nat)
    (hl : 0 ≤ low) (hlm : low ≤ mean) (hms : mean ≤ scale) :
    (scale-mean) * (scale^n - low^n) ≤ (scale-low) * (scale^n - mean^n) := by
  rw [← geom_telescopes low scale n, ← geom_telescopes mean scale n]
  calc
    (scale-mean) * ((scale-low) * geom low scale n) =
        ((scale-mean) * (scale-low)) * geom low scale n := by ac_rfl
    _ ≤ ((scale-mean) * (scale-low)) * geom mean scale n :=
      Int.mul_le_mul_of_nonneg_left (geom_mono low mean scale hl hlm (by omega) n)
        (Int.mul_nonneg (by omega) (by omega))
    _ = (scale-low) * ((scale-mean) * geom mean scale n) := by ac_rfl

end PersistentClaimRisk
