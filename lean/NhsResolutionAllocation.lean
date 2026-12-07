import Lean

namespace NhsResolutionAllocation

theorem overlapSharp (n w k z : Int) :
    (0≤z ∧ z≤w ∧ 0≤k-z ∧ k-z≤n-w) ↔
      max 0 (k+w-n)≤z ∧ z≤min k w := by omega

theorem exactDifference (al au bl bu d : Int)
    (ha : al≤au) (hb : bl≤bu) :
    (∃ a b : Int, al≤a ∧ a≤au ∧ bl≤b ∧ b≤bu ∧ a-b=d) ↔
      al-bu≤d ∧ d≤au-bl := by
  constructor
  · rintro ⟨a,b,h1,h2,h3,h4,rfl⟩
    omega
  · intro h
    let a := max al (bl+d)
    refine ⟨a,a-d,?_,?_,?_,?_,by omega⟩ <;> dsimp [a] <;> omega

theorem splitCannotRaiseGuaranteed (k j cA cB : Int)
    (hj : 0≤j ∧ j≤k) (ha : 0≤cA) (hb : 0≤cB) :
    max 0 (j-cA)+max 0 (k-j-cB) ≤ max (max 0 (k-cA)) (max 0 (k-cB)) := by
  omega

theorem splitPossibleUpper (k j x y : Int) :
    min j x + min (k-j) y ≤ min k (x+y) := by omega

theorem splitPossibleAttained (k x y : Int)
    (hk : 0≤k) (hx : 0≤x) (hy : 0≤y) :
    ∃ j : Int, 0≤j ∧ j≤k ∧ min j x + min (k-j) y = min k (x+y) := by
  exact ⟨min k x, by omega, by omega, by omega⟩

theorem strictUniformOrientation (k x y n m : Int)
    (hk : 0<k) (h : y*n<x*m) :
    k*(y*n) < k*(x*m) := by
  exact Int.mul_lt_mul_of_pos_left h hk

end NhsResolutionAllocation
