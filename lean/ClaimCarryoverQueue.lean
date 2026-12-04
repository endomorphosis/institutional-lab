import Std

namespace ClaimCarryoverQueue

def step (pending arrivals slots : Int) : Int :=
  max 0 (pending + arrivals - slots)

theorem pooled_step_le_partitioned
    (p x y a b sx sy : Int) (h : p ≤ x + y) :
    step p (a+b) (sx+sy) ≤ step x a sx + step y b sy := by
  simp only [step, Int.max_def]
  split <;> split <;> split <;> omega

theorem present_excess_le_queue (p a s : Int) (h : 0 ≤ p) :
    step 0 a s ≤ step p a s := by
  simp only [step, Int.max_def]
  split <;> split <;> omega

-- A nonempty suffix either starts this week or extends a prior suffix.
theorem suffix_step (bestNonemptySuffix arrivals slots : Int) :
    step (max 0 bestNonemptySuffix) arrivals slots =
      max 0 (max (arrivals - slots) (bestNonemptySuffix + arrivals - slots)) := by
  simp only [step, Int.max_def]
  repeat' first | split | omega

end ClaimCarryoverQueue
