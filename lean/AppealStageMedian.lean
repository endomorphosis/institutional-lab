import Lean

namespace AppealStageMedian

theorem pointwise_delay_bound (early late : Int) (nonnegative : 0 ≤ early)
    (ordered : early ≤ late) : 0 ≤ late - early ∧ late - early ≤ late := by
  omega

/-- Index bounds under a strict majority of identical observations. -/
theorem middle_ranks_in_tie_block (n below above : Nat)
    (smallOutside : 2 * (below + above) < n) :
    below ≤ (n-1)/2 ∧ n/2 < n-above := by
  omega

/-- Once both order-statistic inequalities hold, the midpoint order follows. -/
theorem doubled_median_order (loLag hiLag loEnd hiEnd : Int)
    (loNonneg : 0 ≤ loLag) (loDom : loLag ≤ loEnd)
    (hiNonneg : 0 ≤ hiLag) (hiDom : hiLag ≤ hiEnd) :
    0 ≤ loLag + hiLag ∧ loLag + hiLag ≤ loEnd + hiEnd := by
  omega

theorem same_later_clock_endpoints (a b : Int) (aPositive : 0 < a) (aBefore : a < b) :
    b - b = 0 ∧ b - 0 = b ∧ ¬ (b-a < b-b) ∧ b-a < b-0 := by
  omega

end AppealStageMedian
