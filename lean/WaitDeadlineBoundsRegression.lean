import WaitDeadlineBounds

open WaitDeadlineBounds

-- Exact deadline is on time and does not enter the late indicator.
example : (3 : Int)*3 + (if (3 : Int) ≤ 3 then 0 else 5*3) = 9 := by decide

example : (4 : Int)*4 + (if (4 : Int) ≤ 3 then 0 else 5*3) ≤ (5+3)*4 :=
  upper_tail_certificate 4 3 5 (by decide) (by decide) (by decide)
