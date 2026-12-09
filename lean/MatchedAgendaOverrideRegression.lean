import MatchedAgendaOverride

open MatchedAgendaOverride

example : qualification .nominal 3 = some 1 ∧ passage .nominal 3 = none :=
  nominal_can_qualify_without_passage 3 (by decide)
example : vote .central 2 = some 2 ∧ passage .central 2 = none := by decide
example : service .central 3 true = some 3 := by decide
example : service .executable 3 true = some 5 := by decide
example : byDeadline (passage .executable 5) 4 ∧
    ¬ byDeadline (service .executable 5 true) 4 :=
  day_four_passage_without_service 5 (by decide)
example : service .executable 5 false = none := by decide
example : byDeadline (some 5) 5 ∧ ¬ beforeDeadline (some 5) 5 :=
  inclusive_boundary 5
