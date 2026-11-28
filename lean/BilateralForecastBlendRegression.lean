import BilateralForecastBlend

example :
    (14*(-2) + (9 : Int))*(14*(-2) + 9) + 14*(-2-9)*(-2-9) =
      15*(14*((-2)*(-2)) + 9*9) :=
  BilateralForecastBlend.squared_error_mix (-2) 9
