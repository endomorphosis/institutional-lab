import SuccessionJamesLineage

open SuccessionJamesLineage

-- Calendar-day ordinal 37 = 6 February, 94 = 4 April, 131 = 11 May.
example : milestoneObserved .england .england 37 44 ∧
    ¬ milestoneObserved .scotland .scotland 94 44 := by
  constructor
  · exact ⟨rfl, by decide⟩
  · intro h
    exact (by decide : ¬ (94 : Nat) ≤ 44) h.2

example : (70 : Int) * (10 + (-5)) < (70 + 2) * 10 :=
  deleting_two_negative_relative_scores_raises_mean 70 10 (-5) (by decide)
