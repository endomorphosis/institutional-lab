import AdultRosterCalendar

open AdultRosterCalendar CalendarAdjacency

example : count (List.zipWith (fun a b => a || b)
    (alternating 30 0 true) (alternating 30 0 false)) = 30 := by decide
example : pair (alternating 30 0 true) = false := by decide
example : pair (alternating 30 0 false) = false := by decide
example : count (alternating 30 0 true) = 15 := by decide
example : count (alternating 30 0 false) = 15 := by decide
