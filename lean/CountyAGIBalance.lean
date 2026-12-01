import Std

namespace CountyAGIBalance

/-- A volume-only model with one nonnegative AGI per filing unit cannot
produce a negative AGI net from a nonnegative count net. The common value
may be scaled to an integer. -/
theorem equal_agi_cannot_reverse (nIn nOut common : Int)
    (hCount : nOut ≤ nIn) (hMean : 0 ≤ common) :
    0 ≤ nIn * common - nOut * common := by
  rw [← Int.sub_mul]
  exact Int.mul_nonneg (by omega) hMean

/-- If the actual net is negative and the forecast net is nonnegative,
even before looking at individual counties, the magnitude of the
negative actual net is a lower bound for the two directional errors. -/
theorem wrong_sign_gross_floor (obsIn obsOut predIn predOut : Int)
    (hPrediction : predOut ≤ predIn) :
    obsOut - obsIn ≤ max (predIn - obsIn) (obsIn - predIn) +
      max (predOut - obsOut) (obsOut - predOut) := by
  omega

/-- A county's all-domestic balance is its exterior balance plus its
net from the other sites. When the domestic balance is nonpositive and the internal
net is sufficiently negative, the exterior balance can be strictly positive. -/
theorem exterior_positive_iff (domesticNet internalIn internalOut : Int) :
    0 < domesticNet - (internalIn - internalOut) ↔
      internalIn - internalOut < domesticNet := by
  omega

end CountyAGIBalance
