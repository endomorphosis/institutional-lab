import FdicAccessCoverage
open FdicAccessCoverage

example : availableBy Row.people (fun _ => false) 0 fixture = 100 := by decide
example : availableBy Row.people (fun _ => true) 0 fixture = 104 := by decide
example : availableBy Row.balance (fun _ => false) 0 fixture = 10000 := by decide
example : availableBy Row.balance (fun _ => true) 0 fixture = 40000 := by decide

-- Changing bits at the two verified rows cannot change the measured mass.
example : availableBy Row.people (fun i => i == 0 || i == 5) 0 fixture = 100 ∧
          availableBy Row.balance (fun i => i != 0 && i != 5) 0 fixture = 40000 := by decide

-- Unknown choice is independently indexable, not a single scalar per list.
example : availableBy Row.balance (fun i => i == 1) 0
    [⟨.unknown, 1, 10⟩, ⟨.unknown, 2, 20⟩] = 20 := by decide
