import UkRecallReplacement

open UkRecallReplacement

example : ([Route.failed,.passed,.passed,.passed,.passed,.resigned].map
    thresholdPassed).sum = 4 := by decide
example : ([Route.failed,.passed,.passed,.passed,.passed,.resigned].map
    followupVacancy).sum = 5 := by decide
example : (3 : Nat)*5 ≠ 4*4 := by decide
