import RiskMassDirection

open RiskMassDirection

example : routePart 4 3 1 1 0 - routePart 4 2 2 1 0 = -30 :=
  tilt_hit_delta 4 1

example : routePart 8 3 1 0 1 - routePart 8 2 2 0 1 = 66 :=
  tilt_miss_delta 8 1

example : routePart 9 0 0 0 0 - routePart 9 0 0 0 0 = 0 :=
  tilt_noncross_delta 9 0
