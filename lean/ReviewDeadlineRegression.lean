import ReviewDeadline

open ReviewDeadline

example : ¬ timely 4 (protectedHold 4 4 5) 5 := by
  unfold timely; decide

example : protectedHold 8 4 5 = 3 ∧ timely 8 (protectedHold 8 4 5) 5 ∧
    ¬ timely 8 (fullHold 8 4) 5 := by unfold timely; decide

example : protectedHold 9 4 5 = fullHold 9 4 ∧ timely 9 (fullHold 9 4) 5 := by
  unfold timely; decide

example : terminal 8 9 5 4 3 5 = terminal 8 9 5 4 4 0 := by
  decide
