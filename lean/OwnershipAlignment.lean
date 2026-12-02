import Std

namespace OwnershipAlignment

def receipts (a b c x y z : Int) : Int := a*x + b*y + c*z

inductive Alignment where
  | abc | acb | bac | bca | cab | cba

def aligned (p : Alignment) (a b c x y z : Int) : Int :=
  match p with
  | .abc => receipts a b c x y z
  | .acb => receipts a c b x y z
  | .bac => receipts b a c x y z
  | .bca => receipts b c a x y z
  | .cab => receipts c a b x y z
  | .cba => receipts c b a x y z

theorem swap_delta (a b x y : Int) :
    a*x + b*y = b*x + a*y + (b-a)*(y-x) := by
  simp only [Int.sub_mul, Int.mul_sub]
  omega

theorem sorted_pair (a b x y : Int) (hab : a ≤ b) (hxy : x ≤ y) :
    b*x + a*y ≤ a*x + b*y := by
  have h := Int.mul_nonneg (show 0 ≤ b-a by omega) (show 0 ≤ y-x by omega)
  have h' := swap_delta a b x y
  omega

/-- Every allowed alignment lies between the two attained endpoints. -/
theorem sharp_sorted_bounds (p : Alignment) (a b c x y z : Int)
    (hab : a ≤ b) (hbc : b ≤ c) (hxy : x ≤ y) (hyz : y ≤ z) :
    aligned .cba a b c x y z ≤ aligned p a b c x y z ∧
      aligned p a b c x y z ≤ aligned .abc a b c x y z := by
  have ac : a ≤ c := by omega
  have xz : x ≤ z := by omega
  have h₁ := sorted_pair a b x y hab hxy
  have h₂ := sorted_pair b c y z hbc hyz
  have h₃ := sorted_pair a c y z ac hyz
  have h₄ := sorted_pair a c x y ac hxy
  have h₅ := sorted_pair b c x y hbc hxy
  have h₆ := sorted_pair a b y z hab hyz
  have h₇ := sorted_pair a b x z hab xz
  have h₈ := sorted_pair b c x z hbc xz
  cases p <;> simp only [aligned, receipts] <;> constructor <;> omega

theorem fixed_pair_bounds (s a b r x y base : Int) (hab : a ≤ b) (hxy : x ≤ y) :
    base + s*r + b*x + a*y ≤ base + s*r + a*x + b*y := by
  have h := sorted_pair a b x y hab hxy
  omega

end OwnershipAlignment
