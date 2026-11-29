import JointRouteLoss
open JointRouteLoss

-- Correcting the count can remove a compensating error; loss allocation is signed.
example : countTwice 1 5 2 0 = -2 := by decide
example : rateTwice 1 5 2 0 = 4 := by decide
