import PortInReceiptPosting

open PortInReceiptPosting

example : feasible 6000 0 [9000] 10000 15000 10000 := by
  apply (exact_attribution 6000 0 [9000] 10000 15000 10000 (by unfold consistent; decide)).mpr
  decide

example : ¬ feasible 6000 0 [9000] 5000 15000 5000 := by
  intro h
  have contra := feasible_implies_consistent 6000 0 [9000] 5000 15000 5000 h
  exact (by unfold consistent; decide : ¬ consistent 6000 0 [9000].sum 5000 15000) contra
