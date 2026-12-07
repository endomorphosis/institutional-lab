import FedrampReuse
open FedrampReuse

example : plausible 821 1572 821 := lower_attained _ _
example : plausible 821 1572 2393 := upper_attained _ _
example : ¬ plausible 821 1572 2690 := by
  intro h
  have bound := (completion_iff 821 1572 2690).mp h
  omega
example : plausible 695 1174 1869 := upper_attained _ _
