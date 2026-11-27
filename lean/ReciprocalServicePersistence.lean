import Std

namespace ReciprocalServicePersistence

/-- With a positive common scale k, v/k = 1-d*a and y/k = d*(1-a).
    The value numerators u,w share a positive value denominator s. -/
theorem donor_threshold (k v y B C u w s : Int)
    (hk : 0 < k) (hy : 0 ≤ y) (hv : y < v) (hs : 0 < s)
    (hD : v*u - y*w = - (k*s*C)) (hR : v*w - y*u = k*s*B) :
    0 < u ↔ v*C < y*B := by
  have hp : 0 < (v+y)*(v-y) := Int.mul_pos (by omega) (by omega)
  have hks : 0 < k*s := Int.mul_pos hk hs
  have a := congrArg (v * ·) hD
  have b := congrArg (y * ·) hR
  have balance : (v+y)*(v-y)*u = k*s*(y*B-v*C) := by
    simp only [Int.mul_sub, Int.mul_add, Int.add_mul, Int.sub_mul, Int.mul_neg,
      Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at a b ⊢
    omega
  constructor
  · intro hu
    have h := Int.mul_pos hp hu
    rw [balance] at h
    apply Classical.byContradiction; intro hneg
    have le : y*B-v*C ≤ 0 := by omega
    have bad := Int.mul_nonpos_of_nonneg_of_nonpos (Int.le_of_lt hks) le
    omega
  · intro h
    have hpos : 0 < y*B-v*C := by omega
    have hright := Int.mul_pos hks hpos
    rw [← balance] at hright
    apply Classical.byContradiction; intro hneg
    have bad := Int.mul_nonpos_of_nonneg_of_nonpos (Int.le_of_lt hp)
      (show u ≤ 0 by omega)
    omega

/-- A symmetric stochastic step preserves equal role mass. -/
theorem equal_roles_preserved (stay switch mass : Int) :
    stay*mass + switch*mass = (stay+switch)*mass ∧
    switch*mass + stay*mass = (stay+switch)*mass := by
  simp [Int.add_mul, Int.add_comm]

/-- Discounted stay and switch weights sum to less than the common scale. -/
theorem coefficient_domain (k x y : Int) (hx : 0 ≤ x) (hy : 0 ≤ y)
    (hdiscount : x+y < k) :
    0 < k ∧ 0 ≤ y ∧ y < k-x := by omega

/-- At half discount, persistence a/g must be strictly below three quarters. -/
theorem half_discount_threshold (a g : Int) :
    (2*g-a)*3800 < (g-a)*19000 ↔ 4*a < 3*g := by omega

end ReciprocalServicePersistence
