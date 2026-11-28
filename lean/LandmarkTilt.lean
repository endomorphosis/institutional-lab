import Std

namespace LandmarkTilt

/-- With two alternatives, denominator-cleared loss above uniform for a 3/4
tilt is -3 units per hit and +5 per miss on the scale of eighths. -/
theorem excess_loss (hits misses abstain : Int) :
    (hits + 9*misses + 4*abstain) - 4*(hits+misses+abstain) =
      5*misses - 3*hits := by
  omega

/-- After clearing a positive common denominator the direction does not depend
on abstentions. If there are scored tilts, this is a hit rate above 5/8. -/
theorem beats_uniform_iff (hits misses abstain : Int) :
    hits + 9*misses + 4*abstain < 4*(hits+misses+abstain) ↔
      5*(hits+misses) < 8*hits := by
  omega

end LandmarkTilt
