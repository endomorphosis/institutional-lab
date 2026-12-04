import CoalitionMixedFamily

open CoalitionMixedFamily

example : bestResponses 20 12 15 :=
  (best_responses_iff _ _ _ (by decide) (by decide) (by decide)).2 (by decide)
example : ¬ bestResponses 20 20 0 := by
  intro h
  have h' := (best_responses_iff _ _ _ (by decide) (by decide) (by decide)).1 h
  omega
example : 20 * ((12 : Int) * 15) = 9 * (20 * 20) :=
  lawful_mass 20 12 15 (by decide) (by decide)
