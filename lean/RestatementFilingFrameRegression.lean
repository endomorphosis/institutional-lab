import RestatementFilingFrame

open RestatementFilingFrame

example : screen .absent (some false) = some false := rfl
example : screen .absent none = none := rfl
example : screen (.marked true) (some false) = none := by decide
example : screen (.marked true) none = some true := rfl
