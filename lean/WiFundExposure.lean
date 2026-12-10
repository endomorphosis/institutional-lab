import Std
set_option autoImplicit false

/-! Conditional signed exposure and offer margins, not district causal estimates. -/
namespace WiFundExposure

def weighted (a b n d : Int) : Int := d*a + n*b

def shortMargin (g c d : Int) : Int := d*(2*g-c)

def liveMargin (g c a b n d : Int) : Int :=
  shortMargin g c d + weighted a b n d

theorem interpolate_endpoints (a b n d : Int) :
    weighted a b n d = (d-n)*a + n*(a+b) := by
  simp [weighted, Int.sub_mul, Int.mul_add]
  omega

theorem weighted_stays_nonnegative (a b n d : Int)
    (h0 : 0 ≤ a) (h1 : 0 ≤ a+b) (hn : 0 ≤ n) (hd : n ≤ d) :
    0 ≤ weighted a b n d := by
  rw [interpolate_endpoints]
  exact Int.add_nonneg (Int.mul_nonneg (by omega) h0) (Int.mul_nonneg hn h1)

theorem weighted_stays_nonpositive (a b n d : Int)
    (h0 : a ≤ 0) (h1 : a+b ≤ 0) (hn : 0 ≤ n) (hd : n ≤ d) :
    weighted a b n d ≤ 0 := by
  rw [interpolate_endpoints]
  exact Int.add_nonpos (Int.mul_nonpos_of_nonneg_of_nonpos (by omega) h0)
    (Int.mul_nonpos_of_nonneg_of_nonpos hn h1)

theorem zero_weighted_difference_iff (g c a b n d : Int) :
    liveMargin g c a b n d = shortMargin g c d ↔ weighted a b n d = 0 := by
  unfold liveMargin
  omega

theorem mosinee_book_strict_negative_iff (n d : Int) :
    weighted (-5555) 13744 n d < 0 ↔ 13744*n < 5555*d := by
  simp [weighted, Int.mul_comm]
  omega

theorem fixture_live_strict_restraint_iff (n d : Int) :
    liveMargin 6000 10000 (-5555) 13744 n d < 0 ↔ 13744*n < 3555*d := by
  simp [liveMargin, shortMargin, weighted, Int.mul_comm]
  omega

theorem fixture_live_tie_iff (n d : Int) :
    liveMargin 6000 10000 (-5555) 13744 n d = 0 ↔ 13744*n = 3555*d := by
  simp [liveMargin, shortMargin, weighted, Int.mul_comm]
  omega

theorem zero_private_link (g n d : Int) :
    liveMargin g 0 0 0 n d = shortMargin g 0 d := by
  simp [liveMargin, weighted]

end WiFundExposure
