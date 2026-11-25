import WaitMomentNonidentification

open WaitMomentNonidentification

example : ByThree 3000 3001 2 3 = 2 := by
  unfold ByThree
  decide

example : ¬ Moments (-1) 5000 1 2 := by
  unfold Moments
  decide
