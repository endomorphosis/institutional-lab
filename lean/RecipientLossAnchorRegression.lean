import RecipientLossAnchor

open RecipientLossAnchor

-- Same new bill, different displacement. A payment of one could be full or half.
example : newJoint 3 ⟨5, 4⟩ = newJoint 3 ⟨6, 4⟩ := by decide
example : protectedLoss 1 ⟨5, 4⟩ = 1 ∧ protectedLoss 1 ⟨6, 4⟩ = 2 := by decide
example : increment 2 3 ⟨5, 4⟩ = 2 ∧ increment 2 3 ⟨6, 4⟩ = 0 := by decide
