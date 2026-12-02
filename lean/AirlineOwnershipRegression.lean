import AirlineOwnership

open AirlineOwnership

example : ((10 : Int) + 20) * (10 + 20) + 25 = (10 * 10 + 20 * 20 + 25) + 400 :=
  two_delta 10 20 25

example : ((10 : Int) + 20 + 5) * (10 + 20 + 5) + 81 =
    (10 * 10 + 20 * 20 + 5 * 5 + 81) + 400 + 300 :=
  three_delta 10 20 5 81
