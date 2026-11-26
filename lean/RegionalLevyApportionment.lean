import Std

namespace RegionalLevyApportionment

-- Exact scaled units: capacity × integer rate numerator; certified levy is
-- already multiplied by the common rate denominator. No rounding here.
def areawide (capacity priorRate : Int) : Int := capacity * priorRate

def localPortion (certified capacity priorRate : Int) : Int :=
  certified - areawide capacity priorRate

theorem components_reconstruct_certified (certified capacity priorRate : Int) :
    areawide capacity priorRate + localPortion certified capacity priorRate = certified := by
  unfold localPortion
  omega

theorem fixed_certified_shift_is_offset (certified oldCapacity newCapacity priorRate : Int) :
    localPortion certified newCapacity priorRate - localPortion certified oldCapacity priorRate =
      areawide oldCapacity priorRate - areawide newCapacity priorRate := by
  unfold localPortion
  omega

theorem common_positive_rate_preserves_order (small large rate : Int)
    (hCapacity : small < large) (hRate : 0 < rate) :
    areawide small rate < areawide large rate := by
  exact Int.mul_lt_mul_of_pos_right hCapacity hRate

theorem lag_substitution_difference (capacity priorRate replacementRate : Int) :
    areawide capacity replacementRate - areawide capacity priorRate =
      capacity * (replacementRate - priorRate) := by
  unfold areawide
  rw [Int.mul_sub]

end RegionalLevyApportionment
