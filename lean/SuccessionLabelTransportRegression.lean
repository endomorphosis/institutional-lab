import SuccessionLabelTransport

open SuccessionLabelTransport

example : minTotal [(7, -3), (2, 2), (-4, 1)] = -5 := by decide
example : maxTotal [(7, -3), (2, 2), (-4, 1)] = 10 := by decide

example : Attainable [(7, -3), (2, 2), (-4, 1)] (-5) :=
  (paired_endpoints_attainable _).1

example : ¬ Attainable [(7, -3), (2, 2), (-4, 1)] (-6) := by
  intro h
  have hh := (paired_total_bounded _ _ h).1
  exact (by decide : ¬ (-5 : Int) ≤ -6) hh

example : 1499 < 1500 :=
  cutoff_embargo 1495 5 1500 1500 1499 (by decide) (by decide) (by decide)
