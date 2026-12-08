import AppealCaseMix

example : ((16-13)+(22-19)) + ((19-13)+(22-16)) = 2*((22 : Int)-13) :=
  AppealCaseMix.symmetric_corner_identity 13 16 19 22

example : (0 : Int) < 5 ∧ (3 : Int) < 5 :=
  AppealCaseMix.within_can_offset_mix (-2) 5 3 (by decide) (by decide) (by decide)
