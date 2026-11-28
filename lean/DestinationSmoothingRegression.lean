import DestinationSmoothing

/-- If one candidate has zero observations, it still has positive mass. -/
example : 0 < 0+1 ∧ 0+1 < 0+7+2 ∧ 0 < 7+1 ∧ 7+1 < 0+7+2 ∧
    (0+1)+(7+1) = 0+7+2 :=
  DestinationSmoothing.binary_support 0 7

/-- A check with both possible destinations realized. -/
example : (2 : Int)*((1-4)*(1-4) + (4-1)*(4-1)) + 3*(1*1 + ((4-1)-4)*((4-1)-4)) =
    2*(2*((4-1)*(4-1)) + 3*(1*1)) :=
  DestinationSmoothing.binary_count_loss 2 3 1 4
