import MatchedExitOversight

namespace MatchedExitOversightRegression

def loss (moved : Int) : Int := 1000*400 - 200*moved

example : 200 + 800 = (800 + 200 : Int) := by decide
example : 200 < (500 : Int) ∧ (500 : Int) < 800 := by decide
example : loss 100 = 380000 ∧ loss 400 = 320000 := by decide
example : loss 100 - loss 400 = 2 * 1000 * 30 := by decide
example : (20 : Int) ≤ 44 ∧ (44 : Int) < 20+25 := by decide

end MatchedExitOversightRegression
