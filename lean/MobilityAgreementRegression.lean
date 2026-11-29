import MobilityAgreement

open MobilityAgreement

private def exampleRows : List (Option Bool × Bool) :=
  [(some true, false), (some false, true), (none, false), (none, true)]

example : knownMatches exampleRows = 1 := by decide
example : completedMatches exampleRows = 2 := by decide
example : completedMatches (fillAll false exampleRows) = 1 := by decide
example : completedMatches (fillAll true exampleRows) = 3 := by decide
