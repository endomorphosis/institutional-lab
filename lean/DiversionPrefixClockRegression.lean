import DiversionPrefixClock

-- Adjacent millionths bracket the discount at which prefix three changes sign.
example : (0 : Int) < 1000000 * 1000000 - 618033 * (1000000 + 618033) := by decide
example : (1000000 : Int) * 1000000 - 618034 * (1000000 + 618034) < 0 := by decide

-- The same 9/10 cash objective has opposite signs at horizons three and six.
example : (10 : Int)*10 - 9*(10+9) < 0 := by decide
example : (0 : Int) < 10*10*10*10*10 - 9*10*10*10*10 - 9*9*10*10*10 +
    9*9*9*10*10 + 9*9*9*9*10 - 9*9*9*9*9 :=
  DiversionPrefixClock.final_prefix_positive 9 10 (by decide) (by decide)
