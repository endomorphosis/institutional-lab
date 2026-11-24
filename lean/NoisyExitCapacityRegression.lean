import NoisyExitCapacity

open NoisyExitCapacity

example : serviceMargin 625 ⟨16,96,216,216,81⟩ ⟨256,256,96,16,1⟩ = -580 := by
  decide
example : serviceMargin 5 ⟨2,0,0,0,3⟩ ⟨4,0,0,0,1⟩ = -8 := by decide
example : serviceMargin 10 ⟨0,4,0,4,2⟩ ⟨8,0,0,0,2⟩ = -4 := by decide
example : serviceMargin 10 ⟨1,0,6,0,3⟩ ⟨8,0,0,0,2⟩ = 2 := by decide
