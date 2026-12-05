import PersistentClaimRisk

example : (200 - 199) * ((200 : Int)^1 - 195^1) = (200 - 195) * ((200 : Int)^1 - 199^1) := by decide
example : (200 - 199) * ((200 : Int)^2 - 195^2) < (200 - 195) * ((200 : Int)^2 - 199^2) := by decide
