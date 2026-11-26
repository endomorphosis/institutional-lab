import Std

namespace RegionalRateSpillover

def levy (a b c rateA rateB rateC : Int) : Int :=
  a * rateA + b * rateB + c * rateC

-- Levy is the rate numerator at fixed positive pooled capacity.
theorem reallocation_changes_levy (a b c rateA rateB rateC moved : Int) :
    levy (a - moved) (b + moved) c rateA rateB rateC - levy a b c rateA rateB rateC =
      moved * (rateB - rateA) := by
  simp only [levy, Int.sub_mul, Int.add_mul, Int.mul_sub]
  omega

theorem increasing_rate_gap_increases_levy (a b c rateA rateB rateC moved : Int)
    (hMove : 0 < moved) (hGap : rateA < rateB) :
    levy a b c rateA rateB rateC < levy (a - moved) (b + moved) c rateA rateB rateC := by
  have hx := reallocation_changes_levy a b c rateA rateB rateC moved
  have hp : 0 < moved * (rateB - rateA) := Int.mul_pos hMove (by omega)
  omega

theorem equal_rates_leave_levy_unchanged (a b c rate rateC moved : Int) :
    levy (a - moved) (b + moved) c rate rate rateC = levy a b c rate rate rateC := by
  have h := reallocation_changes_levy a b c rate rate rateC moved
  simp at h
  omega

-- Change in tax-capacity charge relative to applying the local rate to
-- the entire parcel; the rest of the assessment is outside this comparison.
theorem parcel_slice_change (whole shared localRate regionalRate : Int) :
    (whole - shared) * localRate + shared * regionalRate - whole * localRate =
      shared * (regionalRate - localRate) := by
  simp only [Int.sub_mul, Int.mul_sub]
  omega

end RegionalRateSpillover
