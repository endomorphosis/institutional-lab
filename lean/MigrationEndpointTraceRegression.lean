import MigrationEndpointTrace

open MigrationEndpointTrace

example : endSite 1 [2, 0, 1] = 1 := rfl
example : endSite 1 [2, 0] ≠ 1 := by decide
example : 19 - 5 = (12 - 5) + 4 + 2 + (1 : Int) := by decide
