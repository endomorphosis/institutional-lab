import CivilDocketCaseMix

example : (122605 : Int) - 210747 = -88142 := by decide
example : (31419 : Int) - 31011 = (122605 - 210747) - (91186 - 179736) :=
  CivilDocketCaseMix.residual_change 210747 122605 179736 91186 31011 31419
    (by decide) (by decide)
example : (107624 : Int) < 110034 :=
  (CivilDocketCaseMix.residual_rises_iff 210747 122605 103123 12571 107624 110034
    (by decide) (by decide)).mpr (by decide)
example : (122605 : Int) - 12571 = 78615 + 31419 :=
  CivilDocketCaseMix.nested_remainder 122605 91186 12571 78615 31419
    (by decide) (by decide)
