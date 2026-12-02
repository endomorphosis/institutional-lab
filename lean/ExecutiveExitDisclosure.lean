import Std

/-! Arithmetic of stipulated rounding conventions only. No identity between an
issuer cost adjustment, a holder's valued claim, and holder cash is assumed. -/
namespace ExecutiveExitDisclosure

/-- A nearest-dollar display, given an underlying amount in cents.
Include both boundary ties, allowing either choice of midpoint rule. -/
def DollarDisplay (dollars cents : Int) : Prop :=
  100 * dollars - 50 ≤ cents ∧ cents ≤ 100 * dollars + 50

/-- A nearest-million display with midpoint ties rounded upward.
The underlying quantum and endpoints are integer dollars. -/
def MillionDisplay (millions dollars : Int) : Prop :=
  1000000 * millions - 500000 ≤ dollars ∧ dollars < 1000000 * millions + 500000

theorem display_unique_count (price dollars a b : Int) (hprice : 100 < price)
    (ha : DollarDisplay dollars (a * price))
    (hb : DollarDisplay dollars (b * price)) : a = b := by
  unfold DollarDisplay at ha hb
  have step (x y : Int) (h : x < y) : 100 < y * price - x * price := by
    have bound := Int.mul_le_mul_of_nonneg_right
      (show 1 ≤ y - x by omega) (show 0 ≤ price by omega)
    simp only [Int.one_mul, Int.sub_mul] at bound
    omega
  by_cases h₁ : a < b
  · have := step a b h₁
    omega
  · by_cases h₂ : b < a
    · have := step b a h₂
      omega
    · omega

/-- Display separation is a numerical statement, not a cash reconciliation. -/
theorem different_scales_bound (package millions underlying : Int)
    (h : MillionDisplay millions underlying) :
    package - (1000000 * millions + 500000) < package - underlying ∧
    package - underlying ≤ package - (1000000 * millions - 500000) := by
  unfold MillionDisplay at h
  omega

end ExecutiveExitDisclosure
