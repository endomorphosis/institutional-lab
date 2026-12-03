import DefaultPlanChoice

open DefaultPlanChoice

-- A forced default change can produce actual change without off-default choice.
example : actualChanges [⟨0, 1, 1⟩] = 1 ∧ offDefault [⟨0, 1, 1⟩] = 0 := by decide

-- An off-default choice can return to the prior plan if that choice is feasible.
example : actualChanges [⟨0, 1, 0⟩] = 0 ∧ offDefault [⟨0, 1, 0⟩] = 1 := by decide

-- With three possible IDs, the two changes can coexist without cancellation.
example : actualChanges [⟨0, 1, 2⟩] = 1 ∧ offDefault [⟨0, 1, 2⟩] = 1 ∧
    defaultChanges [⟨0, 1, 2⟩] = 1 := by decide

example (xs : List Choice) :
    actualChanges xs ≤ defaultChanges xs + offDefault xs := (count_triangle xs).1
