import Std

namespace JointFounderHarm

/-- Signed excess count by nonminimal outcome: streak alone, death alone, or both. -/
structure Excess where
  streakOnly : Int
  deathOnly : Int
  both : Int

def loss (x : Excess) (s d k : Int) : Int :=
  s*x.streakOnly + d*x.deathOnly + k*x.both

private theorem segment (a b c L U i j k : Int)
    (ia : 0 ≤ i) (jb : 0 ≤ j) (kc : 0 ≤ k)
    (la : L ≤ a) (lb : L ≤ b) (lc : L ≤ c)
    (ua : a ≤ U) (ub : b ≤ U) (uc : c ≤ U) :
    (i+j+k)*L ≤ i*a+j*b+k*c ∧ i*a+j*b+k*c ≤ (i+j+k)*U := by
  have l₁ := Int.mul_le_mul_of_nonneg_left la ia
  have l₂ := Int.mul_le_mul_of_nonneg_left lb jb
  have l₃ := Int.mul_le_mul_of_nonneg_left lc kc
  have u₁ := Int.mul_le_mul_of_nonneg_left ua ia
  have u₂ := Int.mul_le_mul_of_nonneg_left ub jb
  have u₃ := Int.mul_le_mul_of_nonneg_left uc kc
  simp only [Int.add_mul]
  omega

/-- The four corners are the both, streak, death, and either indicators.
    With bottom loss zero, both at scale k, and each single-state score
    between them, their extrema bound every monotone score. -/
theorem four_corner_envelope (x : Excess) (s d k L U : Int)
    (hs : 0 ≤ s) (sd : s ≤ k) (hd : 0 ≤ d) (dk : d ≤ k)
    (both : L ≤ x.both ∧ x.both ≤ U)
    (streak : L ≤ x.streakOnly+x.both ∧ x.streakOnly+x.both ≤ U)
    (death : L ≤ x.deathOnly+x.both ∧ x.deathOnly+x.both ≤ U)
    (either : L ≤ x.streakOnly+x.deathOnly+x.both ∧ x.streakOnly+x.deathOnly+x.both ≤ U) :
    k*L ≤ loss x s d k ∧ loss x s d k ≤ k*U := by
  by_cases h : s ≤ d
  · have h1 := segment _ _ _ L U s (d-s) (k-d) hs (by omega) (by omega)
      either.1 death.1 both.1 either.2 death.2 both.2
    rw [show s + (d-s) + (k-d) = k by omega] at h1
    unfold loss
    simp only [Int.mul_add, Int.sub_mul] at h1
    omega
  · have h1 := segment _ _ _ L U d (s-d) (k-s) hd (by omega) (by omega)
      either.1 streak.1 both.1 either.2 streak.2 both.2
    rw [show d + (s-d) + (k-s) = k by omega] at h1
    unfold loss
    simp only [Int.mul_add, Int.sub_mul] at h1
    omega

/-- All four candidate values are attained at actual score vertices. -/
theorem corner_witnesses (x : Excess) (k : Int) :
    loss x 0 0 k = k*x.both ∧
    loss x k 0 k = k*(x.streakOnly+x.both) ∧
    loss x 0 k k = k*(x.deathOnly+x.both) ∧
    loss x k k k = k*(x.streakOnly+x.deathOnly+x.both) := by
  simp [loss, Int.mul_add]

end JointFounderHarm
