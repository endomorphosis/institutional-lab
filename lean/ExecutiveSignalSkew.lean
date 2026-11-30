import Std

/-! Integer mass representation: n is the common probability denominator;
c = t+r is the sum of correct masses. lossGapTwice is the unnormalized
numerator with the common one-half world weight removed. -/

namespace ExecutiveSignalSkew

def lossGapTwice (t r n : Int) : Int := 380 * (2*t-n) + 320 * (n-2*r)

theorem centered_private_margin (t r n : Int) :
    500*(t+(n-r)) - (200*t+800*(n-r)) = 300*(t+r-n) := by omega

theorem separate_rate_and_placement (t r n : Int) :
    lossGapTwice t r n = 700*(t-r) + 60*(t+r-n) := by
  unfold lossGapTwice
  omega

theorem sharp_bounds (t r n : Int) (ht : t ≤ n) (hr : r ≤ n) :
    760*(t+r)-1460*n ≤ lossGapTwice t r n ∧
    lossGapTwice t r n ≤ 1340*n-640*(t+r) := by
  unfold lossGapTwice
  omega

theorem sharp_witnesses (c n : Int) :
    lossGapTwice (c-n) n n = 760*c-1460*n ∧
    lossGapTwice n (c-n) n = 1340*n-640*c := by
  unfold lossGapTwice
  omega

theorem no_negative_beyond_frontier (t r n : Int) (ht : t ≤ n) (hr : r ≤ n)
    (hq : 38*(t+r) ≥ 73*n) : 0 ≤ lossGapTwice t r n := by
  have h := (sharp_bounds t r n ht hr).1
  omega

end ExecutiveSignalSkew
