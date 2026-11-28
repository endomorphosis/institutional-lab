import CrossingIncidence

example : 0 < (0 : Nat)+1 ∧ 0+1 < 0+2 :=
  CrossingIncidence.smoothed_interior 0 0 (by decide)

example : (3 : Int)*(4-1)*(4-1) + (5-3)*1*1 =
    5*1*1 + 3*4*(4-2*1) :=
  CrossingIncidence.binary_count_loss 3 5 1 4
