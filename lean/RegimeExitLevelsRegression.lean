import RegimeExitLevels
open RegimeExitLevels
example : 0 < RegimePlacement.exitInteraction 10 12 11 10 ∧ 11+10+8 < (10+12+8 : Int) :=
  relative_improvement_can_coexist_with_aggregate_decline 10 12 8 11 10 8
    (by decide) (by decide) (by decide)
