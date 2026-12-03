import CoalitionOutcomeSupport

open CoalitionOutcomeSupport

example : (minChoices [.onlyOther, .mixed, .onlyLawful]).sum = 1 ∧
    (maxChoices [.onlyOther, .mixed, .onlyLawful]).sum = 2 := by decide

example : Admissible [.mixed, .mixed] [0, 1] :=
  ⟨by decide, by decide, by decide, by decide, True.intro⟩

example : ¬ Admissible [.onlyLawful] [] := id

example :
    let frozenSupport :=
      List.replicate 6 Support.onlyOther ++ List.replicate 3 Support.mixed ++ [.onlyLawful]
    (minChoices frozenSupport).sum = 1 ∧ (maxChoices frozenSupport).sum = 4 := by decide
