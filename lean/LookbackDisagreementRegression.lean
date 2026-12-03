import LookbackDisagreement

open LookbackDisagreement

example : stateFloor 5000 2600 0 = 2600 ∧
    stateFloor 5000 2600 3500 = 3500 ∧
    ProtectedBalance.protectedAmount 5000 3500 = 3500 := by decide

example : stateFloor 2000 2600 0 = stateFloor 2000 2600 3500 := by decide

example : stateFloor 5000 2500 0 + 100 = stateFloor 5000 2600 0 := by decide
