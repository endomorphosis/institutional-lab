import LibraryLoanBudget

open LibraryLoanBudget

example : (703638 : Int)-140727 = 562911 := by decide
example : (562911 : Int)*100 = 2*28145550 := by decide
example : ¬ strictPass 100 2 10 20 := by decide
example : strictPass 101 2 10 20 := by decide
