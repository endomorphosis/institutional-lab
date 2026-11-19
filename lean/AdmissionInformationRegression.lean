import AdmissionInformation
open AdmissionInformation
-- Same two equally likely loss draws as the admission example: gain 5, losses 2/10.
example : before 5 [⟨1, 2⟩, ⟨1, 10⟩] = 0 := by decide
example : after 5 [⟨1, 2⟩, ⟨1, 10⟩] = 3 := by decide
example : after 10 [⟨1, 4⟩, ⟨1, 11⟩] - before 10 [⟨1, 4⟩, ⟨1, 11⟩] = 1 := by decide
-- Signed losses and a tie; a zero-weight draw is irrelevant.
example : before 3 [⟨1, 5⟩, ⟨1, -10⟩] = 11 := by decide
example : after 3 [⟨1, 5⟩, ⟨1, -10⟩] = 13 := by decide
example : after 2 [⟨0, -100⟩, ⟨3, 2⟩] = before 2 [⟨0, -100⟩, ⟨3, 2⟩] := by decide
example : after 0 [] = before 0 [] := by decide
example : after (-3) [⟨4, -5⟩] = before (-3) [⟨4, -5⟩] := by decide
