import MigrantIncomeMix

open MigrantIncomeMix

example : (-11 : Int) < -4 :=
  negative_balance_dominates_volume 4 (-11) (-7) (by decide) (by decide)
