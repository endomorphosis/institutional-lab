import Std.Tactic

namespace WaitMomentNonidentification

/-- Counts over denominator k, with waiting times in thousandths of a year.
    These are population moment targets for hypothetical distributions. -/
def Moments (low high n k : Int) : Prop :=
  0 ≤ low ∧ low ≤ high ∧ 0 ≤ n ∧ n ≤ k ∧ 0 < k ∧
    n * low + (k - n) * high = k * 2390 ∧
    n * (low - 2390)^2 + (k - n) * (high - 2390)^2 = k * 1470^2

def ByThree (l h n k : Int) : Int :=
  (if l ≤ 3000 then n else 0) + (if h ≤ 3000 then k-n else 0)

theorem different_timely_placement_same_moments :
    Moments 1655 5330 4 5 ∧ Moments 185 3370 4 13 ∧
    ByThree 1655 5330 4 5 = 4 ∧ ByThree 185 3370 4 13 = 4 ∧
    ByThree 185 3370 4 13 * 5 < ByThree 1655 5330 4 5 * 13 := by
  unfold Moments ByThree
  decide

end WaitMomentNonidentification
