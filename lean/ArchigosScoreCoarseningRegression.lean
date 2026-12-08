import ArchigosScoreCoarsening

open ArchigosScoreCoarsening

example : (2 + 3 : Int) * (2 + 3) = 2*2 + 3*3 + 2*(2*3) := by decide
example : (2 - 3 : Int) * (2 - 3) < 2*2 + 3*3 := by decide
example : ∀ t : Int, t=0 ∨ t=1 → (t : Int)+(1-t)=1 := by omega
