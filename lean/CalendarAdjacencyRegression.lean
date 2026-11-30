import CalendarAdjacency
open CalendarAdjacency

def alternate : List Bool := (List.replicate 15 [true, false]).flatten
def clustered : List Bool := List.replicate 15 true ++ List.replicate 15 false
example : alternate.length = 30 ∧ count alternate = 15 ∧ pair alternate = false := by decide
example : clustered.length = 30 ∧ count clustered = 15 ∧ pair clustered = true := by decide
