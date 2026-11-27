import LevyExposureHorizon

namespace LevyExposureHorizonRegression
set_option maxRecDepth 4096

-- Exact Brooklyn Center modeled gap numerators in the same common
-- monetary units as LevyDisciplineHorizonRegression.
def first : Nat := 4234773515840 * 51551971875
def tail : Nat := 3777555746459333 * 10000000
def gain : Nat := 3000000 * 10000000 * 51551971875

def seriesNumerator : Nat → Nat
  | 0 => 0
  | n+1 => 100 * seriesNumerator n + 99^(n+1)

def lossNum (n : Nat) : Nat := first * 100^n + tail * seriesNumerator n

-- 45 certain periods: first + 44 discounted tail terms.
example : gain * 100^44 < lossNum 44 := by decide
-- Equal probability of 1 or 89 periods: common denominator 2 * 100^88.
example : first * 100^88 + lossNum 88 < 2 * gain * 100^88 := by decide
example : 2 * 45 = 1 + 89 := by decide
example : 2 * (first + 44 * tail) = first + (first + 88 * tail) := by decide

end LevyExposureHorizonRegression
