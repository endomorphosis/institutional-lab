import SuccessorDelaySurvival

open SuccessorDelaySurvival

example : datedBill true (3 + 1) 81 = datedBill true 3 81 + datedBill true 1 81 :=
  shared_collection true 3 1 81

example : datedBill false 4 81 ≤ datedBill true 4 90 :=
  later_collection_le true false 4 90 81 (by decide) (by decide)

example : datedBill true 4 81 ≤ datedBill true 4 90 :=
  later_collection_le true true 4 90 81 (by decide) (by decide)
