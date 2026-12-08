import AppealStageMedian

example : (0 : Nat) ≤ (52256-1)/2 ∧ 52256/2 < 52256-3876 :=
  AppealStageMedian.middle_ranks_in_tie_block 52256 0 3876 (by decide)

example : (34 : Int) - 34 = 0 ∧ (34 : Int) - 0 = 34 ∧ ¬ ((34 : Int)-7 < 34-34) ∧ (34 : Int)-7 < 34-0 :=
  AppealStageMedian.same_later_clock_endpoints 7 34 (by decide) (by decide)
