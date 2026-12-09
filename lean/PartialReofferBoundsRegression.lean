import PartialReofferBounds

open PartialReofferBounds

example :
    (validWorlds earlyOffers allWorlds).map (earlyCount earlyOffers) =
      [0, 1, 1, 1, 2, 1, 2] := by decide

example :
    (validWorlds lateOffers allWorlds).map (earlyCount lateOffers) =
      [0, 1, 1, 1, 2, 0, 1] := by decide

example : feasible lateOffers (some 0, some 0) = false := by decide
