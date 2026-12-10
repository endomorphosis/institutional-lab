import PartdReassignment

open PartdReassignment

example : possible 960 24 0 0 ∧ possible 960 24 960 24 :=
  owner_loss_not_identified 960 24 (by decide) (by decide)

example : possible 960 24 480 0 ∧ possible 960 24 480 24 :=
  even_owner_total_can_leave_active_route_unidentified 960 24 480 (by decide) (by decide) (by decide)

example : ¬ possible 960 24 480 25 := by
  rw [overlap_exact]
  decide

example : max (0 : Int) (24 + 950 - 960) = 14 := by decide
