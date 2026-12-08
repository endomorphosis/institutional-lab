import ArchigosExitOnly

open ArchigosExitOnly

example : (3 - 4 : Int)*1 < 3*2 := by decide
example : (3-4+2 : Int)*2 > (3-4)*3 := by decide
example : ¬ (0 : Int) < 0+0 := by decide
