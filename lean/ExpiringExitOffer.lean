import Std
set_option autoImplicit false

namespace ExpiringExitOffer

-- s successful late offers and f failures; s+f is the common denominator.
def shortWaitUtility (s c : Int) : Int := s*c
def liveWaitUtility (s f b c : Int) : Int := s*c + f*b

theorem short_wait_strict_iff (s f b c : Int) :
    (s+f)*b < shortWaitUtility s c ↔ f*b < s*(c-b) := by
  simp only [shortWaitUtility, Int.add_mul, Int.mul_sub]
  omega

theorem live_wait_strict_iff (s f b c : Int) :
    (s+f)*b < liveWaitUtility s f b c ↔ s*b < s*c := by
  simp only [liveWaitUtility, Int.add_mul]
  omega

theorem live_wait_strict_of_success (s f b c : Int) (hs : 0 < s) (h : b < c) :
    (s+f)*b < liveWaitUtility s f b c := by
  rw [live_wait_strict_iff]
  exact Int.mul_lt_mul_of_pos_left h hs

-- Once waiting is chosen in both arms, only the failed-late-draw branch
-- changes: the resident can use B instead of staying.
def shortLoss (s lossC : Int) : Int := s*lossC
def liveLoss (s f lossB lossC : Int) : Int := s*lossC+f*lossB

theorem retention_loss_difference (s f lossB lossC : Int) :
    liveLoss s f lossB lossC - shortLoss s lossC = f*lossB := by
  simp only [liveLoss, shortLoss]
  omega

theorem retention_improves_discipline_iff (s f lossB lossC gain : Int) :
    (s+f)*gain - liveLoss s f lossB lossC < (s+f)*gain - shortLoss s lossC
      ↔ 0 < f*lossB := by
  simp only [liveLoss, shortLoss]
  omega

theorem retention_zero_loss_same_margin (s f lossC gain : Int) :
    (s+f)*gain - liveLoss s f 0 lossC = (s+f)*gain - shortLoss s lossC := by
  simp [liveLoss, shortLoss]

end ExpiringExitOffer
