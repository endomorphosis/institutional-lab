import RecallSuccessorStages
open RecallSuccessorStages

example : threshold15 1952883 = 292933 := by decide
example : threshold15 1952833 = 292925 := by decide
example (x : Int) (hx : 0 ≤ x) (h : x ≤ 5) :
    169 + (5 - x) < 272 + x :=
  (majority_under_every_completion 272 169 5 (by decide)).mpr (by decide) x hx h
example (s : Nat) (a : 5 ≤ s) (b : s ≤ 12) : s - 5 ≤ 7 :=
  installation_window 5 s 12 a b
