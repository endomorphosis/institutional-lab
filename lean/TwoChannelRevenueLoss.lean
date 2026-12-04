import Std

namespace TwoChannelRevenueLoss

def loss (h e x y : Int) : Int := h*x + e*y

theorem difference_of_losses (h1 e1 h2 e2 x y : Int) :
    loss h2 e2 x y - loss h1 e1 x y = loss (h2-h1) (e2-e1) x y := by
  simp [loss, Int.sub_mul]
  omega

-- Same-basis modeled top-group liabilities on a common thousand-dollar scale.
theorem option_two_more_exposed_iff (x y : Int) :
    loss 3263717 736459 x y < loss 2768613 941303 x y ↔
    495104*x < 204844*y := by
  simp [loss, Int.mul_comm]
  omega

theorem box_envelope (h hLo hHi e eLo eHi x y : Int)
    (hx : 0 ≤ x) (hy : 0 ≤ y)
    (h1 : hLo ≤ h) (h2 : h ≤ hHi) (e1 : eLo ≤ e) (e2 : e ≤ eHi) :
    loss hLo eLo x y ≤ loss h e x y ∧ loss h e x y ≤ loss hHi eHi x y := by
  unfold loss
  have ih1 := Int.mul_le_mul_of_nonneg_right h1 hx
  have ih2 := Int.mul_le_mul_of_nonneg_right h2 hx
  have ie1 := Int.mul_le_mul_of_nonneg_right e1 hy
  have ie2 := Int.mul_le_mul_of_nonneg_right e2 hy
  omega

end TwoChannelRevenueLoss
