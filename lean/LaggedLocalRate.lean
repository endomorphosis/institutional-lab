import Std

namespace LaggedLocalRate

-- Rates may be encoded at a common scale; the levy uses that same scale.
theorem steady_rate_equation (base dist levy rate : Int)
    (h : base * rate = levy - dist * rate) :
    (base + dist) * rate = levy := by
  rw [Int.add_mul]
  omega

theorem centered_rate_step (base dist levy prior next steady : Int)
    (step : base * next = levy - dist * prior)
    (fixed : (base + dist) * steady = levy) :
    base * (next - steady) = -(dist * (prior - steady)) := by
  rw [Int.add_mul] at fixed
  simp only [Int.mul_sub]
  omega

theorem signs_reverse (base dist priorError nextError : Int)
    (hb : 0 < base) (hd : 0 < dist)
    (step : base * nextError = -(dist * priorError)) :
    (0 < priorError → nextError < 0) ∧ (priorError < 0 → 0 < nextError) := by
  constructor
  · intro hp
    have product := Int.mul_pos hd hp
    by_cases hn : nextError < 0
    · exact hn
    · have q := Int.mul_nonneg (Int.le_of_lt hb) (Int.le_of_not_gt hn)
      omega
  · intro hp
    have product := Int.mul_neg_of_pos_of_neg hd hp
    by_cases hn : 0 < nextError
    · exact hn
    · have q := Int.mul_nonpos_of_nonneg_of_nonpos (Int.le_of_lt hb) (Int.le_of_not_gt hn)
      omega

theorem below_one_contracts (base dist priorError nextError : Int)
    (hd : 0 ≤ dist) (hdb : dist < base) (he : priorError ≠ 0)
    (step : base * nextError = -(dist * priorError)) :
    nextError.natAbs < priorError.natAbs := by
  have absStep := congrArg Int.natAbs step
  simp only [Int.natAbs_neg, Int.natAbs_mul] at absStep
  have hBase := Int.natAbs_lt_natAbs_of_nonneg_of_lt hd hdb
  have hErr : 0 < priorError.natAbs := by omega
  have hProduct := Nat.mul_lt_mul_of_pos_right hBase hErr
  rw [← absStep] at hProduct
  exact Nat.lt_of_mul_lt_mul_left hProduct

theorem unit_ratio_reflects (base priorError nextError : Int)
    (hb : base ≠ 0) (step : base * nextError = -(base * priorError)) :
    nextError = -priorError := by
  rw [← Int.mul_neg] at step
  exact Int.eq_of_mul_eq_mul_left hb step

theorem above_one_expands (base dist priorError nextError : Int)
    (hb : 0 < base) (hbd : base < dist) (he : priorError ≠ 0)
    (step : base * nextError = -(dist * priorError)) :
    priorError.natAbs < nextError.natAbs := by
  have hDist : dist ≠ 0 := by omega
  have hNext : nextError ≠ 0 := by
    intro hz
    simp [hz] at step
    have hm : dist * priorError = dist * 0 := by simp; omega
    exact he (Int.eq_of_mul_eq_mul_left hDist hm)
  exact below_one_contracts dist base nextError priorError (Int.le_of_lt hb) hbd hNext (by omega)

end LaggedLocalRate
