import Std
import Init.Omega

namespace NycAhsDeadline

-- Durations scaled to twentieths of a day. The bounds on each central
-- pair are conservative under rounding to the nearest tenth of a day.
theorem equal_rate_order_contradiction
    (aLo aHi pLo pHi : Int)
    (nonnegative : 0 ≤ aLo) (aCenter : aLo+aHi ≤ 922)
    (pUnderDeadline : pLo ≤ 600) (pooledUpperAtMostAcquisitionUpper : pHi ≤ aHi)
    (pCenter : 1578 ≤ pLo+pHi) : False := by omega

theorem master_count_cap (a m : Int) (aLower : 122 ≤ a) (mUpper : m ≤ 108)
    (pooledUpper : a + m ≤ 230)
    (excludeEqualCounts : a = 122 → m = 108 → False) : m ≤ 107 := by
  by_cases h : m ≤ 107
  · exact h
  · have hm : m = 108 := by omega
    have ha : a = 122 := by omega
    exact False.elim (excludeEqualCounts ha hm)

-- With positive denominators 244 and 216, this integer inequality
-- is the acquisition-minus-master rate bound of 1/216.
theorem complete_case_gap (a m : Int) (ha : 122 ≤ a) (hm : m ≤ 107) :
    244 ≤ 216*a - 244*m := by omega

theorem lower_attained : (216: Int)*122 - 244*107 = 244 := by decide

theorem missing_half_split_reverses :
    (122: Int)*296 < 187*324 ∧ (107: Int)*324 < 202*296 := by decide

theorem numerator_monotone_in_missing_success
    (a m x y na nm sa sm : Int)
    (ha : 0 ≤ na) (hm : 0 ≤ nm)
    (hx : 0 ≤ x ∧ x ≤ sa) (hy : 0 ≤ y ∧ y ≤ sm) :
    nm*a - na*(m+sm) ≤ nm*(a+x) - na*(m+y) ∧
    nm*(a+x) - na*(m+y) ≤ nm*(a+sa) - na*m := by
  have hax := Int.mul_le_mul_of_nonneg_left hx.1 hm
  have hay := Int.mul_le_mul_of_nonneg_left hy.1 ha
  have hbx := Int.mul_le_mul_of_nonneg_left hx.2 hm
  have hby := Int.mul_le_mul_of_nonneg_left hy.2 ha
  rw [Int.mul_zero] at hax hay
  simp only [Int.mul_add]
  omega

end NycAhsDeadline
