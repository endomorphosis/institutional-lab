import QueueRouteBalance
open QueueRouteBalance

example : occupancyChange 2 (-1) 0 0 0 0 = (-1, 2, -1) := by decide
example : let (a, b, c) := occupancyChange 2 (-1) 0 0 0 0
          a + b + c = 0 := occupancy_conserves 2 (-1) 0 0 0 0
example : ([-7, 7] : List Int).sum.natAbs ≤ 14 := by decide
