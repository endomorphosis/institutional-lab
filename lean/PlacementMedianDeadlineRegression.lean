import PlacementMedianDeadline

open PlacementMedianDeadline

example (lo hi : Int) (h : 0 ≤ lo) (m : lo + hi = 70) : hi ≤ 120 :=
  upper_midpoint_by_deadline lo hi 70 120 h m (by decide)

example (timely : Int) (h : 3139 < timely) : 3140 ≤ timely :=
  upper_middle_rank_count 3139 timely h
