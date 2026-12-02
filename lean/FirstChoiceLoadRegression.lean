import FirstChoiceLoad
open FirstChoiceLoad
def split : List Row := [⟨5,2,2⟩, ⟨1,8,1⟩]
example : total Row.demand split - total Row.vacancies split = 0 := by decide
example : total shortage split = 3 := by decide
example : shortage ⟨5,2,4⟩ = missed ⟨5,2,4⟩ + overCapacity ⟨5,2,4⟩ := by decide
