import PriorityBookingCapacity
open PriorityBookingCapacity

example : Feasible 100 30 30 70 := by simp [Feasible]
example : Feasible 100 30 30 49 := by simp [Feasible]
example : ¬ Nash 5 2 5 2 100 70 true true := by simp [Nash, payoff, fullNet]
example : Nash 5 2 5 2 100 49 true true := by simp [Nash, payoff, fullNet]
example : Nash 5 2 5 2 100 60 true true := by simp [Nash, payoff, fullNet]
