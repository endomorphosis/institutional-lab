import ReceivingCapacityGame

open ReceivingCapacityGame

def exampleSide : Side := ⟨5, 1, 0⟩
example : Nash exampleSide exampleSide true false := by simp [Nash, payoff, exampleSide]
example : Nash exampleSide exampleSide false true := by simp [Nash, payoff, exampleSide]
example : ¬ Nash exampleSide exampleSide true true := by simp [Nash, payoff, exampleSide]
example : scaledAdvantage 5 1 5 4 = 0 := by decide
example : Nash ⟨5, 1, 1⟩ ⟨30, 2, 2⟩ true true := by simp [Nash, payoff]
