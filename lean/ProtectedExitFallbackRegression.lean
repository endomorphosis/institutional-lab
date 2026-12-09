import ProtectedExitFallback

open ProtectedExitFallback

example : (reoffer 1 0 1, reoffer 1 1 1) = (true, false) := by decide
example : (margin 41 6 (-5) (unprotected 0 2 0 2),
    margin 41 6 (-5) (reserved 0 2 0 2 0),
    margin 41 6 (-5) (reserved 0 2 0 2 1)) = (41, 19, 9) := by decide
example : yScore (unprotected 0 2 0 3) = directYScore 2 3 := by decide
example : exits (reserved 0 4 0 0 0) = 8 ∧
    exits (reserved 0 4 0 0 1) = 4 := by decide
example : yScore (reserved 1 0 1 2 3) = directYScore 0 2 := by decide
