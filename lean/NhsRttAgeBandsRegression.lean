import NhsRttAgeBands

example : 7705539 - (4480771 : Nat) = 3224768 := by decide
example : (2*(7705539 : Nat))/25+1=616444 := by decide
example : (377618-107433 : Nat) + (107433-10506) + (10506-190) + 190=377618 := by decide
example : ∃ middle extra : Nat,
    4480771+middle+extra+377618=7705539 ∧ extra+377618=3224768 := by
  exact NhsRttAgeBands.sharpBandCounts 7705539 4480771 377618 3224768 (by decide) (by decide) (by decide)
