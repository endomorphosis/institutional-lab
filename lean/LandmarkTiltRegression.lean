import LandmarkTilt

example : (5 + 9*3 + 4*9 : Int) - 4*(5+3+9) = 0 := by
  rw [LandmarkTilt.excess_loss]
  decide

example : (6 + 9*2 + 4*9 : Int) < 4*(6+2+9) := by
  rw [LandmarkTilt.beats_uniform_iff]
  decide
