import RouteNetError

open RouteNetError

example : ((0 : Int) - 7).natAbs + ((0 : Int) + 7).natAbs = 2 * (7 : Int).natAbs :=
  doubling_is_sharp 7
