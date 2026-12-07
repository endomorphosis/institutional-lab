import FdicResolutionClock

open FdicResolutionClock

example : upper [⟨10,true,false⟩,⟨3,false,true⟩,⟨2,false,false⟩] = 5 := by decide
example : actual [⟨10,true,false⟩,⟨3,false,true⟩,⟨2,false,false⟩] = 3 := by decide
example : (27 : Int)-10 = 17 ∧ 27-13 = 14 := by decide
example : (20 : Int)-12 = 8 ∧ 12-12 = 0 := by decide
